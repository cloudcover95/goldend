# SPDX-License-Identifier: MIT
import unittest
from goldend.ecosystem import MODULE_MAP
from goldend.registry_parity116 import registry_parity116_status, verdict, MEASURED
class TestRegistryParity116(unittest.TestCase):
    def test_status(self):
        s=registry_parity116_status()
        self.assertEqual(s["ecosystem_modules"],80)
        self.assertEqual(len(MODULE_MAP), 148)
        self.assertEqual(s["registry"]["sea"],27)
        self.assertFalse(s["flags"]["fetch"]); self.assertFalse(s["watts_measured"])
    def test_measured(self):
        self.assertTrue(MEASURED["registry_core_parity"])
        self.assertTrue(MEASURED["vm_converged"])
        self.assertEqual(MEASURED["vm_drifted"],0)
        v=verdict(); self.assertFalse(v.pop("silent_default_change")); self.assertTrue(all(v.values()))
if __name__=="__main__": unittest.main()
