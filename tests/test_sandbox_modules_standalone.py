# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from goldend import agi, crispy, junioragi, juniorjepa, omega, pythonsuite, web3node


class TestSandboxModulesStandalone(unittest.TestCase):
    def test_juniorjepa_cloned_and_heldout(self):
        r = juniorjepa.inference()
        self.assertEqual(r["protocol"], "goldend-osai-omega/1")
        self.assertTrue(len(r["receipt_chain"]) >= 1)
        self.assertTrue(all(c["votes_passed"] == 6 for c in r["receipt_chain"]))

    def test_junioragi_pipeline(self):
        r = junioragi.inference()
        self.assertTrue(r["accepted"])
        self.assertEqual(r["receipt"]["protocol"], "goldend-osai-omega/1")
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertTrue(r["stock"]["paper_only"])
        self.assertFalse(r["stock"]["broker"])

    def test_omega_inference(self):
        r = omega.inference()
        self.assertEqual(r["receipt"]["protocol"], "goldend-osai-omega/1")
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertTrue(all(v is False for v in r["receipt"]["flags"].values()))

    def test_web3node_msb_and_qmark(self):
        t = [1, 0, -1, -1, 1, 0, 1]
        packed = web3node.msb_pack(t)
        self.assertEqual(web3node.msb_unpack(packed, 7), t)
        r = web3node.inference()
        self.assertNotEqual(r["msb_hex"], r["gaia_hex"])
        self.assertEqual(r["receipt"]["votes_passed"], 6)

    def test_agi_pythonsuite_crispy(self):
        for mod in (agi, pythonsuite, crispy):
            r = mod.inference()
            self.assertEqual(r["receipt"]["protocol"], "goldend-osai-omega/1")
            self.assertEqual(r["receipt"]["votes_passed"], 6)
            self.assertTrue(all(v is False for v in r["receipt"]["flags"].values()))


if __name__ == "__main__":
    unittest.main()
