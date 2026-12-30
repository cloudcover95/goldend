import sys, unittest
sys.path.insert(0, ".")
from goldend.pointstream121 import PointStream, query


class PointStream121(unittest.TestCase):
    def test_windows_seal_and_chain(self):
        ps = PointStream(window=4)
        last = None
        for i in range(8):
            r = ps.push("s1", i, [1.0 + i * 0.1, -0.5, 0.25])
            if r: last = r
        self.assertEqual(len(ps.sealed), 2)
        self.assertEqual(ps.sealed[1]["receipt"]["prev"],
                         ps.sealed[0]["receipt"]["close"])
        self.assertIsNotNone(last)

    def test_partial_flush_labelled(self):
        ps = PointStream(window=8)
        ps.push("s2", 0, [0.5, 0.5])
        rec = ps.flush("s2")
        self.assertTrue(rec["partial"])
        self.assertEqual(rec["n"], 1)

    def test_query_gate(self):
        ps = PointStream(window=2)
        for i in range(2):
            ps.push("alpha", i, [2.0, 2.0, 2.0, 2.0])
            ps.push("beta", i, [-2.0, -2.0, -2.0, -2.0])
        hits = query(ps.sealed, [2.0, 2.0, 2.0, 2.0])
        self.assertTrue(hits)
        self.assertEqual(hits[0][0], "alpha")


if __name__ == "__main__":
    unittest.main()
