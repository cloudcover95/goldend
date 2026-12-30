# SPDX-License-Identifier: MIT
import unittest
from goldend.tda_strata115 import (
    spearman, matched_null_n, outside_band, tda_strata_status,
    inference, STRATA_MATCHED19, PIN_OK_SHARE_RAW,
    PIN_OK_SHARE_DEDUPED)
from goldend.ecosystem import MODULE_MAP, audit

class TestTdaStrata115(unittest.TestCase):
    def test_spearman_ties_and_zero_variance(self):
        self.assertEqual(spearman([1, 2, 3], [1, 2, 3]), 1.0)
        self.assertEqual(spearman([1, 2, 3], [3, 2, 1]), -1.0)
        # all pin:live strata: undefined, never 0
        self.assertIsNone(spearman([1, 1, 1], [45, 46, 52]))
        # tie-averaged: pin_share pattern from bench
        self.assertEqual(
            spearman([0.9375, 1, 1, 0.1719, 1, 1],
                     [58, 53, 54, 55, 54, 53]), -0.8008)
    def test_matched_null_n(self):
        self.assertEqual(matched_null_n(3823, 1976), 1976)
        with self.assertRaises(ValueError): matched_null_n(10, 11)
        with self.assertRaises(ValueError): matched_null_n(10, 0)
    def test_outside_band(self):
        self.assertTrue(outside_band(58, [60, 60]))
        self.assertFalse(outside_band(60, [60, 60]))
        with self.assertRaises(ValueError):
            outside_band(float("nan"), [0, 1])
    def test_rejects_nonfinite_and_short(self):
        with self.assertRaises(ValueError):
            spearman([1, float("inf"), 3], [1, 2, 3])
        with self.assertRaises(ValueError): spearman([1, 2], [1, 2])
    def test_status_invariants(self):
        s = tda_strata_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertFalse(s["placement_predicts_pin"])
        self.assertFalse(s["topology_predicts_pin_success"])
        self.assertTrue(s["real_outside_both_nulls_all_planes"])
        self.assertFalse(s["gate_retune_adopted"])
        self.assertEqual(STRATA_MATCHED19["goldend28"]["ham_median"], 52)
        self.assertEqual(len(PIN_OK_SHARE_RAW), len(PIN_OK_SHARE_DEDUPED))
        self.assertIn("tda_strata115", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 142)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 142)
        self.assertEqual(len(inference()["close"]), 16)

if __name__ == "__main__":
    unittest.main()
