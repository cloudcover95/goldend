# SPDX-License-Identifier: MIT
import unittest
from array import array
from goldend.trit_kernel119 import (gate_array, gate_receipt,
    parity_vs_list_gate, status, GATE_KEY)
from goldend.ecosystem import MODULE_MAP, audit


class TestTritKernel119(unittest.TestCase):
    def test_boundary_inside(self):
        inside, mask, n = gate_array(array("i", [-321, -320, 0, 500]))
        self.assertEqual(list(inside), [1, 2, 3])
        self.assertEqual(list(mask), [0, 1, 1, 1]); self.assertEqual(n, 3)

    def test_parity_list_gate(self):
        keys = array("i", range(-700, 700, 7))
        for g in (-320, -160, 0):
            self.assertTrue(parity_vs_list_gate(keys, g)["parity_exact"])

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            gate_array(array("i"))

    def test_receipt_and_status(self):
        r = gate_receipt([0, -999]); s = status()
        self.assertEqual(r["inside_count"], 1)
        self.assertEqual(s["gate_key"], GATE_KEY)
        self.assertFalse(s["flags"]["mint"]); self.assertFalse(s["watts_measured"])
        self.assertEqual(len(MODULE_MAP), 147)
        self.assertTrue(audit()["aligned"])


if __name__ == "__main__":
    unittest.main()
