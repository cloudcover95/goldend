# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import shoretool as s
class T(unittest.TestCase):
    def test_gaia_ms(self):
        self.assertEqual(s.pack_gaia([0,1,-1,0]),0x24)
        self.assertEqual(s.pack_ms([0,1,-1,0]),0x49)
    def test_absmean_tie_zero(self):
        self.assertEqual(s.junior_absmean([0]*64),[0]*64)
        self.assertEqual(s.junior_absmean([1000]*64),[1]*64)
        self.assertEqual(s.junior_absmean([10]+[1000]*63)[0],0)
    def test_tokenize(self):
        t=s.tokenize("shore route tree")
        self.assertEqual(t["tokens"],3); self.assertEqual(t["dim"],64)
        self.assertGreater(t["present"],0)
    def test_score_mask(self):
        self.assertEqual(s.score([1]*64,[1]*64),704)
        self.assertEqual(s.score([1]*64,[1]*64,[0]*64),0)
    def test_refused_first(self):
        for op in ("train","read_private","copy_private","generate"):
            with self.assertRaises(ValueError):
                s.script([{"op":"status"},{"op":op}])
    def test_float_refused(self):
        with self.assertRaises(ValueError):
            s.script([{"op":"note","x":1.5}])
    def test_script_denominator_deny(self):
        r=s.script([{"op":"route","tree":"nope"},{"op":"status"}])
        self.assertEqual(r["denominator"],2)
        self.assertEqual(len(r["deny_log"]),1)
        self.assertEqual(r["silent_deny"],0)
    def test_mount_states(self):
        self.assertEqual(s.mount_state(),"absent_held")
        self.assertEqual(s.mount_state(True,6),"mounted_unloaded")
        self.assertEqual(s.mount_state(injected="a",expected="a"),
                         "loaded_etched")
    def test_custody_promotion_held(self):
        r=s.script([{"op":"custody"}])
        self.assertEqual(r["receipts"][0]["template_copy_milli"],474)
        self.assertEqual(r["receipts"][0]["promotion"],"held")
    def test_bench_close(self):
        b=s.bench(); self.assertEqual(b["denominator"],400)
        self.assertEqual(b["etched"]+b["passed"],400)
        self.assertEqual(b["silent_deny"],0)
        self.assertEqual(b["public_label"],"shore-inference-run/1")
if __name__=="__main__":
    unittest.main()
