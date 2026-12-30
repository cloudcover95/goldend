# SPDX-License-Identifier: MIT
import unittest
from goldend.ecosystem import MODULE_MAP
from goldend.m4_bench_v2_116 import m4_bench_v2_116_status, verdict, MEASURED
class TestM4BenchV2(unittest.TestCase):
    def test_status(self):
        s=m4_bench_v2_116_status()
        self.assertEqual(s["ecosystem_modules"],83); self.assertEqual(len(MODULE_MAP), 123)
        self.assertEqual(s["registry"]["sea"],27); self.assertFalse(s["watts_measured"])
    def test_measured(self):
        self.assertTrue(all(x>0.9 for x in MEASURED["dict_share"]))
        self.assertEqual(MEASURED["gate_adopted"],-320)
        v=verdict(); self.assertFalse(v.pop("silent_default_change")); self.assertTrue(all(v.values()))
if __name__=="__main__": unittest.main()
