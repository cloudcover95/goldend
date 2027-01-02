# SPDX-License-Identifier: MIT
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "goldend"))
import lean_trit as lean

class Lean(unittest.TestCase):
    def test_bare_mce_refused(self):
        self.assertFalse(lean.resolve_mce("MCE")["ok"])
        self.assertFalse(lean.resolve_mce("mce")["ok"])
        self.assertTrue(lean.resolve_mce("mce.gate")["ok"])
        self.assertTrue(lean.resolve_mce("portal.core")["write"])
        self.assertFalse(lean.resolve_mce("mce.mcp")["write"])
        self.assertEqual(len(lean.STRANDS), 7)
    def test_rope_isolation(self):
        self.assertEqual(lean.classify_rope("rope")["system"],
                         "rope_harness120")
        self.assertEqual(lean.classify_rope("rope_rotary121")
                         ["system"], "rope_rotary121")
        self.assertFalse(lean.classify_rope("rotary_rope")["ok"])
        self.assertFalse(lean.classify_rope("rope2")["ok"])
    def test_table_swap(self):
        ident = [[(1000, 0)] * 32]
        vec = list(range(-32, 32))
        self.assertEqual(lean.apply_table(vec, 0, ident), vec)
        rot = [[(0, 1000)] * 32]
        out = lean.apply_table([1000, 0] + [0] * 62, 0, rot)
        self.assertEqual(out[:2], [0, 1000])
    def test_quantize_deadband_tie(self):
        q = lean.quantize_milli([1000, -1000, 10, -10])
        self.assertEqual(q["trits"], [1, -1, 0, 0])
        self.assertEqual(lean.quantize_milli([0, 0])["trits"], [0, 0])
        with self.assertRaises(ValueError):
            lean.quantize_milli([1.5, 2])
        with self.assertRaises(ValueError):
            lean.quantize_milli([True, 2])
    def test_cap_index(self):
        for n in (1, 2, 20, 21, 64, 100, 101, 1000):
            self.assertEqual(lean.cap_index(n), int((n - 1) * 0.95))
    def test_merge_never_average(self):
        self.assertEqual(lean.merge_shards([(300, 3), (100, 1)]),
                         (400, 4))
    def test_gaia_boundary(self):
        data = lean.pack_i2s([0, 1, -1, 0])
        self.assertEqual(data, bytes([0x24]))
        self.assertEqual(lean.translate_packed(data, 4),
                         bytes([0x49]))
        self.assertEqual(lean.unpack_i2s(data, 4), [0, 1, -1, 0])
        with self.assertRaises(ValueError):
            lean.unpack_i2s(bytes([0x03]), 1)
    def test_scorer_gate(self):
        a = lean.masks([1] * 64); b = lean.masks([1] * 64)
        self.assertEqual(lean.score(a, b), 11 * 64)
        self.assertEqual(lean.decide(-320, 50), "photon")
        self.assertEqual(lean.decide(-321, 50), "passed")
        self.assertEqual(lean.decide(0, 0), "photon")
        self.assertEqual(lean.decide(0, 5, present=False), "held")
    def test_dim6_exhaustive_scorer(self):
        import itertools
        for q in itertools.product((-1, 0, 1), repeat=6):
            for c in itertools.product((-1, 0, 1), repeat=6):
                dot = sum(x * y for x, y in zip(q, c))
                ham = sum(abs(x - y) for x, y in zip(q, c))
                self.assertEqual(
                    lean.score(lean.masks(list(q)),
                               lean.masks(list(c))),
                    11 * dot - 9 * ham)
    def test_stars(self):
        self.assertEqual(lean.stars_layout(375), "I2_S")
        self.assertEqual(lean.stars_layout(390), "hold")
        self.assertEqual(lean.stars_layout(400), "BITCOS")
        self.assertEqual(lean.stars_layout(851), "CSR")
    def test_cosine_exact_no_sqrt(self):
        # 10/sqrt(100*124) vs 9/sqrt(90*114): cross-check float
        import math
        a = 10 / math.sqrt(100 * 124); b = 9 / math.sqrt(90 * 114)
        expect = (a > b) - (a < b)
        self.assertEqual(lean.cosine_cmp(10, 100, 100, 9, 90, 90),
                         expect)
        self.assertEqual(lean.cosine_cmp(-5, 10, 10, 5, 10, 10), -1)
        self.assertEqual(lean.cosine_cmp(0, 10, 10, 0, 9, 9), 0)
    def test_scan_gate(self):
        bad = "import math\nx = math.sqrt(float(y))\n" \
              "z = sum(1 for a in b if a)\n"
        hits = lean.scan_source(bad, "x.py")
        self.assertGreaterEqual(len(hits), 3)
        self.assertEqual(lean.scan_source(bad, "rope_rotary121.py"),
                         [(3, "bool-dim-sum")])
        self.assertEqual(lean.scan_source(
            "import numpy\n", "x.py")[0][1], "numpy/scipy import")
        svd = "from numpy.linalg import svd\n"
        self.assertTrue(lean.scan_source(svd, "x.py"))
        ok = "import os\nif os.environ.get(\"JUNIOR_SVD\") == \"1\":\n" \
             "    from x import svd\n"
        self.assertFalse([h for h in lean.scan_source(ok, "x.py")
                          if "svd" in h[1]])
        self.assertEqual(lean.scan_source(
            Path(lean.__file__).read_text(), "lean.py"), [])
    def test_flags_renames(self):
        self.assertEqual(lean.JUNIOR_SVD, 0)
        self.assertFalse(lean.FLAGS["train"])
        self.assertEqual(lean.RENAMES["Themis"], "Chronos")
        self.assertEqual(lean.RENAMES["Chronus"], "Chronos")
    def test_bench_receipt(self):
        r = lean.bench()
        self.assertEqual(r["rows"]["denominator"], 400)
        self.assertEqual(r["close"], r["close_256"][:16])
        self.assertEqual(lean.bench()["close"], r["close"])

if __name__ == "__main__":
    unittest.main()
