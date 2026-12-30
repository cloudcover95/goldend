import unittest
from goldend.land_terrain116 import (CELLS, FAILURES, STALL_GRADE,
                                     verdict, land_terrain116_status,
                                     inference)
from goldend.ecosystem import MODULE_MAP

class TestLandTerrain116(unittest.TestCase):
    def test_baselines_exact(self):
        for wl in (10, 20, 40, 80):
            self.assertEqual(CELLS[0.0][wl], (484, 513.1583, 0, 1))
        self.assertEqual(CELLS[1.2][40], (491, 506.2482, 0, 1))
    def test_trit_counts_and_monotone(self):
        v = verdict()
        self.assertEqual(v["trit_counts"], {"+1": 10, "0": 11, "-1": 3})
        self.assertTrue(all(v["capture_monotone_in_amp"].values()))
    def test_failures_stall_and_roll_back(self):
        v = verdict()
        self.assertTrue(v["failures_exceed_stall_grade"])
        self.assertTrue(v["failures_roll_back"])
        self.assertEqual(STALL_GRADE, 0.219147)
        for f in FAILURES.values():
            self.assertGreater(f["max_grade"], STALL_GRADE)
    def test_ratio_falsified(self):
        self.assertEqual(CELLS[9.6][10][0], 629)   # ratio 0.96 captures
        self.assertIsNone(CELLS[4.8][20][0])       # ratio 0.24 stalls
        self.assertFalse(verdict()["amp_wl_ratio_predicts_failure"])
        self.assertFalse(verdict()["physics_changed"])
    def test_status_invariants(self):
        s = land_terrain116_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertEqual(s["ecosystem_modules"], 74)
        self.assertFalse(s["watts_measured"])
        self.assertTrue(s["flags"]["svd_removed"])
        self.assertFalse(any(v for k, v in s["flags"].items() if k != "svd_removed"))
        self.assertIn("land_terrain116", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 142)
        self.assertEqual(len(inference()["close"]), 16)
        self.assertEqual(len(s["close_256"]), 64)

if __name__ == "__main__":
    unittest.main()
