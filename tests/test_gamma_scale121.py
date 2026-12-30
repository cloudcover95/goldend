import sys, unittest
sys.path.insert(0, ".")
from goldend.gamma_scale121 import (gamma_of, cap_of,
    capped_sum_pair, merge_gamma_pairs, drive_parity, NAMES)
from goldend.core import junior_absmean


class GammaScale121(unittest.TestCase):
    def setUp(self):
        self.xs = [10.0, -10.0, 0.0, 0.0, 3.0, -2.0, 0.25,
                   -0.5, 7.0, -7.0, 1.0, 0.0]

    def test_gamma_is_junior_absmean_scale(self):
        self.assertEqual(gamma_of(self.xs)["gamma"],
                         junior_absmean(self.xs)["scale"])

    def test_drive_parity(self):
        p = drive_parity(self.xs)
        self.assertTrue(p["gamma_equal_6dp"], p)
        self.assertTrue(p["trits_equal"], p)
        self.assertTrue(p["active_equal"], p)

    def test_zero_guard(self):
        self.assertEqual(gamma_of([0.0] * 8)["trits"], [0] * 8)
        self.assertEqual(gamma_of([])["gamma"], 0.0)

    def test_merge_pairs_exact_under_full_cap(self):
        cap = cap_of(self.xs)
        pairs = [capped_sum_pair(self.xs[:5], cap),
                 capped_sum_pair(self.xs[5:], cap)]
        self.assertAlmostEqual(merge_gamma_pairs(pairs),
                               gamma_of(self.xs)["gamma"],
                               places=12)

    def test_averaging_shard_gammas_is_not_exact(self):
        # binding counterexample: naive average of shard
        # gammas (each with its OWN cap) != canonical gamma
        a = gamma_of(self.xs[:4])["gamma"]
        b = gamma_of(self.xs[4:])["gamma"]
        naive = (a + b) / 2
        self.assertNotAlmostEqual(naive,
                                  gamma_of(self.xs)["gamma"],
                                  places=6)

    def test_names_rigid(self):
        self.assertEqual(NAMES["wire_math"],
                         "winsor_p95_junior_absmean_i2s")
        self.assertIn("junior_absmean", NAMES["function"])


if __name__ == "__main__":
    unittest.main()
