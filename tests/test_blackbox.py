# SPDX-License-Identifier: MIT
import math, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend.blackbox import *

class T(unittest.TestCase):
    def test_hadamard_exact(self):
        self.assertEqual(hadamard_cascade([1, 0, 0, 0]), [0.5, 0.5, 0.5, 0.5])
        h = hadamard_cascade([1, 2, 3])  # pad4, truncate
        self.assertEqual(len(h), 3)
        self.assertAlmostEqual(h[0], 6 / 2)
    def test_sparse_route_dense_parity(self):
        x = [1.0, 2.0, 3.0]; w = [[1, -1, 0], [0, 1, -1]]
        self.assertEqual(bitwise_sparse_route(x, w), [-1.0, -1.0])
        self.assertEqual(bitwise_sparse_route(x, w, [2, 1], [1, 3]), [0.0, -7.0])
        with self.assertRaises(ValueError): bitwise_sparse_route(x, [[2, 0, 0]])
    def test_tda_no_svd(self):
        r = trit_tda([[1, 0], [0, 1]], [[1, 0], [0, 1]])
        self.assertEqual(r["frob_penalty"], 0.0); self.assertEqual(r["ham"], 0)
        self.assertFalse(r["svd"]); self.assertFalse(r["eigen"])
    def test_manifold_qmark(self):
        r = manifold_state([100, 101, 99, 102, 104, 103, 105, 107])
        self.assertTrue(0 <= r["q_mark"] <= 1); self.assertIsNone(r["identity_drift"])
        self.assertFalse(r["svd"])
    def test_graph_provenance(self):
        g = GraphBlackbox(); a = g.post({"x": 1.0}); b = g.post({"x": 2.0}, depends_on=[a])
        self.assertEqual(g.provenance(b), [b, a])
        self.assertEqual(g.query_similar([1.0])[0]["ham"], 0)
    def test_brain_blind_client_deterministic(self):
        self.assertEqual(sovereign_infer("t", [1, 2]), sovereign_infer("t", [1, 2]))
        self.assertFalse(blind_pass([1, -2, 3])["svd"])
        with self.assertRaises(ValueError): local_client([1], "http://example.com")
    def test_friedman_known(self):
        r = friedman_test([[1, 2, 3]] * 4)
        self.assertAlmostEqual(r["chi_square"], 8.0)
        self.assertAlmostEqual(r["p_value"], math.exp(-4), places=6)
        self.assertAlmostEqual(r["kendall_w"], 1.0)
        ties = friedman_test([[1, 1, 2], [1, 1, 2]])
        self.assertGreaterEqual(ties["chi_square"], 0)
    def test_flagstaff_training_and_gates(self):
        m = train_flagstaff(); self.assertEqual(m["accuracy"], 1.0)
        self.assertEqual(m["samples"], 19 * 8)
        g = gate_treatments()
        self.assertEqual(g["treatments"][0], "flagstaff_and")
        # AND + perceptron zero errors every block; majority/any worse
        self.assertTrue(all(b[0] == 0 and b[3] == 0 for b in g["blocks_errors"]))
        self.assertGreater(g["friedman"]["chi_square"], 0)
        self.assertLess(g["friedman"]["p_value"], 0.001)
    def test_inference_receipt_gate(self):
        r = inference(); self.assertTrue(r["accepted"])
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertFalse(inference(generator=lambda c: [1, 1, 1, 1])["accepted"])
        self.assertEqual(inference()["receipt"]["close"], r["receipt"]["close"])
        self.assertTrue(any("dropped_model_pull" in a["status"] for a in r["audit"]))
if __name__ == "__main__":
    unittest.main()
