# SPDX-License-Identifier: MIT
"""Standing tests for trit256, the trit-native tag candidate behind
sha_tag126. Covers: avalanche at the trit ideal 2/3, output bias
chi-square vs uniform, determinism, chain verify + tamper,
interface parity with sha_tag126 (alias16 rejected as prev,
wall-clock body rejected), no-float-in-digest-path source check.
Full measurements: bench/results/trit256.json (avalanche 0.6677,
worst position 0.55, chi-square 9.215, 1000-link chain, 0
collisions corpus5445). Bench-side twin: bench/test_trit256.py.
Stdlib only.
"""
import hashlib
import os
import unittest

from goldend import trit256 as t
from goldend.core import unpack_trits


class TestTrit256(unittest.TestCase):
    def test_avalanche_at_trit_ideal(self):
        base = bytes(range(200))
        d0 = t.trit256_digest(base)
        fracs = []
        for bit in range(0, 1600, 80):
            b = bytearray(base)
            b[bit // 8] ^= 1 << (bit % 8)
            d = t.trit256_digest(bytes(b))
            fracs.append(sum(a != c for a, c in zip(d0, d)) / t.WIDTH)
        mean = sum(fracs) / len(fracs)
        # trit-change ideal for uniform output is 2/3, not 0.5
        self.assertGreater(mean, 0.55)
        self.assertLess(mean, 0.78)
        self.assertGreater(min(fracs), 0.35)

    def test_bias_chi_square_vs_uniform(self):
        counts = {-1: 0, 0: 0, 1: 0}
        for i in range(256):
            material = hashlib.sha256(
                b"trit256 bias probe %d" % i).digest() * 4
            for trit in t.trit256_digest(material):
                counts[trit] += 1
        total = sum(counts.values())
        expected = total / 3.0
        chi2 = sum((counts[k] - expected) ** 2 / expected
                   for k in counts)
        # df=2, p=0.001 critical value; bench corpus5445 measured 9.215
        self.assertLess(chi2, 13.816)

    def test_determinism_and_packing_roundtrip(self):
        d = t.trit256_digest(b"probe")
        self.assertEqual(len(d), t.WIDTH)
        self.assertTrue(all(x in (-1, 0, 1) for x in d))
        hexd = t.trit256_hex(b"probe")
        self.assertEqual(len(hexd), 82)
        self.assertEqual(unpack_trits(bytes.fromhex(hexd), t.WIDTH), d)
        self.assertEqual(t.trit256_hex(b"same input"),
                         t.trit256_hex(b"same input"))
        self.assertNotEqual(t.trit256_hex(b"same input"),
                            t.trit256_hex(b"same inpuu"))

    def test_chain_verify_and_tamper(self):
        rows, prev = [], t.GENESIS
        for i in range(50):
            body = {"seq": i, "kind": "test"}
            c = t.close(prev, body)
            rows.append((prev, body, c["digest"]))
            prev = c["digest"]
        ok, bad = t.verify_chain(rows)
        self.assertTrue(ok)
        self.assertIsNone(bad)
        tampered = list(rows)
        p, _, dg = tampered[25]
        tampered[25] = (p, {"seq": 25, "kind": "tampered"}, dg)
        ok, bad = t.verify_chain(tampered)
        self.assertFalse(ok)
        self.assertEqual(bad, 25)

    def test_close_interface_parity(self):
        c = t.close(t.GENESIS, {"seq": 1, "kind": "probe"})
        self.assertEqual(len(c["digest"]), 82)
        self.assertEqual(c["alias16"], c["digest"][:16])
        self.assertEqual(c["form"], "trit256/162trit gaia-i2s")
        # alias16 is not chain identity
        with self.assertRaises(ValueError):
            t.close(c["alias16"], {"seq": 2})
        # legacy 64-hex prev accepted (migration)
        legacy = t.close("a" * 64, {"seq": 2})
        self.assertEqual(len(legacy["digest"]), 82)
        # wall-clock body rejected fail-closed, at any depth
        with self.assertRaises(ValueError):
            t.close(t.GENESIS, {"seq": 1, "wall_s": 1.5})
        with self.assertRaises(ValueError):
            t.close(t.GENESIS, {"seq": 1, "meta": {"created_at": "x"}})

    def test_no_float_in_digest_path(self):
        with open(os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "..", "goldend", "trit256.py")) as f:
            src = f.read()
        # docstring states the rule in prose; check code tokens only
        code = src.split('"""', 2)[2]
        for token in ("import math", "math.", "float("):
            self.assertNotIn(token, code)


if __name__ == "__main__":
    unittest.main()
