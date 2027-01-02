# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "core"))
import fullstack as f

class T(unittest.TestCase):
    def test_gaia_ms(self):
        self.assertEqual(f.gaia_pack([0,1,-1,0])[0],0x24)
        self.assertEqual(f.ms_export([0,1,-1,0])[0],0x49)
    def test_absmean_tie_zero(self):
        r=f.junior_absmean([1000,-1000,0,0])
        self.assertEqual(len(r["trits"]),4)
    def test_mask_gate(self):
        self.assertEqual(f.mask_score([1]*64,[1]*64)["class"],"etched")
        self.assertEqual(f.mask_score([1]*64,[-1]*64)["class"],"passed")
    def test_script_ops(self):
        out=f.script([{"op":"status"},{"op":"pin","slot":28},
                      {"op":"shore"},{"op":"note","text":"x"}])
        self.assertEqual(out["steps"],4)
        self.assertTrue(out["weights_absent"])
    def test_flagstaff_missing_held(self):
        out=f.script([{"op":"flagstaff","votes":{"alignment":True}}])
        self.assertEqual(out["counts"]["held"],1)
    def test_pathguard_subpath_and_deny_log(self):
        out=f.script([
          {"op":"pathguard","root":".","path":"ui/modern_pair/app.js"},
          {"op":"pathguard","root":".","path":"../escape"}])
        self.assertEqual(out["deny_logged"],1)
        self.assertEqual(out["silent_deny"],0)
        self.assertEqual(out["deny_log"][0]["path"],"../escape")
    def test_refused_pre_run(self):
        with self.assertRaises(ValueError):
            f.script([{"op":"git"}])
    def test_float_bool_personal_refused(self):
        for bad in ({"op":"pin","slot":1.5},
                    {"op":"note","vin":"x"}):
            with self.assertRaises(ValueError): f.script([bad])
    def test_species_absent_excluded(self):
        out=f.script([{"op":"species","present_mask":1,
                       "rows":[[1]*64]}])
        self.assertEqual(out["denominator"],1)
    def test_switch_tie_photon(self):
        out=f.script([{"op":"switch","value_milli":2000}])
        self.assertEqual(out["counts"]["photon"],1)
    def test_bench_rerun_exact(self):
        self.assertEqual(f.bench()["close"],f.bench()["close"])
    def test_mcp_readonly(self):
        self.assertTrue(all(d["read_only"] and not d["server"]
                            for d in f.mcp_descriptors()))
if __name__=="__main__": unittest.main()
