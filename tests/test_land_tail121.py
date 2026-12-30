# SPDX-License-Identifier: MIT
import unittest
from goldend.land_tail121 import (TAIL, cell_tail, tail_trit,
                                  land_tail121_status)
from goldend.ecosystem import MODULE_MAP, audit


class LandTail121(unittest.TestCase):
    def test_tail_trit_matches_fraction_trit_all_cells(self):
        for n, med, worst in TAIL.values():
            frac_trit = 1 if n == 16 else (0 if n else -1)
            self.assertEqual(tail_trit(n, worst), frac_trit)
        s = land_tail121_status()
        self.assertEqual(s["tail_fraction_agree_cells"], 24)
        self.assertEqual(s["disagreements_by_bound"]["1.25"], 0)
        self.assertEqual(s["disagreements_by_bound"]["1.1"], 4)

    def test_tail_values(self):
        c = cell_tail(9.6, 20)
        self.assertEqual(c["capture_phases"], 1)
        self.assertEqual(c["worst_capture"], 1048)
        self.assertEqual(c["worst_over_flat"], 2.1653)
        self.assertEqual(c["tail_trit"], 0)
        c = cell_tail(4.8, 80)
        self.assertEqual(c["worst_over_flat"], 1.157)
        self.assertEqual(c["tail_trit"], 1)
        with self.assertRaises(ValueError):
            cell_tail(3.0, 40)
        with self.assertRaises(ValueError):
            tail_trit(17, 100)

    def test_status_guards(self):
        s = land_tail121_status()
        self.assertFalse(s["tail_trit_adopted"])
        self.assertFalse(s["physics_changed"])
        self.assertFalse(s["silent_default_change"])
        self.assertFalse(s["svd"])
        self.assertFalse(s["watts_measured"])
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertEqual(s["versus_land"], [484, 513.1583])
        self.assertEqual(s["ecosystem_modules"], 136)

    def test_ecosystem_aligned(self):
        self.assertEqual(len(MODULE_MAP), 141)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 141)


if __name__ == "__main__":
    unittest.main()
