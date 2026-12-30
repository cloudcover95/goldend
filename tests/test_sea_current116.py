import unittest
from goldend.sea_current116 import (CELLS, FAILURE_MIN_RANGE, TERMINAL_SPEED,
                                    ZERO_CELL, inference,
                                    sea_current116_status, verdict)
from goldend.ecosystem import MODULE_MAP

class TestSeaCurrent116(unittest.TestCase):
    def test_baselines_exact(self):
        self.assertEqual(CELLS[0.3]["E"][:2], (561, 427.9377))
        self.assertEqual(ZERO_CELL[:2], (554, 442.4426))
    def test_trit_counts(self):
        self.assertEqual(verdict()["trit_counts"],
                         {"+1": 19, "0": 28, "-1": 10})
    def test_failures(self):
        v = verdict()
        self.assertEqual(len(v["failures"]), 10)
        self.assertIn("mag7.0_S", FAILURE_MIN_RANGE)
        self.assertNotIn("mag8.0_N", FAILURE_MIN_RANGE)
        self.assertEqual(CELLS[8.0]["N"][0], 309)
        self.assertIsNone(CELLS[7.0]["S"][0])
    def test_magnitude_falsified(self):
        v = verdict()
        self.assertFalse(v["magnitude_predicts_failure"])
        self.assertFalse(v["physics_changed"])
        self.assertTrue(v["favorable_current_excursions"])
        self.assertEqual(TERMINAL_SPEED, 7.880168)
    def test_status_invariants(self):
        s = sea_current116_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertEqual(s["ecosystem_modules"], 75)
        self.assertFalse(s["watts_measured"])
        self.assertTrue(s["flags"]["svd_removed"])
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertIn("sea_current116", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 143)
        self.assertEqual(len(inference()["close"]), 16)
        self.assertEqual(len(s["close_256"]), 64)

if __name__ == "__main__":
    unittest.main()
