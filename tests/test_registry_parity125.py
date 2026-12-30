# SPDX-License-Identifier: MIT
import unittest
from goldend.registry_parity125 import (MEASURED, inference,
                                       registry_parity125_status, verdict)
from goldend.ecosystem import MODULE_MAP, audit


class TestRegistryParity125(unittest.TestCase):
    def test_measured(self):
        self.assertTrue(MEASURED["registry_core_parity"])
        self.assertEqual(MEASURED["blobs_changed_since_stage119"],
                         ["pin_registry", "lean", "full", "suite"])
        self.assertTrue(MEASURED["catalog_blob_unchanged"])
        self.assertTrue(MEASURED["lean6_set_identical"])
        self.assertEqual((MEASURED["catalog_local"],
                          MEASURED["catalog_live"]), (28, 25))
        self.assertIsNone(MEASURED["live_pin_deployment_identity"])
        self.assertTrue(MEASURED["vm_converged"])
        self.assertEqual(MEASURED["vm_drifted"], 0)
        self.assertFalse(MEASURED["manifests_rewritten"])
        self.assertEqual(MEASURED["close"], "3441b36b8ce0ecef")
        self.assertTrue(MEASURED["close_256"].startswith(MEASURED["close"]))
        self.assertTrue(verdict()["divergence_reported_not_flipped"])
        self.assertFalse(verdict()["silent_default_change"])

    def test_status_invariants(self):
        s = registry_parity125_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertEqual(s["registry"], {"slots": 28, "pin_live": 22,
                                         "land": 26, "sea": 27,
                                         "goldend": 28})
        self.assertFalse(s["watts_measured"])
        self.assertIn("registry_parity125", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 139)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 139)
        self.assertEqual(len(inference()["close"]), 16)


if __name__ == "__main__":
    unittest.main()
