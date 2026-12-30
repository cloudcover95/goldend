# SPDX-License-Identifier: MIT
import unittest
from goldend.ecosystem import MODULE_MAP
from goldend.gemipacker116 import gemipacker116_status, verdict, MEASURED
class TestGemipacker116(unittest.TestCase):
    def test_status(self):
        s=gemipacker116_status()
        self.assertEqual(s["ecosystem_modules"],78)
        self.assertEqual(len(MODULE_MAP), 149)
        self.assertEqual(s["registry"]["goldend"],28)
        self.assertFalse(s["flags"]["socket"]); self.assertFalse(s["watts_measured"])
    def test_measured(self):
        self.assertLess(MEASURED["mixed_vs_best_global_pct"],0)
        self.assertGreater(MEASURED["swar_speedup_x"],1)
        v=verdict(); self.assertFalse(v.pop("silent_default_change")); self.assertTrue(all(v.values()))
if __name__=="__main__": unittest.main()
