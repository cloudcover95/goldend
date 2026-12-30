import sys, unittest
sys.path.insert(0, ".")
from goldend.seqmodel121 import TritLinear, LatentPredictor


class SeqModel121(unittest.TestCase):
    def test_prequantized_parity_reported(self):
        w = [[0.8, -0.4, 0.2], [0.1, 0.9, -0.7]]
        tl = TritLinear(w)
        d = tl.parity(w, [1.0, 0.5, -0.25])
        self.assertLess(d, 0.6)  # lossy, bounded, reported

    def test_predict_coherent_context(self):
        p = LatentPredictor(dim=8)
        ctx = [[1, 1, 0, -1, 1, 0, 1, -1]] * 3
        out = p.predict(ctx)
        self.assertFalse(out["abstained"])
        self.assertEqual(out["weights_label"],
                         "seeded_fixture_not_learned")

    def test_abstains_on_incoherent_context(self):
        p = LatentPredictor(dim=8)
        ctx = [[1] * 8, [-1] * 8, [1] * 8, [-1] * 8]
        out = p.predict(ctx)
        self.assertTrue(out["abstained"])


if __name__ == "__main__":
    unittest.main()
