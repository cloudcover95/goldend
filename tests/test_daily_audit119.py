# SPDX-License-Identifier: MIT
import unittest
from goldend.daily_audit119 import (MEASURED, daily_audit119_status,
                                    inference, verdict)
from goldend.ecosystem import MODULE_MAP, audit


class TestDailyAudit119(unittest.TestCase):
    def test_measured(self):
        self.assertEqual(MEASURED["slice_count"], 10)
        self.assertEqual(MEASURED["complete_slices"], 9)
        self.assertEqual(MEASURED["audit_only_slices"], ["drive_deploy119"])
        self.assertEqual(MEASURED["close_not_top_level"],
                         ["mathforge_multiseed119"])
        self.assertEqual(MEASURED["pack118_close"], "ea9f9de22b70a1f6")
        self.assertTrue(MEASURED["zip_magic_pk"])
        self.assertEqual(MEASURED["juniorhome_head"], "e8da99c")
        self.assertEqual(MEASURED["close"], "7a269ade7671f40c")
        self.assertTrue(MEASURED["close_256"].startswith(MEASURED["close"]))
        self.assertTrue(verdict()["pack118_landed_guard_v4"])
        self.assertFalse(verdict()["silent_default_change"])

    def test_status_invariants(self):
        s = daily_audit119_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertEqual(s["registry"], {"slots": 28, "pin_live": 22,
                                         "land": 26, "sea": 27,
                                         "goldend": 28})
        self.assertFalse(s["watts_measured"])
        self.assertIn("daily_audit119", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 146)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 146)
        self.assertEqual(len(inference()["close"]), 16)


if __name__ == "__main__":
    unittest.main()
