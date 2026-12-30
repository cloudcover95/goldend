import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from goldend.sov_editor120 import EditorSession, seed_from_nodes

NODES = [{"id": "a", "lat": 38, "lon": -40, "trit": 1},
         {"id": "b", "lat": -30, "lon": 20, "trit": 1},
         {"id": "c", "lat": 0, "lon": 170, "trit": -1}]

class TestSovEditor120(unittest.TestCase):
    def test_seed_coverage_sparse(self):
        cells = seed_from_nodes(NODES)
        self.assertEqual(sum(1 for c in cells if c is not None), 3)

    def test_filter_receipt_chain(self):
        s = EditorSession(NODES)
        for i in range(60):
            s.set_cell(i, 1.0)
        r1 = s.apply_filter()
        self.assertTrue(r1["sandbox"]); self.assertTrue(r1["parity_exact"])
        self.assertEqual(r1["prev"], "sov-editor-sandbox")
        r2 = s.apply_filter()
        self.assertEqual(r2["prev"], r1["close"])

    def test_gate_rejects_empty(self):
        s = EditorSession([])
        r = s.apply_filter()
        self.assertFalse(r["gate_accept"]); self.assertEqual(r["active"], 0)

if __name__ == "__main__":
    unittest.main()
