# SPDX-License-Identifier: MIT
import unittest
from goldend.scorer_mask117 import MEASURED, scorer_mask117_status, verdict


class TestScorerMask117(unittest.TestCase):
    def test_measured(self):
        self.assertEqual(MEASURED["mask"], "111111")
        self.assertEqual(MEASURED["hottest_domain"], "kernel_engines")
        self.assertEqual(max(MEASURED["domain_keys"].values()), -100)
        self.assertEqual(sum(MEASURED["routes"].values()), 638)
        self.assertEqual(MEASURED["delta_hottest_domain"], "landsea_sim")
        self.assertEqual(max(MEASURED["delta_domain_keys"].values()), -104)
        self.assertTrue(MEASURED["reproduction_exact"])

    def test_verdict_no_silent_default(self):
        v = verdict()
        self.assertTrue(v["delta_mask_candidate_falsified_gate320"])
        self.assertTrue(v["delta_keys_discriminate"])
        self.assertFalse(v["silent_default_change"])
        s = scorer_mask117_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items() if k != "svd_removed"))
        self.assertTrue(s["flags"]["svd_removed"])
        self.assertFalse(s["watts_measured"])


if __name__ == "__main__":
    unittest.main()
