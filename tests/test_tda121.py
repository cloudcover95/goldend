# SPDX-License-Identifier: MIT
import unittest
from goldend.tda121 import (delta_mask_signal, strata_order_stable,
                            tda121_status, inference, STRATA_CAP19)
from goldend.ecosystem import MODULE_MAP, audit

class TestTda121(unittest.TestCase):
    def test_delta_mask_signal(self):
        d = delta_mask_signal(57, "101101")
        self.assertFalse(d["saturated"]); self.assertTrue(d["readable_with_n_and_keys"])
        self.assertEqual(d["slice_signal_bits"], 2)
        self.assertFalse(d["n_only_threshold_valid"])
        s = delta_mask_signal(100, "111111")
        self.assertTrue(s["saturated"]); self.assertEqual(s["slice_signal_bits"], 0)
        with self.assertRaises(ValueError): delta_mask_signal(0, "101101")
        with self.assertRaises(ValueError): delta_mask_signal(57, "10110")
        with self.assertRaises(ValueError): delta_mask_signal(57, "101102")
    def test_order_stability(self):
        self.assertFalse(strata_order_stable(46, 45))
        self.assertTrue(strata_order_stable(54, 45))
        with self.assertRaises(ValueError):
            strata_order_stable(float("nan"), 45)
    def test_status_invariants(self):
        s = tda121_status()
        self.assertEqual(s["rate"], 0.05); self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertTrue(s["flags"]["svd_removed"])
        self.assertFalse(s["placement_predicts_pin"])
        self.assertFalse(s["topology_predicts_pin_success"])
        self.assertFalse(s["land_sea_order_stable"])
        self.assertFalse(s["candidate6097_adopted"])
        self.assertFalse(s["gate_retune_adopted"])
        self.assertTrue(s["pack120_seal_rescore_exact"])
        self.assertEqual(STRATA_CAP19["goldend28"]["ham_median"], 54)
        self.assertEqual(STRATA_CAP19["goldend28"]["records"], 227)
        self.assertIn("tda121", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 138)
        a = audit(); self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 138)
        self.assertEqual(len(inference()["close"]), 16)

if __name__ == "__main__":
    unittest.main()
