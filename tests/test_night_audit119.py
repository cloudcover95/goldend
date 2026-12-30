# SPDX-License-Identifier: MIT
import unittest
from goldend.ecosystem import MODULE_MAP
from goldend.night_audit119 import night_audit119_status, verdict, MEASURED
class TestNightAudit119(unittest.TestCase):
    def test_status(self):
        s = night_audit119_status()
        self.assertEqual(s["ecosystem_modules"], 133)
        self.assertEqual(len(MODULE_MAP), 141)
        self.assertEqual(s["registry"]["goldend"], 28)
        self.assertFalse(any(s["flags"][k] for k in
                             ("mint", "socket", "fetch", "model_pull",
                              "ue5_launch", "ml_kem")))
        self.assertFalse(s["watts_measured"])
    def test_measured(self):
        self.assertEqual(MEASURED["listeners"], 0)
        self.assertEqual(MEASURED["wildcard"] + MEASURED["cors"] +
                         MEASURED["cdn"] + MEASURED["secret_locations"] +
                         MEASURED["hardcoded_secrets"], 0)
        self.assertTrue(MEASURED["sha256_match"] and MEASURED["md5_match"])
        self.assertEqual(MEASURED["scaling"]["4B"], [1.0316, 108.33, 32.21])
        v = verdict(); self.assertFalse(v.pop("silent_default_change"))
        self.assertTrue(all(v.values()))
if __name__ == "__main__": unittest.main()
