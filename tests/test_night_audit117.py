# SPDX-License-Identifier: MIT
import unittest
from goldend.ecosystem import MODULE_MAP
from goldend.night_audit117 import night_audit117_status, verdict, MEASURED
class TestNightAudit117(unittest.TestCase):
    def test_status(self):
        s = night_audit117_status()
        self.assertEqual(s["ecosystem_modules"], 96)
        self.assertGreaterEqual(len(MODULE_MAP), 93)
        self.assertEqual(s["registry"]["goldend"], 28)
        self.assertFalse(s["flags"]["ue5_launch"]); self.assertFalse(s["watts_measured"])
    def test_measured(self):
        self.assertEqual(MEASURED["listeners"], 0)
        self.assertEqual(MEASURED["wildcard"] + MEASURED["cors"] + MEASURED["cdn"], 0)
        self.assertTrue(MEASURED["sha256_match"] and MEASURED["md5_match"])
        v = verdict(); self.assertFalse(v.pop("silent_default_change")); self.assertTrue(all(v.values()))
if __name__ == "__main__": unittest.main()
