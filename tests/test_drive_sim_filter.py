# SPDX-License-Identifier: MIT
import math, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend.drive_sim_filter import (EpisodeFilter, archive_layout,
    batch_episode_topk, fds, fold_state, novelty_dedupe,
    prune80_stability, status, trit_ham)

KIN = [0.1, 0.2, 0.05, 3.0, 5.0, 0.0, 0.1, 2.8]
BEAMS = [6.0 + 2.0 * math.sin(i / 360 * 2 * math.pi) for i in range(360)]

class DriveSimFilter(unittest.TestCase):
    def test_fold_dim64_gaia_ms(self):
        s = fold_state(BEAMS, KIN)
        self.assertEqual(len(s["trits"]), 64)
        self.assertEqual(len(s["i2s_hex"]), 32)
        self.assertTrue(s["svd_removed"])
        self.assertFalse(any(s["flags"].values()))
    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError):
            fold_state([float("nan")] * 10, KIN)
    def test_ham_trit_positions_not_bits(self):
        self.assertEqual(trit_ham([1], [-1]), 1)  # 2 bits, 1 position
    def test_prune80_smooth_holds(self):
        r = prune80_stability(BEAMS, KIN)
        self.assertGreaterEqual(r["stability"], 0.72)
        self.assertEqual(r["retained"], 72)
    def test_fds_late_fusion(self):
        a = [1] * 64; b = [-1] * 32 + [1] * 32
        r = fds(a, b)
        self.assertEqual(r["fusion"], "LATE_LEVEL")
        self.assertEqual(r["speed_scale"], 0.78)
    def test_early_exit_stall_and_collision(self):
        f = EpisodeFilter(stall_k=3)
        t = fold_state(BEAMS, KIN)["trits"]
        out = [f.step(vel=0, clearance=3, q_mark=0, stability=0.9, trits=t)
               for _ in range(3)]
        self.assertEqual(out[-1]["reason"], "STALL_LOOP")
        g = EpisodeFilter()
        self.assertEqual(g.step(vel=2, clearance=0, q_mark=0, stability=0.9,
                                trits=t)["reason"], "COLLISION_HORIZON")
    def test_batch_topk_exact_prune(self):
        golden = [1] * 24 + [-1] * 8 + [0] * 32
        eps = [golden, [0] * 64, [1] * 20 + [0] * 44]
        r = batch_episode_topk(golden, eps, min_dot=14, top_k=2)
        self.assertEqual(r["hits"][0]["index"], 0)
        self.assertEqual(r["pruned"], 1)
    def test_dedupe_and_layout_and_status(self):
        self.assertEqual(novelty_dedupe([[1] * 64, [1] * 64])["kept"], [0])
        self.assertEqual(archive_layout(0.9), "csr")
        self.assertEqual(archive_layout(0.5), "bitcos")
        self.assertEqual(archive_layout(0.3), "base243")
        self.assertEqual(status()["registry"]["slots"], 28)

if __name__ == "__main__":
    unittest.main()
