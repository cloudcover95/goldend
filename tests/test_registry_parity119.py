# SPDX-License-Identifier: MIT
import unittest
from goldend.registry_parity119 import (MEASURED, inference,
                                       registry_parity119_status, verdict)
from goldend.ecosystem import MODULE_MAP, audit


class TestRegistryParity119(unittest.TestCase):
    def test_measured(self):
        self.assertTrue(MEASURED["registry_core_parity"])
        self.assertTrue(MEASURED["registry_blobs_unchanged_since_stage116"])
        self.assertTrue(MEASURED["lean6_set_identical"])
        self.assertEqual((MEASURED["catalog_local"],
                          MEASURED["catalog_live"]), (28, 25))
        self.assertEqual(MEASURED["vm_drift_before_rebuild"], 15)
        self.assertTrue(MEASURED["vm_converged"])
        self.assertEqual(MEASURED["vm_drifted"], 0)
        self.assertEqual(MEASURED["close"], "104c52e1ff1bdaaf")
        self.assertTrue(MEASURED["close_256"].startswith(MEASURED["close"]))
        self.assertTrue(verdict()["divergence_reported_not_flipped"])
        self.assertFalse(verdict()["silent_default_change"])

    def test_status_invariants(self):
        s = registry_parity119_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertEqual(s["registry"], {"slots": 28, "pin_live": 22,
                                         "land": 26, "sea": 27,
                                         "goldend": 28})
        self.assertFalse(s["watts_measured"])
        self.assertIn("registry_parity119", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 123)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 123)
        self.assertEqual(len(inference()["close"]), 16)


if __name__ == "__main__":
    unittest.main()
