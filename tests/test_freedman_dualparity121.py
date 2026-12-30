import sys, unittest
from fractions import Fraction
sys.path.insert(0, '/home/hatch/workspace/juniorcloud/goldend')
from goldend.freedman_dualparity121 import (ladder, ladder_rung, redundant,
    FreedmanFilter, freedman_dualparity121_status)

class TestFreedmanDualParity121(unittest.TestCase):
    def test_identical_zero(self):
        r = ladder_rung([1, 0, -1], [1, 0, -1])
        self.assertEqual(r["D"], Fraction(0, 1)); self.assertEqual(r["J"], Fraction(1, 1))
    def test_opposite_two(self):
        r = ladder_rung([1, 1], [-1, -1])
        self.assertEqual(r["D"], Fraction(2, 1)); self.assertEqual(r["oppose_mass"], Fraction(1, 1))
    def test_disjoint_one(self):
        r = ladder_rung([1, 0], [0, -1])
        self.assertEqual(r["J"], Fraction(0, 1)); self.assertEqual(r["D"], Fraction(1, 1))
    def test_axis_contract(self):
        with self.assertRaises(ValueError):
            ladder_rung([1, 0], [1, 0, 1])
    def test_ladder_sorted_and_weighted(self):
        rungs = ladder([[1, 1, 0], [1, 0, 0], [-1, -1, 0]])
        self.assertEqual(rungs[0]["idx"], 0)
        self.assertLessEqual(rungs[0]["D"], rungs[-1]["D"])
        self.assertIn("d_weighted", rungs[0])
    def test_redundant_eps(self):
        self.assertTrue(redundant([1, 1, 0], [1, 1, 0]))
        self.assertFalse(redundant([1, 1, 0], [-1, -1, 0]))
    def test_filter_gate_and_chain(self):
        f = FreedmanFilter(dim=64)
        q = [1] * 64
        row = f.filter(q, [[1] * 64, [-1] * 64])
        self.assertEqual(row["kept"], [0])
        self.assertEqual(len(row["close"]), 16)
        row2 = f.filter(q, [[1] * 64])
        self.assertNotEqual(row["close"], row2["close"])
    def test_status(self):
        st = freedman_dualparity121_status()
        self.assertIn("wrong_axis_indexing", st["defects_not_carried"])
        self.assertFalse(st["flags"]["svd"])
if __name__ == "__main__":
    unittest.main()
