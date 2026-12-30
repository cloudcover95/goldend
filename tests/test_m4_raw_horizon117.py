# SPDX-License-Identifier: MIT
import unittest
from goldend.m4_raw_horizon117 import MEASURED, verdict, m4_raw_horizon117_status

class TestM4RawHorizon117(unittest.TestCase):
    def test_parity_and_gate(self):
        self.assertTrue(all(MEASURED["parity"].values()))
        self.assertEqual(MEASURED["gate_adopted"], -320)
        self.assertEqual(MEASURED["rows"], 5445)
    def test_verdict_honest_labels(self):
        v = verdict()
        self.assertTrue(v["python_floor_not_kernel"])
        self.assertTrue(v["m4_rerun_pending_cloud"])
        self.assertFalse(v["silent_default_change"])
    def test_status_receipt_flags(self):
        s = m4_raw_horizon117_status()
        self.assertEqual(s["protocol"], "goldend-osai-omega/1")
        self.assertEqual(s["rate"], 0.05)
        for f in ("mint", "socket", "fetch", "model_pull",
                  "ue5_launch", "ml_kem"):
            self.assertFalse(s["flags"][f], f)
        self.assertTrue(s["flags"]["svd_removed"])
        self.assertFalse(s["watts_measured"])
        self.assertIn("receipt", s)
    def test_close_alias(self):
        self.assertTrue(MEASURED["close_256"].startswith(MEASURED["close"]))
        self.assertEqual(len(MEASURED["close_256"]), 64)

if __name__ == "__main__":
    unittest.main()
