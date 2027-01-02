# SPDX-License-Identifier: MIT
import os,sys,unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","core"))
import narwhal_arch as nw
class T(unittest.TestCase):
    def test_gaia_ms(self):
        self.assertEqual(nw.pack_gaia([0,1,-1,0]),0x24)
        self.assertEqual(nw.pack_ms([0,1,-1,0]),0x49)
    def test_absmean_gamma(self):
        self.assertEqual(nw.junior_absmean([1000]*64),[1]*64)
        self.assertEqual(nw.gamma_ledger([1000]*64),(64000,64))
    def test_ring_phase(self):
        for ph in (None,"a","b",3):
            self.assertEqual(nw.ring_classify(1,ph),"etched")
            self.assertEqual(nw.ring_classify(0,ph),"photon")
            self.assertEqual(nw.ring_classify(-1,ph),"held")
    def test_anchor_mask(self):
        row=[0]*64; row[5]=900; row[9]=-950
        self.assertEqual(nw.anchor(row),9)
        mask=[1]*64; mask[9]=0
        self.assertEqual(nw.anchor(row,mask),5)
    def test_touch_recall(self):
        a=nw.NarwhalArch()
        r=a.touch({"id":"x","row":[1000]*64})
        self.assertEqual(r["ring"],"etched")
        self.assertTrue(a.recall([1000]+[0]*63)["recalled"])
        bad=a.recall([-1000]+[0]*63)
        self.assertFalse(bad["recalled"]); self.assertEqual(len(a.deny_log),1)
    def test_plane_candidate_refused(self):
        a=nw.NarwhalArch()
        with self.assertRaises(ValueError):
            a.touch({"plane":"narwhal","row":[1]*64})
    def test_mount(self):
        self.assertEqual(nw.mount_state()["state"],"absent_held")
        self.assertEqual(nw.mount_state("m",6)["state"],"mounted_unloaded")
        self.assertEqual(nw.mount_state("m",6,"a","a")["state"],"loaded_etched")
        self.assertEqual(nw.mount_state("m",6,"a","b")["state"],"mounted_unloaded")
    def test_script_ops(self):
        s=nw.script([{"op":op} if op not in ("touch","recall","weights","ring")
                     else {"op":op,"row":[1000]*64,"margin":0}
                     for op in nw.OPS])
        self.assertEqual(s["denominator"],13)
        self.assertEqual(s["etched"]+s["photon"]+s["held"],13)
        self.assertEqual(s["silent_deny"],0)
    def test_refused(self):
        for op in ("train","private_read","registry_flip","generate"):
            with self.assertRaises(ValueError): nw.script([{"op":op}])
        with self.assertRaises(ValueError):
            nw.script([{"op":"mce","strand":"mce"}])
        with self.assertRaises(ValueError):
            nw.script([{"op":"note","x":1.5}])
    def test_inventory_density(self):
        inv=nw.inventory()
        self.assertEqual(len(inv["ops"]),13)
        self.assertEqual(len(inv["mce_strands"]),7)
        self.assertEqual(len(inv["mcp_tools"]),13)
        self.assertEqual(inv["candidate_plane_index"],7)
        self.assertFalse(inv["registry_flip"])
    def test_bench(self):
        b=nw.bench()
        self.assertEqual(b["etched"]+b["photon"]+b["held"],400)
        self.assertEqual(b["recalled"],1200)
        self.assertEqual(b["script_denominator"],13)
        self.assertGreater(b["density_milli"],4000)
        self.assertEqual(b["close"],nw.bench()["close"])
if __name__=="__main__": unittest.main()
