import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from goldend.fullstack_alignment120 import alignment_matrix

class TestFullstackAlignment120(unittest.TestCase):
    def test_juniorllm_absent_not_invented(self):
        m = alignment_matrix()
        cell = [c for c in m["cells"] if c["cell"] == "juniorllm.overlay"][0]
        self.assertEqual(cell["state"], "absent")

    def test_counts_sum(self):
        m = alignment_matrix()
        self.assertEqual(sum(m["counts"].values()), m["total"])
        self.assertGreater(m["counts"]["verified"], 0)

    def test_no_bare_claims(self):
        for c in alignment_matrix()["cells"]:
            self.assertTrue(c["evidence"])

if __name__ == "__main__":
    unittest.main()
