# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__),
                                ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__),
                                "..", "core"))
import swarm as s

ALL1 = {n: 1 for n, _ in s.VOTERS}
Q = [((j * 37) % 2001) - 1000 for j in range(64)]


class T(unittest.TestCase):
    def test_gaia_ms(self):
        self.assertEqual(s.pack([0, 1, -1, 0])[0], 0x24)
        self.assertEqual(
            s.pack([0, 1, -1, 0], "ms")[0], 0x49)

    def test_absmean_tie_zero(self):
        self.assertEqual(s.junior_absmean([0, 0]),
                         [0, 0])
        vals = [1] + [1000] * 63
        self.assertEqual(s.junior_absmean(vals)[0], 0)

    def test_bare_mce_refused(self):
        with self.assertRaises(ValueError):
            s.rail("mce")
        self.assertTrue(s.rail("mce:temporals")
                        ["strictest_wins"])

    def test_flagstaff_unanimous(self):
        r = s.flagstaff(ALL1)
        self.assertEqual(r["verdict"], "etched")
        self.assertEqual(r["denominator"], 6)

    def test_flagstaff_held_strictest(self):
        v = dict(ALL1); v["pin"] = 0; v["flags"] = -1
        self.assertEqual(s.flagstaff(v)["verdict"],
                         "held")

    def test_flagstaff_passed(self):
        v = dict(ALL1); v["bounds"] = -1
        self.assertEqual(s.flagstaff(v)["verdict"],
                         "passed")

    def test_flagstaff_missing_held(self):
        v = dict(ALL1); del v["custody"]
        r = s.flagstaff(v)
        self.assertEqual(r["verdict"], "held")
        self.assertEqual(r["held"], 1)

    def test_speciate_absent_not_zero(self):
        r = s.speciate({"acoustic": [0] * 64}, Q)
        self.assertEqual(r["denominator"], 1)
        self.assertEqual(r["present_mask"], 1)
        absent = [x for x in r["signals"]
                  if x["present"] == 0]
        self.assertEqual(len(absent), 5)

    def test_speciate_all_present(self):
        ch = {sig: Q for sig in s.SIGNALS}
        r = s.speciate(ch, Q)
        self.assertEqual(r["present_mask"], 63)
        self.assertEqual(r["denominator"], 6)

    def test_prune_distill_separate(self):
        self.assertEqual(
            s.prune_receipt(1000, 250)["kept_milli"], 250)
        self.assertEqual(
            s.distill_receipt(4000, 1000)
            ["student_milli"], 250)
        with self.assertRaises(ValueError):
            s.compound_cull()

    def test_protocol(self):
        p = s.protocol()
        self.assertEqual((p["slots"], p["pin_live"]),
                         (28, 22))
        self.assertEqual(p["rate_milli"], 50)
        self.assertTrue(p["loopback_only"])
        self.assertFalse(any(p["flags"].values()))

    def test_swarm_one_per_lane(self):
        items = [{"lane": "a", "slot": 28,
                  "pin": "live", "item": "x"},
                 {"lane": "a", "slot": 28,
                  "pin": "live", "item": "y"},
                 {"lane": "b", "slot": 23,
                  "pin": "gated", "item": "z"}]
        r = s.swarm(items)
        self.assertEqual(
            (r["etched"], r["held"], r["passed"]),
            (1, 1, 1))
        self.assertFalse(r["flags"]["automated_git"])

    def test_swarm_concurrency_bound(self):
        with self.assertRaises(ValueError):
            s.swarm([{"lane": "a", "slot": 1,
                      "pin": "live", "item": "x"}],
                    concurrency=99)

    def test_decide_meta_ignored(self):
        self.assertEqual(
            s.decide(0, 10, {"phase": "x",
                             "species": "y"}), "etched")
        self.assertEqual(s.decide(0, 0), "photon")
        self.assertEqual(s.decide(-400, 10), "passed")

    def test_script_refused_ops(self):
        for op in ("git", "train", "fetch", "mint"):
            with self.assertRaises(ValueError):
                s.script([{"op": op}])

    def test_script_chain(self):
        r = s.script([{"op": "protocol"},
                      {"op": "flagstaff", "votes": ALL1},
                      {"op": "note", "text": "shore"}])
        self.assertEqual(r["denominator"], 3)
        self.assertEqual(r["steps"][1]["prev_close"],
                         r["steps"][0]["close"])

    def test_float_personal_refused(self):
        with self.assertRaises(ValueError):
            s.script([{"op": "note", "x": 1.5}])
        with self.assertRaises(ValueError):
            s.script([{"op": "note", "vin": "x"}])

    def test_mcp_read_only(self):
        tools = s.mcp_tools()
        self.assertEqual(len(tools), 6)
        self.assertTrue(all(t["read_only"]
                            and not t["socket"]
                            for t in tools))

    def test_bench_rerun_exact(self):
        self.assertEqual(s.bench(), s.bench())
        b = s.bench()
        self.assertEqual(
            b["etched"] + b["photon"] + b["passed"]
            + b["held"], b["denominator"])


if __name__ == "__main__":
    unittest.main()
