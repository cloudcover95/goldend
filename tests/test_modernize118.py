# SPDX-License-Identifier: MIT
import math,unittest
from goldend.ecosystem import MODULE_MAP
from goldend.modernize118 import *
class TestModernize118(unittest.TestCase):
    def test_status96(self):
        s=modernize118_status();self.assertEqual(s["ecosystem_modules"],96)
        self.assertEqual(len(MODULE_MAP), 144)
        self.assertFalse(s["registry"]["frameforge_arena_touched"])
    def test_drive_conservation(self):
        scan=[10+5*math.sin(i/3) for i in range(64)]
        out=drive_inference(scan,5.0)
        self.assertEqual(sum(out["classes"].values()),64)
        self.assertIn(out["sign_channel"],(-1,0,1))
    def test_unified(self):
        scan=[8+4*math.cos(i/4) for i in range(48)]
        out=unified_pipeline(scan,[5,5.2,4.8,5.1,4.9,5])
        self.assertTrue(out["paper"]);self.assertFalse(out["flags"]["ue5_launch"])
        self.assertEqual(out["drive"]["conservation"],48)
    def test_axis_reject(self):
        with self.assertRaises(ValueError): drive_inference([-1,2],5.0)
if __name__=="__main__":unittest.main()
