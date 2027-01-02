# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
sys.path.insert(0, os.path.join(
    os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(
    os.path.dirname(__file__), "..", "core"))
try:
    import research as R
except ImportError:
    sys.path.insert(0, os.path.dirname(__file__))
    import research as R

ROW = [1, -1, 0, 1] * 16
VOTES = {n: 1 for n, _ in R.VOTERS}


class T(unittest.TestCase):
    def test_gaia_ms(self):
        self.assertEqual(R.pack([0, 1, -1, 0]), b"\x24")
        self.assertEqual(
            R.pack([0, 1, -1, 0], "ms"), b"\x49")

    def test_absmean_tie_zero(self):
        self.assertEqual(R.junior_absmean([1000, -1000]),
                         [1, -1])
        self.assertEqual(
            R.junior_absmean([10] + [1000] * 20)[0], 0)
        self.assertEqual(R.junior_absmean([0, 0]), [0, 0])

    def test_decide_tie_photon_meta_ignored(self):
        self.assertEqual(R.decide(0, 0, {"phase": 9}),
                         "photon")
        self.assertEqual(R.decide(-320, 1), "etched")
        self.assertEqual(R.decide(-321, 1), "passed")

    def test_score_self(self):
        p, n = R.masks(ROW)
        self.assertGreaterEqual(
            R.score_masks(p, n, p, n), R.GATE)

    def test_drift_absent_held(self):
        r = R.shore_drift({"nodes": 98})
        self.assertEqual(r["state"], "held")
        self.assertFalse(r["flipped"])

    def test_drift_divergence_reported(self):
        r = R.shore_drift({"nodes": 97, "edges": 91,
                           "slots": 28, "pin_live": 22})
        self.assertEqual(r["state"], "passed")
        self.assertEqual(len(r["divergences"]), 1)

    def test_rescore_denominator(self):
        r = R.shore_rescore([ROW] * 4, [ROW])
        self.assertEqual(r["denominator"], 4)
        self.assertTrue(r["weights_absent"])

    def test_mount_absent_held(self):
        r = R.shore_mount(None, {})
        self.assertEqual(r["mount"], "absent")
        self.assertTrue(r["weights_absent"])

    def test_mount_clean_unloaded(self):
        r = R.shore_mount({"id": "x"}, VOTES)
        self.assertEqual(r["mount"], "mounted_unloaded")
        self.assertFalse(r["loaded"])

    def test_flagstaff_missing_held(self):
        v = dict(VOTES)
        del v["pin"]
        self.assertEqual(R.flagstaff(v)["state"], "held")

    def test_flagstaff_bare_mce_refused(self):
        with self.assertRaises(ValueError):
            R.flagstaff({"mce": 1})

    def test_species_absent_excluded(self):
        r = R.species({"acoustic": ROW}, ROW)
        self.assertEqual(r["denominator"], 1)
        self.assertEqual(r["present_mask"], 1)

    def test_swarm_duplicate_held(self):
        r = R.swarm([{"lane": "a", "pin": 1},
                     {"lane": "a", "pin": 2}])
        self.assertEqual((r["accepted"], r["held"]),
                         (1, 1))

    def test_probe_absent_skip_no_crash(self):
        r = R.research_probe("bitnet_mlx")
        self.assertTrue(r["skipped"])
        self.assertFalse(r["present"])

    def test_probe_unknown_refused(self):
        with self.assertRaises(ValueError):
            R.research_probe("nope")

    def test_status_stale_labelled(self):
        r = R.status(tick=10, source="bench",
                     last_tick=1)
        self.assertTrue(r["stale"])
        self.assertFalse(r["live"])
        self.assertTrue(r["weights_absent"])

    def test_gates_failure_visible(self):
        r = R.gates({"a": 1, "b": 0})
        self.assertEqual(r["failed"], ["b"])
        self.assertEqual(r["denominator"], 2)

    def test_mcp_no_server(self):
        r = R.mcp_tools()
        self.assertFalse(r["server"])
        self.assertTrue(all(t["read_only"]
                            for t in r["tools"]))

    def test_script_refused_before_run(self):
        with self.assertRaises(ValueError):
            R.script([{"op": "note", "args": {}},
                      {"op": "train", "args": {}}])

    def test_script_float_personal_refused(self):
        with self.assertRaises(ValueError):
            R.script([{"op": "status",
                       "args": {"tick": 1.5}}])
        with self.assertRaises(ValueError):
            R.script([{"op": "note",
                       "args": {"vin": "x"}}])

    def test_chronus_alias(self):
        r = R.resolve_region("chronus")
        self.assertFalse(r["canonical"])
        self.assertEqual(r["label"], "superseded")

    def test_bench_rerun_exact(self):
        self.assertEqual(R.bench(), R.bench())


if __name__ == "__main__":
    unittest.main()
