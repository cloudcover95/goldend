# SPDX-License-Identifier: MIT
import unittest
from goldend.ecosystem import MODULE_MAP
from goldend.m4_l1_audit116 import m4_l1_audit116_status, verdict, MEASURED
class TestM4L1Audit116(unittest.TestCase):
    def test_status(self):
        s=m4_l1_audit116_status()
        self.assertEqual(s["ecosystem_modules"],79)
        self.assertEqual(len(MODULE_MAP), 123)
        self.assertEqual(s["registry"]["goldend"],28)
        self.assertFalse(s["flags"]["socket"]); self.assertFalse(s["watts_measured"])
    def test_measured(self):
        self.assertTrue(MEASURED["parity_exact"])
        self.assertEqual(MEASURED["gate_adopted"],-320)
        self.assertFalse(MEASURED["compile_and_verify_on_main"])
        v=verdict(); self.assertFalse(v.pop("silent_default_change")); self.assertTrue(all(v.values()))
if __name__=="__main__": unittest.main()
