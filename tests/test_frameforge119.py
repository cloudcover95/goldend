# SPDX-License-Identifier: MIT
import itertools, unittest
from goldend import frameforge as ff
from goldend.frameforge119 import (MEASURED, fighter_pick_shares,
                                   frameforge119_status, inference,
                                   shared_floor_settle, verdict)
from goldend.ecosystem import MODULE_MAP, audit


class TestFrameForge119(unittest.TestCase):
    def test_pick_bias(self):
        c = fighter_pick_shares()
        self.assertEqual(c["forge"], 3)
        self.assertTrue(all(v == 2 for k, v in c.items() if k != "forge"))

    def test_joint_sample_legal_and_cross_product(self):
        combos = set()
        for t in itertools.product((-1, 0, 1), repeat=8):
            r = ff.generate_arena(lambda c, t=t: list(t))
            self.assertTrue(r["accepted"])
            geom = tuple((p["x"], p["y"]) for p in r["arena"]["platforms"])
            combos.add((geom, tuple(r["fighters"])))
        self.assertEqual(len(combos), MEASURED["distinct_geom_pair_combos"])

    def test_stage_geometry_single(self):
        geoms = {tuple((p["x"], p["y"], p["w"], p["h"])
                       for p in ff.arena(s)["platforms"])
                 for s in ff.STAGES}
        self.assertEqual(len(geoms), 1)

    def test_shared_floor_no_combined_load(self):
        self.assertAlmostEqual(shared_floor_settle(["forge", "forge"]),
                               1.0, places=5)
        self.assertAlmostEqual(shared_floor_settle(["vesper", "vesper"]),
                               MEASURED["shared_vesper_vesper_settle"],
                               places=5)

    def test_status_verdict_ecosystem(self):
        s = frameforge119_status()
        self.assertEqual(s["ecosystem_modules"], 102)
        self.assertEqual(len(MODULE_MAP), 144)
        self.assertTrue(audit()["aligned"])
        self.assertFalse(verdict()["shared_floor_combined_load_applied"])
        for k in ("mint", "socket", "fetch", "model_pull",
                  "ue5_launch", "ml_kem"):
            self.assertFalse(s["flags"][k])
        self.assertEqual(inference()["close"],
                         inference()["receipt"]["close"])


if __name__ == "__main__":
    unittest.main()
