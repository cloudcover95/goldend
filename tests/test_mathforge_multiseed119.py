# SPDX-License-Identifier: MIT
import unittest
from goldend.mathforge_multiseed119 import (
    ARMS, verdict, mathforge_multiseed119_status, inference)
from goldend.ecosystem import MODULE_MAP

class TestMathforgeMultiseed119(unittest.TestCase):
    def test_preregistered_confirm_met(self):
        v = verdict()
        d = v["paired_masked_lam05_minus_lam0"]
        self.assertEqual(d["per_seed"], [0.004321, 0.000617, 0.006893])
        self.assertEqual(d["mean"], 0.003944)
        self.assertEqual(d["positive"], 3)
        self.assertTrue(v["lam05_confirmed_vs_lam0"])
        self.assertFalse(v["silent_default_change"])

    def test_not_separated_from_lam075(self):
        v = verdict()
        d = v["paired_masked_lam05_minus_lam075"]
        self.assertEqual(d["positive"], 2)
        self.assertLess(d["mean"], d["sd"])
        self.assertFalse(v["lam05_separated_from_lam075"])
        self.assertTrue(v["sigreg_monotone_every_seed"])

    def test_aggregate_means(self):
        s = mathforge_multiseed119_status()
        a = s["aggregate_n3"]
        self.assertEqual(a["lam0.0_masked_accuracy"]["mean"], 0.80463)
        self.assertEqual(a["lam0.5_masked_accuracy"]["mean"], 0.808573)
        self.assertEqual(a["lam0.75_masked_accuracy"]["mean"], 0.806859)
        self.assertGreater(a["lam0.5_copy_gated_accuracy"]["mean"],
                           a["lam0.0_copy_gated_accuracy"]["mean"])
        for seed in ARMS.values():
            for masked, cg, _sig in seed.values():
                self.assertGreater(cg, masked)

    def test_status_invariants(self):
        s = mathforge_multiseed119_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertEqual(s["ecosystem_modules"], 99)
        self.assertTrue(s["full_ce"]); self.assertTrue(s["copy_gate"])
        self.assertFalse(s["masked_ce"]); self.assertFalse(s["watts_measured"])
        self.assertFalse(any(s["flags"][k] for k in
                             ("mint", "socket", "fetch", "model_pull",
                              "ue5_launch", "ml_kem")))
        self.assertIn("mathforge_multiseed119", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 143)
        self.assertEqual(len(inference()["close"]), 16)
        self.assertEqual(len(s["close_256"]), 64)

if __name__ == "__main__":
    unittest.main()
