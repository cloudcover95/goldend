import hashlib, random, sys, unittest
sys.path.insert(0, "goldend/..")
from goldend.trit_filter import (dot_ham_fast, planes_to_ints, route_key,
    route_key_planes,
    key_upper_bound, filter_route, layout_stream, inference,
    build_centroid_index, filter_route_indexed, skew_bench,
    pure_distance, matrix_distance_scan, DIST_C)

def brute_dot_ham(ap, an, bp, bn):
    dot = ham = 0
    for xp, xn, yp, yn in zip(ap, an, bp, bn):
        dot += ((xp & yp).bit_count() + (xn & yn).bit_count()) - \
               ((xp & yn).bit_count() + (xn & yp).bit_count())
        ham += (xp ^ yp).bit_count() + (xn ^ yn).bit_count()
    return dot, ham

def rand_planes(rng, dim=64, density=0.5):
    pos = bytearray(dim // 8); neg = bytearray(dim // 8); e = 0
    for i in range(dim):
        if rng.random() < density:
            e += 1; bit = 1 << (7 - (i & 7))
            (pos if rng.random() < 0.5 else neg)[i >> 3] |= bit
    return bytes(pos), bytes(neg), e

class TestTritFilter(unittest.TestCase):
    def test_fast_parity_and_bound(self):
        rng = random.Random(7)
        for _ in range(500):
            a = rand_planes(rng, density=rng.random())
            b = rand_planes(rng, density=rng.random())
            fast = dot_ham_fast(*planes_to_ints(a[0], a[1]),
                                *planes_to_ints(b[0], b[1]))
            self.assertEqual(fast, brute_dot_ham(a[0], a[1], b[0], b[1]))
            self.assertLessEqual(route_key(*fast),
                                 key_upper_bound(a[2], b[2]))
    def test_route_key_planes_identity(self):
        # 29a-11d-9(ea+eb) == 11*dot-9*ham, incl. edge densities
        rng = random.Random(99)
        for density in (0.0, 0.05, 0.33, 0.67, 1.0):
            for _ in range(400):
                a = rand_planes(rng, density=density)
                b = rand_planes(rng, density=rng.random())
                ap, an = planes_to_ints(a[0], a[1])
                bp, bn = planes_to_ints(b[0], b[1])
                self.assertEqual(ap & an, 0); self.assertEqual(bp & bn, 0)
                self.assertEqual(
                    route_key_planes(ap, an, bp, bn, a[2], b[2]),
                    route_key(*dot_ham_fast(ap, an, bp, bn)))
        # self-key closed form: a=ea=d? d=0 -> 29e-18e=11e
        a = rand_planes(rng, density=0.6)
        ap, an = planes_to_ints(a[0], a[1])
        self.assertEqual(route_key_planes(ap, an, ap, an, a[2], a[2]),
                         11 * a[2])
    def test_filter_exact_vs_brute(self):
        rng = random.Random(11)
        cents = {f"d{i}": rand_planes(rng, density=0.2 + 0.15 * i)
                 for i in range(6)}
        peaks_f, peaks_b = {}, {}
        pruned = 0
        for _ in range(300):
            f = rand_planes(rng, density=rng.random())
            bd, bk, st = filter_route(f, cents, peaks_f)
            pruned += st["pruned"]
            bb, bkey = "general", None
            for dom, (cp, cn, ce) in cents.items():
                k = route_key(*brute_dot_ham(f[0], f[1], cp, cn))
                if dom not in peaks_b or k > peaks_b[dom]: peaks_b[dom] = k
                if k > -29 * 64 and (bkey is None or k > bkey):
                    bkey, bb = k, dom
            self.assertEqual((bd, bk), (bb, bkey))
        self.assertEqual(peaks_f, peaks_b)
        self.assertGreater(pruned, 0)
    def test_layout_crossover(self):
        sparse = layout_stream([0] * 70 + [1, -1] * 15)
        dense = layout_stream([1, -1, 0, 1] * 25)
        band = layout_stream([0] * 39 + [1] * 61, prev="bitcos")
        self.assertEqual(sparse["format"], "bitcos")
        self.assertEqual(dense["format"], "base243")
        self.assertEqual(band["format"], "bitcos")  # hysteresis keep-prev
        self.assertTrue(sparse["roundtrip_exact"])
        self.assertLess(sparse["packed_bytes"], sparse["i2s_bytes"])
    def test_indexed_exact_and_skew_prune(self):
        rng = random.Random(23)
        cents = {f"d{i}": rand_planes(rng, density=0.75 if i < 6 else 0.08)
                 for i in range(64)}
        index = build_centroid_index(cents)
        peaks_i, peaks_b, pruned = {}, {}, 0
        for _ in range(200):
            f = rand_planes(rng, density=0.75)
            _d, k, st = filter_route_indexed(f, index, peaks_i)
            pruned += st["pruned"]
            bkey = None
            for dom, (cp, cn, ce) in cents.items():
                kk = route_key(*brute_dot_ham(f[0], f[1], cp, cn))
                if dom not in peaks_b or kk > peaks_b[dom]: peaks_b[dom] = kk
                if kk > -29 * 64 and (bkey is None or kk > bkey): bkey = kk
            self.assertEqual(k, bkey)
        self.assertEqual(peaks_i, peaks_b)
        self.assertGreater(pruned, 0)
    def test_skew_bench_exact(self):
        r = skew_bench(n_files=60)
        self.assertTrue(r["exact_key_peaks_64_skew09"])
        cell = [c for c in r["cells"] if c["n_domains"] == 192
                and c["skew"] == 0.9][0]
        self.assertGreater(cell["indexed"]["prune_rate"], 0.25)
        self.assertEqual([c for c in r["cells"] if c["skew"] == 0.0][0]
                         ["indexed"]["prune_rate"], 0.0)
    def test_pure_distance_matrix_scan(self):
        rng = random.Random(77)
        for dim in (7, 64, 256):  # web3node 7-in, registry, inference row
            for _ in range(60):
                q = [rng.choice((-1, 0, 1)) for _ in range(dim)]
                rows = [(str(i), [rng.choice((-1, 0, 1))
                        for _ in range(dim)]) for i in range(40)]
                brute_key = max(pure_distance(q, r)["key"] for _, r in rows)
                for order in ("ltr", "rtl", "query_first"):
                    _n, key, st = matrix_distance_scan(q, rows, order)
                    self.assertEqual(key, brute_key)
                    self.assertLessEqual(st["coords_visited"],
                                         st["coords_total"])
                # gate prune never drops a row reaching the gate
                _n, key, _st = matrix_distance_scan(
                    q, rows, "query_first", gate_key=brute_key)
                self.assertEqual(key, brute_key)
        # contribution table spot values + non-trit rejected
        self.assertEqual(DIST_C[2][0], 69); self.assertEqual(DIST_C[1][2], 18)
        with self.assertRaises(ValueError):
            pure_distance([2], [1])
    def test_inference_close(self):
        r = inference()
        self.assertEqual(r["sparse"]["format"], "bitcos")
        self.assertEqual(len(r["close"]), 16)

if __name__ == "__main__":
    unittest.main()
