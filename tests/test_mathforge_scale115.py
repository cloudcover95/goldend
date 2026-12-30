# SPDX-License-Identifier: MIT
import unittest
from goldend.mathforge_scale115 import (
    ARMS, SUB280_LAM075, verdict, mathforge_scale115_status, inference)
from goldend.ecosystem import MODULE_MAP

class TestMathforgeScale115(unittest.TestCase):
    def test_lam05_best_masked_at_scale(self):
        v = verdict()
        self.assertEqual(v["best_masked_arm"], "lam0.5")
        self.assertEqual(v["lam0.5_vs_lam0_masked"], 0.004321)
        self.assertEqual(v["lam0.5_vs_lam0.75_masked"], 0.003498)
        self.assertTrue(v["sigreg_monotone_in_lambda"])
        self.assertFalse(v["silent_default_change"])
    def test_data_scale_is_the_win(self):
        v = verdict()
        self.assertEqual(v["data_scale_masked_gain_lam0.75"], 0.064094)
        self.assertEqual(v["data_scale_copy_gated_gain_lam0.75"], 0.032448)
        self.assertGreater(v["data_scale_masked_gain_lam0.75"],
                           10 * v["lam0.5_vs_lam0_masked"])
    def test_copy_gate_above_masked_and_persistence(self):
        for a in ARMS.values():
            self.assertGreater(a["copy_gated_accuracy"],
                               a["masked_accuracy"])
            self.assertGreater(a["masked_accuracy"], 3 * 0.258642)
        self.assertGreater(ARMS["lam0.75"]["masked_accuracy"],
                           SUB280_LAM075["masked_accuracy"])
    def test_status_invariants(self):
        s = mathforge_scale115_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertEqual(s["ecosystem_modules"], 73)
        self.assertTrue(s["full_ce"]); self.assertTrue(s["copy_gate"])
        self.assertFalse(s["masked_ce"]); self.assertFalse(s["watts_measured"])
        self.assertIn("mathforge_scale115", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 138)
        self.assertEqual(len(inference()["close"]), 16)
        self.assertEqual(len(s["close_256"]), 64)

if __name__ == "__main__":
    unittest.main()
