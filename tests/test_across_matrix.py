# SPDX-License-Identifier: MIT
import sys, unittest
sys.path.insert(0, __file__.rsplit("/tests/", 1)[0])
from goldend.across_matrix import (across_asymmetry, horizon_radius,
    horizon_class, horizon_partition, gate_from_qmark, meteor_row,
    across_matrix, training_records, web3node_surface, inference)
from goldend.trit_filter import pure_distance

class AcrossMatrix(unittest.TestCase):
    def test_asymmetry_exact(self):
        q, r = [1, 0, -1, 1], [0, 0, 1, -1]
        a = across_asymmetry(q, r)
        self.assertEqual(a["delta_D"], 11 * (a["eq"] - a["er"]))
        self.assertEqual(a["key"], pure_distance(q, r)["key"])
    def test_horizon_partition_abstain(self):
        q = [1] * 64
        p = horizon_partition(q, [("self", q), ("flip", [-1] * 64)])
        self.assertEqual(p["counts"]["inside"], 1)
        self.assertEqual(p["counts"]["escaped"], 1)
        self.assertEqual(p["D_h"], horizon_radius(64, -320))
        p2 = horizon_partition(q, [("flip", [-1] * 64)])
        self.assertEqual(p2["signal"], 0)  # nothing inside: abstain
        self.assertEqual(horizon_class(p["D_h"] + 50, p["D_h"]), "photon")
    def test_gate_from_qmark_monotone(self):
        g0, _ = gate_from_qmark(0.0, 0.2, 0.2)
        g1, q = gate_from_qmark(3.0, 0.6, 0.2)
        self.assertGreater(g1, g0); self.assertTrue(q["horizon"])
    def test_meteor_deterministic_classes(self):
        a = meteor_row(1400, 1344, 64, seed="x")
        b = meteor_row(1400, 1344, 64, seed="x")
        self.assertEqual(a, b); self.assertEqual(a["class"], "photon")
        self.assertEqual(a["weight"], 1.0)
        self.assertIsNotNone(a["captured_tick"])
        far = meteor_row(5000, 1344, 64, seed="x")
        self.assertEqual(far["class"], "escaped")
        self.assertIsNone(far["captured_tick"]); self.assertEqual(far["weight"], 0.1)
        self.assertEqual(meteor_row(1000, 1344, 64)["captured_tick"], 0)
    def test_across_matrix_transpose(self):
        m = across_matrix([("a", [1, 1, 0]), ("b", [-1, -1, 0])],
                          [("r1", [1, 0, 0]), ("r2", [-1, 0, 0])])
        self.assertEqual(m["row_best_centroid"], ["a", "b"])
        self.assertEqual(m["centroid_best_row"], ["r1", "r2"])
    def test_training_records_chain(self):
        out = training_records([("d", [1] * 64)],
                               [("r1", "d", [1] * 64), ("r2", "d", [-1] * 64)])
        self.assertEqual(out["counts"]["inside"], 1)
        self.assertEqual(out["records"][1]["prev"],
                         out["records"][0]["receipt"]["close"])
        self.assertEqual(out["chain_tip"], out["records"][1]["receipt"]["close"])
    def test_web3node_surface_full(self):
        s = web3node_surface([100 + i * 0.3 + ((i * 7) % 5) for i in range(80)],
                             [1 + (i % 3) for i in range(80)])
        for k in ("inference", "quantum_mark", "entropy_phase",
                  "trajectory_matrix", "liquidity_splash", "sovereign_state",
                  "polarity_mesh", "event_horizon_fold", "kinematic_meteor",
                  "backtest_synthetic", "scaling_rail", "generate_side",
                  "msb_pack_hex", "receipt"):
            self.assertIn(k, s)
        self.assertFalse(s["event_horizon_fold"]["chain"])
        self.assertTrue(s["generate_side"]["accepted"])
        bad = web3node_surface([100 + i for i in range(40)],
                               generator=lambda ctx: [1, 1, 1, 1])
        self.assertFalse(bad["generate_side"]["accepted"])  # chain +1 illegal
    def test_rejected_not_repaired(self):
        with self.assertRaises(ValueError): across_asymmetry([2], [1])
        with self.assertRaises(ValueError): web3node_surface([1, -2] * 10)
        with self.assertRaises(ValueError): meteor_row(float("nan"), 0, 64)
    def test_inference_receipt(self):
        r = inference(); self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertEqual(sum(r["counts"].values()), 3)

if __name__ == "__main__":
    unittest.main()
