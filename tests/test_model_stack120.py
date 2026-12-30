import math, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from goldend.model_stack120 import (bypass, decode, encode, forward,
                                    pack_block, pack_nib, residual,
                                    rope_dot, rope_rotate, ternary_project,
                                    unpack_nib)

class TestModelStack120(unittest.TestCase):
    def test_tokenizer_roundtrip(self):
        self.assertEqual(decode(encode("hello field")), "hello field")

    def test_rope_norm_and_relative(self):
        v = [0.3, -0.7, 0.5, 0.1]
        r = rope_rotate(v, 5)
        self.assertAlmostEqual(sum(x * x for x in r), sum(x * x for x in v), places=9)
        self.assertAlmostEqual(rope_dot(v, v, 3, 7), rope_dot(v, v, 0, 4), places=7)

    def test_projection_and_residual(self):
        out, meta = ternary_project([1.0, -2.0, 0.5, 0.0],
                                    [[1.0, 1.0, -1.0, 0.0], [0.0, 2.0, 1.0, -1.0]])
        self.assertEqual(len(out), 2)
        self.assertEqual(residual([1.0, 2.0], [0.0, 0.0]), [1.0, 2.0])

    def test_nibble_pack_roundtrip(self):
        trits = [1, 0, -1, 1, -1, -1, 0, 1, 1]
        self.assertEqual(unpack_nib(pack_nib(trits), len(trits)), trits)
        blk = pack_block(trits)
        self.assertEqual(blk["lane"], "nibble4"); self.assertEqual(blk["n"], 9)

    def test_bypass_cannot_skip_guard(self):
        with self.assertRaises(ValueError):
            bypass("guard", lambda x: x, [1.0])
        self.assertEqual(bypass("projection", lambda x: x, [2.0]), [2.0])

    def test_forward_shape(self):
        rows = [[((i * 7 + j * 13) % 5 - 2) / 2.0 for j in range(64)] for i in range(8)]
        r = forward("field", rows)
        self.assertEqual(len(r["out"]), 8)

if __name__ == "__main__":
    unittest.main()
