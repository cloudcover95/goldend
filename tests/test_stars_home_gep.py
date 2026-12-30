# SPDX-License-Identifier: MIT
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend.stars_home_gep import (alignment_matrix, audit, inference,
                                   layout_agreement, prune_exactness)
from goldend.ecosystem import audit as eco_audit

class StarsHomeGep(unittest.TestCase):
    def test_audit_ok_all_checks(self):
        a = audit(); self.assertTrue(a["ok"], a["checks"])
        self.assertTrue(all(a["checks"].values()))
    def test_layout_agreement_grid(self):
        lay = layout_agreement()
        self.assertEqual((lay["agree"], lay["of"]), (21, 21))
    def test_prune_exact_zero_fn(self):
        p = prune_exactness()
        self.assertTrue(p["exact"]); self.assertEqual(p["false_negatives"], 0)
        self.assertGreater(p["pruned"], 0)
    def test_matrix_registry_channels_gates(self):
        m = alignment_matrix()
        self.assertEqual(m["registry"]["slots"], 28)
        self.assertEqual({k: v["slot"] for k, v in m["channels"].items()},
                         {"fetch": 6, "drive": 17, "memsys": 5,
                          "omega": 7, "agi": 15})
        self.assertEqual(m["gates_held"], ["memsys_clone", "omega_repo"])
        self.assertEqual(m["mcp_write_tools"], [])
        self.assertIn("/api/stars-home-gep/status", m["desktop_routes"])
    def test_ecosystem65(self):
        a = eco_audit(); self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 146)
    def test_inference_receipt_flags(self):
        r = inference(); self.assertTrue(r["audit_ok"])
        self.assertEqual(r["ecosystem_modules"], 146)
        self.assertFalse(r["watts_measured"])
        self.assertFalse(any(v for k, v in r["flags"].items()
                             if k != "svd_removed"))

if __name__ == "__main__":
    unittest.main()
