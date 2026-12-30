# SPDX-License-Identifier: MIT
import sys, unittest
sys.path.insert(0, ".")
from goldend.juniorjepa import residual_fork

class TestResidualHead(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = residual_fork(episodes=6, steps=80)
    def test_zero_head_is_persistence(self):
        for v in self.r["branches"].values():
            self.assertEqual(v["zero_head_max_delta"], 0.0)
    def test_residual_beats_persistence_physical(self):
        for v in self.r["branches"].values():
            e = v["residual_eval"]
            self.assertLess(e["decoded_error"]["pos_m"],
                            e["persistence_error"]["pos_m"])
            self.assertLess(e["decoded_error"]["speed"],
                            e["persistence_error"]["speed"])
    def test_absolute_wins_latent_residual_wins_physical(self):
        for v in self.r["branches"].values():
            self.assertGreater(v["absolute_eval"]["mean_cosine"],
                               v["residual_eval"]["mean_cosine"])
            self.assertLess(v["residual_eval"]["decoded_error"]["pos_m"],
                            v["absolute_eval"]["decoded_error"]["pos_m"])
    def test_friedman_rank_order(self):
        f = self.r["friedman"]
        self.assertEqual(f["treatments"], ["persistence", "absolute", "residual"])
        self.assertEqual(f["rank_sums"], [36.0, 12.0, 24.0])
        self.assertEqual(f["chi_square"], 24.0)
if __name__ == "__main__":
    unittest.main()

class TestAblationFork(unittest.TestCase):
    def test_arms_isolate_factors_smoke(self):
        from goldend.juniorjepa import ablation_fork
        r = ablation_fork(steps=2)
        self.assertEqual(len(r["arms"]), 5)
        for v in r["branches"].values():
            self.assertEqual(set(v["arms"]), set(r["arms"]))
            f3 = v["arms"]["planned_masked_lam075_f3"]
            self.assertTrue(f3["planned_action"])
            self.assertEqual(f3["loss_dims"], "phys")
            self.assertEqual(f3["lambda_sigreg_grad"], 0.75)
            lam0 = v["arms"]["planned_masked_lam0"]
            self.assertEqual(lam0["lambda_sigreg_grad"], 0.0)
        self.assertEqual(len(r["friedman"]["rank_sums"]), 5)
