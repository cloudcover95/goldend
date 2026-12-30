# SPDX-License-Identifier: MIT
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend.juniorjepa import (episode, encode_state, decode_state,
    cloned_fork, inference, heldout_fork, DIM, HORIZON)
from goldend.koirig import Craft
from goldend.ecosystem import audit, smoke, MODULE_MAP, inference as eco_inference

class T(unittest.TestCase):
    def test_encode_decode_roundtrip(self):
        c = Craft("sea", current=(0.3, -0.1)); c.x, c.z, c.y = 5.0, -10.0, 0.5
        c.yaw, c.speed, c.vy = 0.7, 3.0, -1.0
        v = encode_state(c, 1, -1); self.assertEqual(len(v), DIM)
        d = decode_state(v)
        self.assertAlmostEqual(d["x"], 5.0); self.assertAlmostEqual(d["z"], -10.0)
        self.assertAlmostEqual(d["yaw"], 0.7); self.assertAlmostEqual(d["speed"], 3.0)
        self.assertEqual(v[9], -1.0)  # sea kind trit
        self.assertEqual(encode_state(Craft("land"), 0, 0)[9], 1.0)
    def test_same_actions_physics_diverge(self):
        land, sea = episode("land", 1), episode("sea", 1)
        # identical trit action channels in encoding
        self.assertEqual([s[7:9] for s in land["states"]],
                         [s[7:9] for s in sea["states"]])
        self.assertNotEqual(land["final_pose"]["x"], sea["final_pose"]["x"])
    def test_cloned_fork_small(self):
        f = cloned_fork(episodes=3, steps=30)
        self.assertTrue(f["fork_diverged"])
        self.assertEqual(f["horizon_ticks"], HORIZON)
        for b in ("land", "sea"):
            e = f["branches"][b]["eval"]
            self.assertGreater(e["mean_cosine"], e["persistence_cosine"])
            self.assertIn("q_mark", f["branches"][b]["blackbox"]["manifold_speed"])
        self.assertEqual(f["friedman"]["treatments"],
                         ["persistence", "shared_clone", "fork"])
        self.assertLess(f["friedman"]["rank_sums"][2],
                        f["friedman"]["rank_sums"][0])
    def test_inference_chain_and_generator_gate(self):
        r = inference(episodes=2, steps=10)
        self.assertTrue(r["accepted"]); self.assertEqual(len(r["receipt_chain"]), 4)
        self.assertTrue(all(c["votes_passed"] == 6 for c in r["receipt_chain"]))
        self.assertEqual(r["close"], r["receipt_chain"][-1]["close"])
        bad = inference(generator=lambda ctx: [10.0, 10.0, 10.0, 10.0],
                        episodes=2, steps=5)
        self.assertFalse(bad["accepted"])  # chain trit rejected-not-repaired
    def test_heldout_formation3_beats_formation2(self):
        r = heldout_fork(steps=20)
        self.assertEqual(r["val_episode_ids"], [6, 7, 8, 9])
        for kind in ("land", "sea"):
            b = r["branches"][kind]
            self.assertGreater(
                b["formation3_eval"]["mean_cosine"],
                b["formation2_eval"]["mean_cosine"])
            self.assertLess(
                b["formation3_eval"]["decoded_error"]["pos_m"],
                b["persistence_eval"]["decoded_error"]["pos_m"])
        self.assertEqual(r["friedman"]["treatments"],
                         ["persistence", "formation2", "formation3"])
        self.assertLess(r["friedman"]["rank_sums"][2],
                        r["friedman"]["rank_sums"][1])
    def test_ecosystem_audit_aligned(self):
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["unmapped"], []); self.assertEqual(a["missing"], [])
        self.assertEqual(a["modules_on_disk"], a["modules_mapped"])
        self.assertEqual(a["layers"]["JuniorOS"] + a["layers"]["JuniorMCE"]
                         + a["layers"]["module"], a["modules_mapped"])
        for m in ("filters", "temporals", "actives", "juniorjepa", "ecosystem"):
            self.assertIn(m, MODULE_MAP)
    def test_ecosystem_smoke(self):
        s = smoke(); self.assertTrue(s["ok"], s)
        self.assertEqual(s["rails_planes_total"], 28)
        self.assertEqual(s["packers_dual"], {"gaia": "24", "ms": "49"})
        r = eco_inference(); self.assertTrue(r["audit"]["aligned"])
        self.assertEqual(r["receipt"]["votes_passed"], 6)

if __name__ == "__main__":
    unittest.main()
