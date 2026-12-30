# SPDX-License-Identifier: MIT
import unittest
from goldend.sea_onset124 import (PER_MAG, capture_fraction, inference,
                                  sea_onset124_status)
from goldend.ecosystem import MODULE_MAP, audit


class TestSeaOnset124(unittest.TestCase):
    def test_onset_curve(self):
        self.assertEqual(capture_fraction(6.65), 1.0)
        self.assertEqual(capture_fraction(6.7), 64 / 72)
        self.assertEqual(capture_fraction(6.75), 59 / 72)
        with self.assertRaises(ValueError):
            capture_fraction(6.68)
        counts = [PER_MAG[m]["capture"] for m in sorted(PER_MAG)]
        self.assertEqual(counts, [72, 72, 72, 72, 64, 59])

    def test_status_invariants(self):
        s = sea_onset124_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertTrue(s["flags"]["svd_removed"])
        self.assertTrue(s["capture_monotone_nonincreasing"])
        self.assertEqual(s["onset_between_mag"], [6.65, 6.70])
        self.assertEqual(s["drag_guard_extended"]["mixed600_max_dev"], 0.0)
        self.assertFalse(s["drag_guard_extended"]["divergence_present"])
        self.assertEqual(s["kernel_parity_max_dev"], 0.0)
        self.assertFalse(s["physics_changed"])
        self.assertFalse(s["silent_default_change"])
        self.assertIn("sea_onset124", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 147)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 147)
        self.assertEqual(len(inference()["close"]), 16)


if __name__ == "__main__":
    unittest.main()
