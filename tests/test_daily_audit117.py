# SPDX-License-Identifier: MIT
import unittest
from goldend.ecosystem import MODULE_MAP
from goldend.daily_audit117 import daily_audit117_status, verdict, MEASURED
class TestDailyAudit117(unittest.TestCase):
    def test_status(self):
        s = daily_audit117_status()
        self.assertEqual(s["ecosystem_modules"], 86)
        self.assertGreaterEqual(len(MODULE_MAP), 93)
        self.assertEqual(s["registry"]["sea"], 27)
        self.assertFalse(s["flags"]["fetch"]); self.assertFalse(s["watts_measured"])
    def test_measured(self):
        self.assertEqual(MEASURED["corpus_land_records"], 0)
        self.assertEqual(MEASURED["corpus_sea_records"], 0)
        self.assertTrue(all(v > 0 for v in MEASURED["local_source_files"].values()))
        v = verdict(); self.assertFalse(v.pop("silent_default_change")); self.assertTrue(all(v.values()))
if __name__ == "__main__": unittest.main()
