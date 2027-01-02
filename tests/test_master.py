# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
sys.path.insert(0, os.path.join(
    os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(
    os.path.dirname(__file__), "..", "core"))
import master as m


class T(unittest.TestCase):
    def test_gaia(self):
        self.assertEqual(
            m.gaia_pack([0, 1, -1, 0]), b"\x24")

    def test_ms(self):
        self.assertEqual(
            m.ms_export([0, 1, -1, 0]), b"\x49")

    def test_absmean_tie_zero(self):
        trits, _, _ = m.junior_absmean([10, 1000, 1000, 1000])
        self.assertEqual(trits[0], 0)

    def test_absmean_zero_guard(self):
        trits, _, _ = m.junior_absmean([0, 0, 0])
        self.assertEqual(trits, [0, 0, 0])

    def test_score_gate(self):
        q = [1] * 64
        self.assertGreaterEqual(m.score(q, q), m.GATE)

    def test_decide_tie_photon(self):
        self.assertEqual(m.decide(100, 0), "photon")

    def test_refused_prerun(self):
        with self.assertRaises(ValueError):
            m.script([{"op": "note"},
                      {"op": "train"}])

    def test_unknown_op(self):
        with self.assertRaises(ValueError):
            m.script([{"op": "nope"}])

    def test_float_refused(self):
        with self.assertRaises(ValueError):
            m.script([{"op": "dyno",
                       "force_milli": 1.5}])

    def test_bool_refused(self):
        with self.assertRaises(ValueError):
            m.script([{"op": "status", "tick": True}])

    def test_personal_refused(self):
        with self.assertRaises(ValueError):
            m.script([{"op": "note", "vin": "x"}])

    def test_steps_bound(self):
        with self.assertRaises(ValueError):
            m.script([{"op": "note"}] * 65)

    def test_rows_bound(self):
        with self.assertRaises(ValueError):
            m.script([{"op": "signal",
                       "rows": [[1]] * 513}])

    def test_ticks_bound(self):
        with self.assertRaises(ValueError):
            m.script([{"op": "stream",
                       "ticks": 8193}])

    def test_obd_rpm(self):
        out = m.script([{"op": "obd", "pid": 12,
                         "raw": [26, 248]}])
        r = out["receipts"][0]["result"]
        self.assertEqual(r["rpm_milli"], 1726000)

    def test_obd_unknown_held(self):
        out = m.script([{"op": "obd", "pid": 99,
                         "raw": [1]}])
        self.assertEqual(out["held"], 1)

    def test_stream_dropped_denominator(self):
        out = m.script([{"op": "stream",
                         "ticks": 2400,
                         "capacity": 256}])
        r = out["receipts"][0]["result"]
        self.assertEqual(r["dropped_oldest"], 2144)
        self.assertEqual(out["denominator"], 2400)

    def test_shore_baseline(self):
        out = m.script([{"op": "shore"}])
        self.assertEqual(out["etched"], 202)
        self.assertEqual(out["denominator"], 784)

    def test_shore_drift_held(self):
        out = m.script([{"op": "shore",
                         "nodes": 99}])
        self.assertEqual(out["held"], 1)

    def test_flagstaff_missing_held(self):
        out = m.script([{"op": "flagstaff",
                         "votes": {"alignment": 1}}])
        self.assertEqual(out["held"], 5)

    def test_flagstaff_unanimous(self):
        votes = {n: 1 for n, _ in m.VOTERS}
        out = m.script([{"op": "flagstaff",
                         "votes": votes}])
        self.assertEqual(out["etched"], 1)

    def test_species_absent_mask(self):
        out = m.script([{"op": "species",
                         "present": ["acoustic"],
                         "rows": [[1000] * 16]}])
        r = out["receipts"][0]["result"]
        self.assertEqual(r["present_mask"], 1)

    def test_swarm_duplicate_held(self):
        out = m.script([{"op": "swarm", "items": [
            {"lane": "a"}, {"lane": "a"}]}])
        self.assertEqual(out["held"], 1)

    def test_research_absent_skip(self):
        out = m.script([{"op": "research",
                         "present": 0}])
        r = out["receipts"][0]["result"]
        self.assertTrue(r["skipped"])

    def test_receipts_chained(self):
        out = m.script([{"op": "note"},
                        {"op": "status"}])
        self.assertEqual(
            out["receipts"][1]["prev_close_256"],
            out["receipts"][0]["close_256"])
        self.assertEqual(out["tip"],
                         out["receipts"][1]["close_256"])

    def test_flags_sealed(self):
        out = m.script([{"op": "note"}])
        self.assertFalse(out["flags"]["train"])
        self.assertTrue(out["weights_absent"])

    def test_mcp_read_only(self):
        for d in m.mcp_descriptors():
            self.assertTrue(d["read_only"])
            self.assertFalse(d["server"])

    def test_bench_rerun_exact(self):
        self.assertEqual(m.bench(), m.bench())


if __name__ == "__main__":
    unittest.main()
