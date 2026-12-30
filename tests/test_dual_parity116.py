# SPDX-License-Identifier: MIT
import unittest
from goldend.ecosystem import MODULE_MAP
from goldend.dual_parity116 import dual_parity116_status, verdict, MEASURED
class TestDualParity116(unittest.TestCase):
    def test_status(self):
        s = dual_parity116_status()
        self.assertEqual(s["ecosystem_modules"], 83)
        self.assertEqual(len(MODULE_MAP), 123)
        self.assertEqual(s["registry"]["sea"], 27)
        self.assertFalse(s["watts_measured"])
        self.assertFalse(MEASURED["m4_wall_measured"])
    def test_verdict(self):
        self.assertEqual(MEASURED["gate_adopted"], -320)
        self.assertEqual(MEASURED["sparse_disjoint_key"], -270)
        v = verdict(); self.assertFalse(v.pop("silent_default_change"))
        self.assertTrue(all(v.values()))
if __name__ == "__main__": unittest.main()
