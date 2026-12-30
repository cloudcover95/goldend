"""parity_tanimoto120: proof claims pinned (exhaustive bench in
bench/parity_tanimoto120_bench.py, results json)."""
import sys, unittest
from fractions import Fraction
sys.path.insert(0, __file__.rsplit("/tests/", 1)[0])
from goldend.parity_tanimoto120 import (counts, tanimoto, gate_pass,
    energy_window, legacy_key, legacy_key_from_counts, pure_distance)
from goldend.ecosystem import MODULE_MAP

class TestParityTanimoto120(unittest.TestCase):
    def test_counts_and_j(self):
        q = [1, 0, -1, 1]; r = [1, 1, -1, -1]
        self.assertEqual(counts(q, r), (2, 1, 3, 4, 4))
        self.assertEqual(tanimoto(q, r), Fraction(1, 4))
    def test_parity_flips(self):
        q = [1, -1, 0, 1, -1]; r = [1, 1, -1, 0, -1]
        self.assertEqual(tanimoto([-x for x in q], [-x for x in r]), tanimoto(q, r))
        self.assertEqual(tanimoto(q, [-x for x in r]), -tanimoto(q, r))
    def test_zero_non_and_legacy_fp(self):
        q = [1] * 15 + [0] * 49; r = [0] * 15 + [1] * 15 + [0] * 34
        self.assertEqual(tanimoto(q, r), 0)
        self.assertEqual(legacy_key(q, r), -270)  # passes gate -320: defect
    def test_key_equivalence(self):
        q = [1, 0, -1, -1, 1]; r = [-1, 0, -1, 1, 1]
        self.assertEqual(legacy_key(q, r), legacy_key_from_counts(q, r))
        a, d, eq, er, u = counts(q, r)
        self.assertEqual(pure_distance(q, r) - pure_distance(r, q), 11 * (eq - er))
    def test_window_and_gate(self):
        self.assertEqual(energy_window(40, 1, 2), (20, 80))
        q = [1] * 40 + [0] * 24; r = [1] * 40 + [0] * 24
        self.assertTrue(gate_pass(q, r, 1, 2))
        self.assertEqual(len(MODULE_MAP), 141)

if __name__ == "__main__":
    unittest.main()
