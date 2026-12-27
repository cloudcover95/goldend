# SPDX-License-Identifier: MIT
import math, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend import web3node as w

class TestEventHorizon(unittest.TestCase):
    def test_sovereign_state(self):
        p = [100 + i * 0.5 + math.sin(i) for i in range(40)]
        st = w.sovereign_state(p, [1.0] * 40)
        self.assertIn(st["phase"], w.PHASES); self.assertTrue(0 <= st["efficiency"] <= 1)
        with self.assertRaises(ValueError): w.sovereign_state([1, 2])
        with self.assertRaises(ValueError): w.sovereign_state([100, -1, 2, 3])
    def test_polarity_mesh_7in(self):
        m = w.polarity_mesh_project([1, -1, 2, 0.5, -0.5, 0.1, 3])
        self.assertEqual(len(m["trits"]), 7); self.assertTrue(all(t in (-1, 0, 1) for t in m["trits"]))
        self.assertAlmostEqual(sum(m["attn_res"]), 1.0, places=5)
        self.assertEqual(m, w.polarity_mesh_project([1, -1, 2, 0.5, -0.5, 0.1, 3]))
        with self.assertRaises(ValueError): w.polarity_mesh_project([1, 2, 3])
    def test_fold_horizon(self):
        flat = [100.0] * 30
        calm = w.event_horizon_fold(flat)
        self.assertEqual(calm["signal"], 0)
        spike = [100.0] * 29 + [130.0]
        hot = w.event_horizon_fold(spike, [1.0] * 29 + [9.0])
        self.assertTrue(hot["horizon"]); self.assertFalse(hot["chain"])
    def test_meteor_deterministic(self):
        a, b = w.kinematic_meteor("s1", 60, 1), w.kinematic_meteor("s1", 60, 1)
        self.assertEqual(a, b); self.assertNotEqual(a["trits"], w.kinematic_meteor("s2", 60, 1)["trits"])
        with self.assertRaises(ValueError): w.kinematic_meteor(bias=2)
    def test_backtest_synthetic(self):
        r1, r2 = w.backtest_synthetic("synthetic", 240), w.backtest_synthetic("synthetic", 240)
        self.assertEqual(r1, r2); self.assertTrue(r1["paper"]); self.assertFalse(r1["broker"])
        self.assertTrue(0 <= r1["hit_rate"] <= 1)

if __name__ == "__main__":
    unittest.main()
