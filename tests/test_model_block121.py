import sys, unittest
sys.path.insert(0, '/home/hatch/workspace/juniorcloud/goldend')
from goldend.model_block121 import (rmsnorm, attention, block, make_weights,
                                    generate, forward_ids, model_block121_status)
from goldend.model_stack120 import encode

class TestModelBlock121(unittest.TestCase):
    def test_rmsnorm_unit(self):
        y = rmsnorm([3.0, 4.0, 0.0, 0.0])
        ms = sum(v * v for v in y) / len(y)
        self.assertAlmostEqual(ms, 1.0, places=5)
    def test_causality(self):
        w = make_weights(16, 1)
        a = forward_ids(encode("field"), w, dim=16)
        b_ids = encode("field") + [200]
        from goldend.model_block121 import block as blk
        from goldend.model_stack120 import embed, rope_rotate
        seq1 = [rope_rotate(embed([t], 16), pos=i) for i, t in enumerate(encode("field"))]
        seq2 = [rope_rotate(embed([t], 16), pos=i) for i, t in enumerate(b_ids)]
        o1 = blk(seq1, w["layers"][0]); o2 = blk(seq2, w["layers"][0])
        for x, y in zip(o1, o2):
            for u, v in zip(x, y):
                self.assertAlmostEqual(u, v, places=9)
    def test_generate_deterministic(self):
        w = make_weights(16, 2)
        a = generate("field state", w, max_new=6, dim=16)
        b = generate("field state", w, max_new=6, dim=16)
        self.assertEqual(a, b)
        self.assertTrue(len(a) >= len("field state"))
    def test_top_p_runs(self):
        w = make_weights(16, 1)
        out = generate("sea", w, max_new=4, dim=16, top_p=0.9, seed=3)
        self.assertIsInstance(out, str)
    def test_status_absent_honest(self):
        st = model_block121_status()
        self.assertIn("learned_weights_juniorllm_overlay", st["still_absent"])
        self.assertEqual(st["ecosystem_modules"], 133)
if __name__ == "__main__":
    unittest.main()
