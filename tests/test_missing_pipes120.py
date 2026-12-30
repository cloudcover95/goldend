import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from goldend.missing_pipes120 import MISSING, missing_pipes120_status

class TestMissingPipes120(unittest.TestCase):
    def test_eight_gaps_two_non_gaps(self):
        s = missing_pipes120_status()
        self.assertEqual(len(s["missing"]), 0)
        self.assertEqual(len(s["closed"]), 8)
        self.assertEqual(len(s["non_gaps"]), 2)

    def test_key_gaps_present(self):
        s = missing_pipes120_status()
        keys = {k for k, _ in MISSING}
        self.assertNotIn("variant_pipes_file", keys)
        self.assertIn("variant_pipes_file", s["closed"])
        self.assertIn("mcp_declaration", s["closed"])
        self.assertIn("mcp_toggles_unslotted", s["closed"])

if __name__ == "__main__":
    unittest.main()
