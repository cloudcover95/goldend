import sys, unittest
sys.path.insert(0, '/home/hatch/workspace/juniorcloud/goldend')
from goldend.jepa_gate121 import evaluate, route_score, jepa_gate121_status, SEED_RECORDS

class TestJepaGate121(unittest.TestCase):
    def test_three_seeds_nominal(self):
        for r in SEED_RECORDS:
            self.assertEqual(evaluate(r)["verdict"], "NOMINAL", r)
    def test_seed_scores_exact(self):
        scores = [evaluate(r)["route_score"] for r in SEED_RECORDS]
        self.assertEqual(scores, [13, 13, 13])
    def test_tradeoff_shape_holds(self):
        arm = {"sigreg_delta_pct": -30.0, "cos_delta": -0.02, "ppl_delta": 0.1}
        self.assertEqual(evaluate(arm)["verdict"], "HOLD")
    def test_control_self_rejects(self):
        arm = {"sigreg_delta_pct": 0.0, "cos_delta": 0.0, "ppl_delta": 0.0}
        self.assertEqual(evaluate(arm)["verdict"], "REJECT")
    def test_route_key(self):
        self.assertEqual(route_score((1, 1, 1)), 33)
        self.assertEqual(route_score((-1, -1, -1)), -87)
    def test_status(self):
        st = jepa_gate121_status()
        self.assertEqual(st["nominal_count"], 3)
        self.assertFalse(st["flags"]["train"])
if __name__ == "__main__":
    unittest.main()
