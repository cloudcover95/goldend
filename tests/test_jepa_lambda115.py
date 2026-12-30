# SPDX-License-Identifier: MIT
import unittest
from goldend.jepa_lambda115 import (
    ARMS_12R, verdict, jepa_lambda115_status, inference)
from goldend.ecosystem import MODULE_MAP

class TestJepaLambda115(unittest.TestCase):
    def test_const05_strict_at_12r(self):
        v = verdict("const0.5")
        self.assertTrue(v["strict_rule"])
        self.assertTrue(v["tradeoff_rule"])
        self.assertEqual(v["sigreg_vs_control_pct"], -27.1)
        self.assertEqual(v["cos_vs_control"], -0.0046)
        self.assertEqual(v["ppl_vs_control"], 0.03)
    def test_const075_tradeoff_only(self):
        v = verdict("const0.75")
        self.assertFalse(v["strict_rule"])
        self.assertTrue(v["tradeoff_rule"])
        self.assertEqual(v["sigreg_vs_control_pct"], -51.8)
    def test_sigreg_ordering_and_cos_ordering(self):
        self.assertLess(ARMS_12R["const0.75"]["sigreg_pred"],
                        ARMS_12R["const0.5"]["sigreg_pred"])
        self.assertLess(ARMS_12R["const0.5"]["sigreg_pred"],
                        ARMS_12R["control"]["sigreg_pred"])
        self.assertGreater(ARMS_12R["const0.5"]["jepa_cos"],
                           ARMS_12R["const0.75"]["jepa_cos"])
    def test_rejects_unknown_arm(self):
        with self.assertRaises(ValueError):
            verdict("const0.6")
    def test_status_invariants(self):
        s = jepa_lambda115_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertEqual(s["ecosystem_modules"], 73)
        self.assertEqual(s["strict_pick_lambda"], 0.5)
        self.assertFalse(s["silent_default_change"])
        self.assertFalse(s["ppl_gain_claim"])
        self.assertIn("jepa_lambda115", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 144)
        self.assertEqual(len(inference()["close"]), 16)

if __name__ == "__main__":
    unittest.main()
