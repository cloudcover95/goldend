import os,sys,unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","core"))
import suitetruth as m
class T(unittest.TestCase):
    def test_suite(self):
        s=m.truth()["suite"]
        self.assertEqual((s["ran"],s["passed"],s["failures"],
                          s["errors"],s["skipped"]),
                         (723,721,1,0,1))
        self.assertEqual(s["passed"]+s["failures"]
                         +s["errors"]+s["skipped"],723)
    def test_ledger(self):
        l=m.truth()["ledger"]
        self.assertEqual((l["sealed_rows"],l["bodies"],
                          l["drift"]),(33,38,5))
        self.assertEqual(l["drift_packs"],[123,124,124,125,126])
        self.assertEqual(l["duplicate_pack124_rows"],2)
        self.assertFalse(l["parity_ok"])
        self.assertEqual(l["genesis_pack"],126)
    def test_jepa_and_rebuild(self):
        t=m.truth()
        self.assertFalse(t["jepa_pipe"]["fix_landed"])
        self.assertEqual(t["jepa_pipe"]["outside_root"],
                         {"ran":17,"errors":1})
        self.assertFalse(t["rebuild_done"])
        self.assertFalse(t["ledger_flipped"])
        self.assertIn("dedupe duplicate pack124 deployment "
                      "row first",t["rebuild_proposal"])
    def test_flags(self):
        self.assertTrue(all(v is False for v in m.FLAGS.values()))
        t=m.truth()
        self.assertFalse(t["git"]); self.assertFalse(t["train"])
        self.assertTrue(t["weights_absent"])
    def test_bench(self):
        r=m.bench(); self.assertEqual(r["denominator"],400)
        self.assertEqual(r["etched"]+r["passed"]+r["held"],400)
        self.assertEqual(r["silent_deny"],0)
        self.assertEqual(m.bench()["close"],r["close"])
if __name__=="__main__": unittest.main()
