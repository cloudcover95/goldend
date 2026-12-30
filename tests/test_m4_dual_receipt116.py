# SPDX-License-Identifier: MIT
import unittest
from goldend.ecosystem import MODULE_MAP, audit
from goldend.m4_dual_receipt116 import m4_dual_receipt116_status, verdict, MEASURED
class TestM4DualReceipt116(unittest.TestCase):
    def test_status(self):
        s = m4_dual_receipt116_status()
        self.assertEqual(s["ecosystem_modules"], 83)
        self.assertEqual(len(MODULE_MAP), 148)
        self.assertIn("m4_dual_receipt116", MODULE_MAP)
        self.assertEqual(s["registry"], {"slots": 28, "pin_live": 22,
                                         "land": 26, "sea": 27, "goldend": 28})
        self.assertFalse(s["watts_measured"])
        self.assertTrue(MEASURED["m4_wall_measured"])
        self.assertTrue(audit()["aligned"])
    def test_measured(self):
        self.assertAlmostEqual(MEASURED["l0_us"] / MEASURED["dual_parity_topk8_us"],
                               69.29, places=2)
        self.assertEqual(MEASURED["scanned"] + MEASURED["skipped"], 5445)
        f = MEASURED["fetch"]
        self.assertAlmostEqual(100 * (1 - 1990 / 9450), f["land"]["cull_pct"], places=2)
        self.assertAlmostEqual(100 * (1 - 735 / 9450), f["sea"]["cull_pct"], places=2)
        self.assertEqual(f["land"]["kept"] + f["land"]["vaulted"], 24)
        self.assertEqual(f["sea"]["kept"] + f["sea"]["vaulted"], 24)
        self.assertTrue(MEASURED["suite_b_close_256"].startswith("d36f4d379582e48f"))
        self.assertEqual(MEASURED["gate_adopted"], -320)
    def test_verdict(self):
        v = verdict(); self.assertFalse(v.pop("silent_default_change"))
        self.assertTrue(all(v.values()))
if __name__ == "__main__": unittest.main()
