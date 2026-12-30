# SPDX-License-Identifier: MIT
import unittest
from goldend.land_phase119 import (CAPTURE_PHASES, MISLEADING_CELLS,
                                   capture_fraction, envelope_trit,
                                   inference, land_phase119_status)
from goldend.ecosystem import MODULE_MAP, audit


class TestLandPhase119(unittest.TestCase):
    def test_envelope_trit(self):
        self.assertEqual(envelope_trit(16), 1)
        self.assertEqual(envelope_trit(8), 0)
        self.assertEqual(envelope_trit(0), -1)
        with self.assertRaises(ValueError): envelope_trit(17)
        with self.assertRaises(ValueError): envelope_trit(-1)
        with self.assertRaises(ValueError): envelope_trit(1.5)

    def test_measured_cells(self):
        self.assertEqual(len(CAPTURE_PHASES), 24)
        self.assertEqual(capture_fraction(9.6, 10), 2 / 16)
        self.assertEqual(capture_fraction(4.8, 20), 0.5)
        self.assertEqual(capture_fraction(1.2, 40), 1.0)
        self.assertEqual(capture_fraction(0.0, 10), 1.0)
        with self.assertRaises(ValueError): capture_fraction(3.0, 40)
        env = [envelope_trit(n) for n in CAPTURE_PHASES.values()]
        self.assertEqual((env.count(1), env.count(0), env.count(-1)),
                         (14, 10, 0))
        self.assertEqual(len(MISLEADING_CELLS), 10)

    def test_status_invariants(self):
        s = land_phase119_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertTrue(s["flags"]["svd_removed"])
        self.assertEqual(s["phase0_matches_116_cells"], 24)
        self.assertEqual(s["versus_land"], [484, 513.1583])
        self.assertFalse(s["physics_changed"])
        self.assertFalse(s["silent_default_change"])
        self.assertIn("land_phase119", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 148)
        a = audit(); self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 148)
        self.assertEqual(len(inference()["close"]), 16)


if __name__ == "__main__":
    unittest.main()
