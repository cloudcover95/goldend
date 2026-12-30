import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from goldend.missing_pipes120 import MISSING, missing_pipes120_status

class TestMissingPipes120(unittest.TestCase):
    def test_eight_gaps_two_non_gaps(self):
        s = missing_pipes120_status()
        self.assertEqual(len(s["missing"]), 8)
        self.assertEqual(len(s["non_gaps"]), 2)

    def test_key_gaps_present(self):
        keys = {k for k, _ in MISSING}
        self.assertIn("variant_pipes_file", keys)
        self.assertIn("module_status_endpoints", keys)
        self.assertIn("companion_overlay", keys)

if __name__ == "__main__":
    unittest.main()
