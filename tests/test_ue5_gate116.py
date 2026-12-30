# SPDX-License-Identifier: MIT
import unittest
from goldend.ecosystem import MODULE_MAP, audit
from goldend.ue5_gate116 import (advance, gate, pack, pack_legacy_msb,
    reject_docker, ue5_gate116_status, TRIT_PACK, PACK,
    PACK_LEGACY_MSB, PACK_MS_LABELLED)
class TestUe5Gate116(unittest.TestCase):
    def test_canonical_vs_legacy(self):
        self.assertEqual(pack([0,1,-1,0]).hex(), "24")
        self.assertEqual(PACK.hex(), "6108")
        self.assertEqual(PACK_LEGACY_MSB.hex(), "4920")
        self.assertEqual(PACK_MS_LABELLED.hex(), "8651")
        self.assertEqual(pack_legacy_msb(TRIT_PACK), PACK_LEGACY_MSB)
        with self.assertRaises(ValueError): pack([2])
    def test_hard_false(self):
        for env,w in (("",0),("1",10),("",200),("1",100),("1",10000)):
            g = gate(env_ue5=env, watts=w)
            self.assertFalse(g["launch"]); self.assertFalse(g["ue5_launch"])
            self.assertTrue(g["never_boot"]); self.assertTrue(g["ok"])
        self.assertTrue(gate(env_ue5="1", watts=100)["allowed_by_conditions"])
        self.assertTrue(reject_docker("/var/run/docker.sock"))
    def test_flagstaff_full256(self):
        g = gate(); self.assertEqual(g["votes_passed"], 6)
        self.assertTrue(g["flagstaff_pass"])
        self.assertEqual(len(g["close_256"]), 64)
        self.assertEqual(g["close"], g["close_256"][:16])
    def test_stars_constellation(self):
        a = advance(); self.assertTrue(a["ok"])
        self.assertEqual(a["stars"]["hot"]["format"], "i2s_gaia")
        self.assertTrue(a["stars"]["hot"]["roundtrip_exact"])
        self.assertEqual(a["stars"]["sparse"]["format"], "csr_ternary")
        self.assertTrue(a["constellation"]["plan_ok"])
        self.assertTrue(a["constellation"]["cull"]["verbatim_recall_exact"])
        self.assertFalse(a["constellation"]["daemon_contacted"])
    def test_status_ecosystem84(self):
        s = ue5_gate116_status()
        self.assertEqual(s["ecosystem_modules"], 84)
        self.assertEqual(len(MODULE_MAP), 150)
        self.assertIn("ue5_gate116", MODULE_MAP)
        self.assertFalse(s["launch"]); self.assertTrue(audit()["aligned"])
if __name__ == "__main__": unittest.main()
