import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from goldend.purity_gate120 import corpus_purity, purity_gate120_status, schema_census

class TestPurityGate120(unittest.TestCase):
    def test_census_counts_both_schemas(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "l.jsonl")
            with open(p, "w") as f:
                f.write(json.dumps({"pack": 118}) + "\n")
                f.write(json.dumps({"pack": "119-milestone-hold.tar.xz"}) + "\n")
            c = schema_census(p)
            self.assertEqual(c["schemas"], {"numeric_pack": 1, "filename_pack": 1})

    def test_corpus_purity_requires_provenance(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "c.jsonl")
            with open(p, "w") as f:
                f.write(json.dumps({"path": "a.py", "sha256": "x"}) + "\n")
                f.write(json.dumps({"path": "b.py"}) + "\n")
            self.assertFalse(corpus_purity(p)["pure"])

    def test_status(self):
        s = purity_gate120_status()
        self.assertEqual(s["synthetic_unlabelled_found"], 0)
        self.assertEqual(s["mce_write_tools"], 0)

if __name__ == "__main__":
    unittest.main()
