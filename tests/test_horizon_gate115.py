# SPDX-License-Identifier: MIT
import unittest
from goldend.horizon_gate115 import (
    gate_curve, matched_coverage, compare, horizon_gate_status,
    inference, PREREGISTERED_GATES)
from goldend.ecosystem import MODULE_MAP

class TestHorizonGate115(unittest.TestCase):
    def test_gate_curve_preregistered(self):
        pairs = [(10, True), (0, True), (-150, False), (-400, False)]
        g = gate_curve(pairs)
        self.assertEqual(list(g), [str(x) for x in PREREGISTERED_GATES])
        self.assertEqual(g["0"], {"covered": 2, "coverage": 0.5,
                                  "acc_covered": 1.0})
        self.assertEqual(g["-320"]["covered"], 3)
    def test_matched_coverage_ranks_by_key(self):
        pairs = [(0, False), (100, True), (50, True), (-100, False)]
        m = matched_coverage(pairs, fractions=(0.5, 1.0))
        self.assertEqual(m["0.5"]["acc"], 1.0)
        self.assertEqual(m["1.0"]["acc"], 0.5)
    def test_compare_delta(self):
        bar = [(10, False), (0, False)]
        s1 = [(10, True), (0, True)]
        c = compare(bar, s1)
        self.assertTrue(c["slice1_wins_all_matched"])
        self.assertEqual(c["delta_acc"]["1.0"], 1.0)
    def test_rejects_empty_and_nonfinite(self):
        with self.assertRaises(ValueError): gate_curve([])
        with self.assertRaises(ValueError):
            matched_coverage([(float("inf"), True)])
        with self.assertRaises(ValueError):
            matched_coverage([(1, True)], fractions=(0,))
    def test_status_invariants(self):
        s = horizon_gate_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k,v in s["flags"].items() if k!="svd_removed"))
        self.assertTrue(s["flags"]["svd_removed"])
        self.assertFalse(s["gate_tuning_on_eval"])
        self.assertFalse(s["routing_default"])
        self.assertIn("horizon_gate115", MODULE_MAP)
        self.assertEqual(len(inference()["close"]), 16)

if __name__ == "__main__":
    unittest.main()
