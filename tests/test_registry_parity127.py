# SPDX-License-Identifier: MIT
import unittest
from goldend.registry_parity127 import (MEASURED, inference,
                                       registry_parity127_status, verdict)
from goldend.ecosystem import MODULE_MAP, audit


class TestRegistryParity127(unittest.TestCase):
    def test_measured(self):
        self.assertTrue(MEASURED["registry_core_parity"])
        self.assertEqual(MEASURED["blobs_changed_since_stage125"], [])
        self.assertTrue(MEASURED["lean6_set_identical"])
        self.assertEqual((MEASURED["catalog_local"],
                          MEASURED["catalog_live"]), (28, 25))
        self.assertIsNone(MEASURED["live_pin_deployment_identity"])
        self.assertEqual(MEASURED["vm_drift_pre_fix"], 15)
        self.assertTrue(MEASURED["vm_converged"])
        self.assertEqual(MEASURED["vm_drifted"], 0)
        self.assertTrue(MEASURED["vm_audit_fresh_not_stored"])
        self.assertFalse(MEASURED["manifests_rewritten"])
        self.assertEqual(MEASURED["close"], "93199854a0fb59ff")
        self.assertTrue(MEASURED["close_256"].startswith(MEASURED["close"]))
        self.assertTrue(verdict()["divergence_reported_not_flipped"])
        self.assertTrue(verdict()["stale_bundle_archived_not_deleted"])
        self.assertFalse(verdict()["silent_default_change"])

    def test_status_invariants(self):
        s = registry_parity127_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertEqual(s["registry"], {"slots": 28, "pin_live": 22,
                                         "land": 26, "sea": 27,
                                         "goldend": 28})
        self.assertFalse(s["watts_measured"])
        self.assertIn("registry_parity127", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 147)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 147)
        self.assertEqual(len(inference()["close"]), 16)


if __name__ == "__main__":
    unittest.main()
