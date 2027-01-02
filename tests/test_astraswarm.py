import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
import astraswarm as a


class TestAstraSwarm(unittest.TestCase):
    def setUp(self):
        a.DENY_LOG.clear()

    def test_home_modules(self):
        for m in a.HOME_MODULES:
            r = a.home_module(m)
            self.assertTrue(r["ok"] and r["read_only"] and not r["server"])
        self.assertFalse(a.home_module("nope")["ok"])
        self.assertEqual(a.DENY_LOG[-1]["path"], "home/nope")

    def test_swarm_surfaces(self):
        for s in a.SWARM:
            r = a.swarm_surface(s)
            self.assertTrue(r["ok"] and r["loopback_only"])
            self.assertFalse(any(r["sealed_flags"].values()))

    def test_lane_pin209(self):
        ok = a.lane_run("land", [{"slot": 26, "pin": "live",
                                  "proof": True}])
        self.assertTrue(ok["ok"] and not ok["git"])
        self.assertFalse(a.lane_run("land", [])["ok"])
        self.assertFalse(a.lane_run("land", [{"slot": 26}])["ok"])
        self.assertEqual(len(a.LANES), 9)

    def test_flagstaff(self):
        votes = {s: True for s in a.MCE_TEMPORALS + a.MCE_ACTIVES}
        self.assertEqual(a.flagstaff(votes)["class"], "etched")
        self.assertEqual(a.flagstaff({"alignment": True})["class"],
                         "held")
        self.assertFalse(a.flagstaff("mce")["ok"])
        self.assertFalse(a.flagstaff("rope")["ok"])

    def test_align_matrix(self):
        r = a.align()
        self.assertEqual(r["pairs"].__len__(), 32)
        self.assertEqual((r["home_modules"], r["swarm_surfaces"],
                          r["lanes"]), (8, 4, 9))
        self.assertEqual(r["config"], "configv00")

    def test_config_land(self):
        good = {"label": "configv00", "pack": "127-narwhal",
                "close": "9f18b930ba2c666e", "heads": a.HEADS,
                "registry": a.REGISTRY, "planes": 6,
                "weights": "absent"}
        self.assertTrue(a.config_land(good)["ok"])
        self.assertFalse(a.config_land(None)["ok"])
        self.assertFalse(a.config_land({"label": "configv00"})["ok"])
        self.assertTrue(all(d["path"] for d in a.DENY_LOG))

    def test_absmean_pack_score(self):
        row = [1000] * 32 + [-1000] * 32
        q = a.junior_absmean(row)
        self.assertEqual(q["trits"][:2], (1, 1))
        self.assertEqual(a.pack((0, 1, -1, 0)), bytes([0x24]))
        self.assertEqual(a.pack((0, 1, -1, 0), "ms"), bytes([0x49]))
        self.assertFalse(a.pack((3, 0, 0, 0))["ok"]
                         if isinstance(a.pack((3, 0, 0, 0)), dict)
                         else True)
        s = a.score(q["trits"], q["trits"])
        self.assertEqual(s["class"], "etched")

    def test_anchor_present_mask(self):
        row = [None] * 63 + [-500]
        self.assertEqual(a.anchor(row)["index"], 63)
        self.assertEqual(sum(a.present_mask(row)), 1)

    def test_astra_filter_denominator(self):
        q, rows = a._synthetic(40)
        f = a.astra_filter(q, rows)
        self.assertEqual(f["etched"] + f["photon"] + f["held"], 40)
        self.assertEqual(f["denominator"], 40)

    def test_script_refused_first(self):
        r = a.script([{"op": "home"}, {"op": "train"}])
        self.assertFalse(r["ok"])
        self.assertEqual(r["reason"], "refused_op")

    def test_script_counts(self):
        q, rows = a._synthetic(8)
        r = a.script([{"op": "home", "module": "rails"},
                      {"op": "swarm", "surface": "narwhal"},
                      {"op": "lane", "lane": "sea"},
                      {"op": "astra", "query": q, "rows": rows},
                      {"op": "align"}, {"op": "status"},
                      {"op": "note", "note": "x"}])
        self.assertEqual(r["denominator"], 7)
        self.assertEqual(r["etched"] + r["photon"] + r["held"], 7)
        self.assertFalse(r["silent_deny"])

    def test_bench_deterministic(self):
        b1, b2 = a.bench(), a.bench()
        self.assertEqual(b1, b2)
        self.assertEqual(b1["etched"] + b1["photon"] + b1["held"], 400)
        self.assertEqual(b1["silent_deny"], 0)


if __name__ == "__main__":
    unittest.main()
