# SPDX-License-Identifier: MIT
import unittest
from goldend.sea_dir119 import (PER_MAG, capture_fraction, inference,
                                sea_dir119_status)
from goldend.ecosystem import MODULE_MAP, audit


class TestSeaDir119(unittest.TestCase):
    def test_capture_fractions(self):
        self.assertEqual(capture_fraction(6.0), 1.0)
        self.assertEqual(capture_fraction(7.0), 46 / 72)
        self.assertEqual(capture_fraction(8.0), 8 / 72)
        with self.assertRaises(ValueError):
            capture_fraction(5.0)
        # corridor exists at every measured mag, incl mag8
        self.assertTrue(all(v["corridor"] > 0 for v in PER_MAG.values()))
        self.assertEqual(PER_MAG[8.0]["corridor_intervals"], [[245, 260]])
        self.assertEqual(PER_MAG[7.0]["fail_intervals"], [[10, 135]])

    def test_status_invariants(self):
        s = sea_dir119_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertTrue(s["flags"]["svd_removed"])
        self.assertEqual(s["compass116_match"], "40/40")
        self.assertEqual(s["kernel_parity_max_dev"], 0.0)
        self.assertFalse(s["opp_separates_pooled"])
        self.assertFalse(s["physics_changed"])
        self.assertFalse(s["silent_default_change"])
        self.assertIn("sea_dir119", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 139)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 139)
        self.assertEqual(len(inference()["close"]), 16)


if __name__ == "__main__":
    unittest.main()
