# SPDX-License-Identifier: MIT
import unittest
from array import array
from goldend.trit_kernel121 import (dispatch_receipt, status,
    CANONICAL_PATH, CANDIDATE_PATH)
from goldend.trit_kernel115 import horizon_batch_gate
from goldend.ecosystem import MODULE_MAP, audit


class TestTritKernel121(unittest.TestCase):
    KEYS = array("i", [-700, -321, -320, -160, 0, 42, 900])

    def test_canonical_default_unchanged(self):
        r = dispatch_receipt(self.KEYS)
        ref = horizon_batch_gate(list(self.KEYS), -320)
        self.assertEqual(r["path"], CANONICAL_PATH)
        self.assertFalse(r["candidate_requested"]); self.assertFalse(r["fallback"])
        self.assertEqual(r["inside_count"], ref["inside_count"])

    def test_candidate_parity_exact(self):
        r = dispatch_receipt(self.KEYS, candidate=True)
        ref = horizon_batch_gate(list(self.KEYS), -320)
        self.assertEqual(r["path"], CANDIDATE_PATH); self.assertTrue(r["parity_exact"])
        self.assertFalse(r["fallback"]); self.assertEqual(r["inside_count"], ref["inside_count"])
        self.assertEqual(r["inside_count"], 5)  # boundary -320 inside

    def test_candidate_other_gates(self):
        for g in (-160, 0):
            r = dispatch_receipt(self.KEYS, g, candidate=True)
            self.assertTrue(r["parity_exact"])
            self.assertEqual(r["inside_count"],
                             horizon_batch_gate(list(self.KEYS), g)["inside_count"])

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            dispatch_receipt(array("i"), candidate=True)

    def test_status_and_ecosystem(self):
        s = status()
        self.assertEqual(s["canonical_default"], CANONICAL_PATH)
        self.assertFalse(s["flags"]["mint"]); self.assertFalse(s["watts_measured"])
        self.assertEqual(len(MODULE_MAP), 146)
        self.assertTrue(audit()["aligned"])


if __name__ == "__main__":
    unittest.main()
