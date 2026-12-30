# SPDX-License-Identifier: MIT
import itertools, unittest
from goldend import frameforge as ff
from goldend.frameforge122 import (MEASURED, candidate_settle,
                                   frameforge122_status, inference,
                                   verdict)
from goldend.frameforge119 import shared_floor_settle
from goldend.ecosystem import MODULE_MAP, audit


class TestFrameForge122(unittest.TestCase):
    def test_candidate_reaches_combined_target(self):
        names = sorted(ff.FIGHTERS)
        n = 0
        for size in (1, 2, 3, 4):
            for combo in itertools.combinations_with_replacement(
                    names, size):
                n += 1
                w = sum(ff.FIGHTERS[f]["weight"] for f in combo)
                self.assertAlmostEqual(candidate_settle(list(combo)),
                                       min(2.0, w / 113.0), places=5)
        self.assertEqual(n, MEASURED["multisets"])

    def test_current_pairs_half_target(self):
        for a, b in (("forge", "forge"), ("forge", "vesper"),
                     ("vesper", "vesper")):
            w = ff.FIGHTERS[a]["weight"] + ff.FIGHTERS[b]["weight"]
            self.assertAlmostEqual(shared_floor_settle([a, b]),
                                   min(2.0, w / 113.0) / 2, delta=3e-4)

    def test_load_sweep_rigid_zero(self):
        rigid = ff.Floor(ff.PLATFORMS[0])
        for w in (0, 113, 226, 452):
            self.assertEqual(rigid.step(load=w), 0.0)

    def test_bounds_sample(self):
        sb = ff.spawn_bounds()
        self.assertTrue(all(s["in_bounds"] for s in sb["spawns"]))
        self.assertEqual(sb["ledge_to_side_blast"],
                         MEASURED["ledge_to_side_blast"])
        self.assertTrue(ff.legal_check()["legal"])

    def test_status_verdict_ecosystem(self):
        s = frameforge122_status()
        self.assertEqual(s["ecosystem_modules"], len(MODULE_MAP))
        self.assertIn("frameforge122", MODULE_MAP)
        self.assertTrue(audit()["aligned"])
        self.assertFalse(verdict()["candidate_fix_wired"])
        self.assertFalse(verdict()["physics_changed"])
        for k in ("mint", "socket", "fetch", "model_pull",
                  "ue5_launch", "ml_kem"):
            self.assertFalse(s["flags"][k])
        self.assertEqual(inference()["close"],
                         inference()["receipt"]["close"])


if __name__ == "__main__":
    unittest.main()
