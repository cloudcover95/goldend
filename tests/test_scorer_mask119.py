# SPDX-License-Identifier: MIT
import unittest
from goldend.ecosystem import MODULE_MAP
from goldend.scorer_mask119 import MEASURED, scorer_mask119_status, verdict


class TestScorerMask119(unittest.TestCase):
    def test_measured(self):
        self.assertEqual(MEASURED["mask"], "111111")
        self.assertEqual(MEASURED["hottest_domain"], "kernel_engines")
        self.assertEqual(max(MEASURED["domain_keys"].values()), -100)
        self.assertEqual(sum(MEASURED["routes"].values()), 702)
        self.assertEqual(MEASURED["peaks_frozen_116_117_118_of_6"], 6)
        self.assertEqual(MEASURED["delta_117_118_mask_gate320"], "100100")
        self.assertEqual(MEASURED["delta_hottest_domain"], "landsea_sim")
        self.assertEqual(max(MEASURED["delta_domain_keys"].values()), -108)
        self.assertEqual(sum(MEASURED["delta_routes"].values()), 107)
        self.assertEqual(MEASURED["saturation_n_median"], 45.0)
        self.assertEqual(MEASURED["projected_peak_movement"], {})
        self.assertTrue(MEASURED["reproduction_exact"])
        self.assertEqual(len(MODULE_MAP), 141)

    def test_verdict_no_silent_default(self):
        v = verdict()
        self.assertTrue(v["delta_size_rule_quantified"])
        self.assertFalse(v["jepa_slice_triggered"])
        self.assertFalse(v["silent_default_change"])
        s = scorer_mask119_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertTrue(s["flags"]["svd_removed"])
        self.assertFalse(s["watts_measured"])


if __name__ == "__main__":
    unittest.main()
