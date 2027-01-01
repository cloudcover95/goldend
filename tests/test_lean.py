# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__),
                                "..", "goldend"))
sys.path.insert(0, os.path.dirname(__file__))
import lean as m

def prof(**kw):
    p = {"import_us": 5000, "packet_bytes": 128,
         "dict_hot": 0, "float_hot": 0, "bool_hot": 0,
         "seal_us": 2, "total_us": 100, "tier": "6m"}
    p.update(kw); return p

class T(unittest.TestCase):
    def test_roadmap(self):
        r = m.roadmap()
        self.assertEqual(len(r), 15)
        self.assertTrue(all(x["done"] == 0 for x in r))
        self.assertEqual(r[0]["id"], "census")
    def test_tiers(self):
        t = m.tiers()
        self.assertEqual([x["tier"] for x in t],
                         ["6m", "3b4b", "12b"])
        self.assertEqual(t[0]["weights"], "none")
        self.assertTrue(all(x["actuate"] == 0 for x in t))
    def test_etched(self):
        r = m.assess(prof())
        self.assertEqual(r["decision"], "etched")
        self.assertEqual(r["vote_mask"], m.VOTE_ALL)
        self.assertGreaterEqual(r["lean_milli"], 700)
    def test_soup_held(self):
        r = m.assess(prof(float_hot=1))
        self.assertEqual(r["decision"], "held")
        self.assertFalse(r["votes"]["hot_int"])
    def test_seal_share_held(self):
        r = m.assess(prof(seal_us=90))
        self.assertEqual(r["decision"], "held")
        self.assertEqual(r["seal_share_milli"], 900)
    def test_passed(self):
        r = m.assess(prof(import_us=999999))
        self.assertEqual(r["decision"], "passed")
    def test_refused(self):
        for bad in (prof(import_us=1.5), prof(tier="9b"),
                    prof(seal_us=101), prof(dict_hot=True),
                    prof(packet_bytes=-1)):
            with self.assertRaises(m.LeanViolation):
                m.assess(bad)
    def test_flags(self):
        r = m.assess(prof())
        self.assertEqual(r["flag_mask"], 0)
        self.assertTrue(all(v is False
                            for v in r["flags"].values()))
        self.assertEqual(r["junior_svd"], 0)
        self.assertFalse(r["train"])
        self.assertTrue(r["weights_absent"])
    def test_bench(self):
        b = m.bench()
        self.assertEqual(b["denominator"], 400)
        self.assertEqual(sum(b["counts"].values()), 400)
        self.assertEqual(b["roadmap_done"], 0)
        self.assertEqual(b, m.bench())  # rerun exact
    def test_seal(self):
        c, c256 = m.seal({"a": 1})
        self.assertEqual(c, c256[:16])
        self.assertEqual(len(c256), 64)

if __name__ == "__main__":
    unittest.main()
