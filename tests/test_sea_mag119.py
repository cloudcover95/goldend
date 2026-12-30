# SPDX-License-Identifier: MIT
import unittest
from goldend.sea_mag119 import (PER_MAG, capture_fraction, inference,
                                sea_mag119_status)
from goldend.ecosystem import MODULE_MAP, audit


class TestSeaMag119(unittest.TestCase):
    def test_capture_curve(self):
        self.assertEqual(capture_fraction(6.5), 1.0)
        self.assertEqual(capture_fraction(6.75), 59 / 72)
        self.assertEqual(capture_fraction(7.5), 27 / 72)
        with self.assertRaises(ValueError):
            capture_fraction(6.6)
        counts = [PER_MAG[m]["capture"] for m in sorted(PER_MAG)]
        self.assertEqual(counts, [72, 72, 72, 59, 46, 36, 27, 16, 8])
        # window center stays at approach axis once window opens
        for m, v in PER_MAG.items():
            if v["center_deg"] is not None:
                self.assertLessEqual(abs(v["center_deg"] - 251.57), 2.5)

    def test_status_invariants(self):
        s = sea_mag119_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertTrue(s["flags"]["svd_removed"])
        self.assertTrue(s["capture_monotone_nonincreasing"])
        self.assertEqual(s["onset_between_mag"], [6.5, 6.75])
        self.assertEqual(s["kernel_parity_max_dev"], 0.0)
        self.assertFalse(s["physics_changed"])
        self.assertFalse(s["silent_default_change"])
        self.assertIn("sea_mag119", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 138)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 138)
        self.assertEqual(len(inference()["close"]), 16)


if __name__ == "__main__":
    unittest.main()
