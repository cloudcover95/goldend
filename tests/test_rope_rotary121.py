import math, sys, unittest
sys.path.insert(0, ".")
from goldend.rope_rotary121 import (rope_rotate, rope_dot,
    angle_table, rope_rotate_tabled)
from goldend.model_stack120 import rope_rotate as legacy_rotate


class RopeRotary121(unittest.TestCase):
    def setUp(self):
        self.v = [0.5, -1.25, 2.0, 0.75, -0.5, 1.5, 0.25, -2.0]

    def test_parity_with_model_stack_copy(self):
        for pos in (0, 1, 7, 64, 511):
            self.assertEqual(rope_rotate(self.v, pos),
                             legacy_rotate(self.v, pos))

    def test_norm_preserved(self):
        for pos in (1, 13, 200):
            r = rope_rotate(self.v, pos)
            self.assertAlmostEqual(
                sum(x * x for x in r),
                sum(x * x for x in self.v), places=9)

    def test_relative_property(self):
        q = [1.0, 0.5, -0.25, 2.0]
        k = [0.75, -1.0, 0.5, 0.25]
        a = rope_dot(q, k, 10, 4)
        b = rope_dot(q, k, 6, 0)
        self.assertAlmostEqual(a, b, places=9)

    def test_pos_zero_identity(self):
        self.assertEqual(rope_rotate(self.v, 0), self.v)

    def test_odd_dim_tail_untouched(self):
        v = [1.0, 2.0, 3.0]
        r = rope_rotate(v, 5)
        self.assertEqual(r[2], 3.0)
        self.assertEqual(len(r), 3)

    def test_tabled_parity(self):
        table = angle_table(len(self.v), 300)
        for pos in (0, 3, 42, 299):
            self.assertEqual(rope_rotate_tabled(self.v, pos, table),
                             rope_rotate(self.v, pos))


if __name__ == "__main__":
    unittest.main()
