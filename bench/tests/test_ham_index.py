"""Exactness checks for bench/ham_index.py (multi-index hashing ham_pq index).

Ported from the Phoenix bench test_ham_index.py: MIH radius/kNN results must
equal brute force, including greedy dedupe semantics, on corpora > 1k packs.
Stdlib only, deterministic, no network.
"""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ham_index import HamIndex, brute_radius  # noqa: E402


def _packs(n, seed=7):
    rng = random.Random(seed)
    centers = [(rng.getrandbits(64), rng.getrandbits(64)) for _ in range(50)]
    out = []
    for _ in range(n):
        pos, neg = centers[rng.randrange(len(centers))]
        for _ in range(rng.randrange(0, 16)):
            if rng.random() < 0.5:
                pos ^= 1 << rng.randrange(64)
            else:
                neg ^= 1 << rng.randrange(64)
        out.append((pos, neg))
    return out


def _ham(a, b):
    return (a[0] ^ b[0]).bit_count() + (a[1] ^ b[1]).bit_count()


class HamIndexExactness(unittest.TestCase):
    def test_radius_exact_3000(self):
        packs = _packs(3000)
        idx = HamIndex()
        for p in packs:
            idx.add(p)
        self.assertEqual(len(idx), 3000)
        for q in packs[::300]:
            for r in (0, 8, 20, 32):
                self.assertEqual(idx.radius(q, r), brute_radius(packs, q, r))

    def test_knn_exact(self):
        packs = _packs(2000)
        idx = HamIndex()
        for p in packs:
            idx.add(p)
        for q in packs[::400]:
            brute = sorted(((i, _ham(q, p)) for i, p in enumerate(packs)),
                           key=lambda t: (t[1], t[0]))[:5]
            self.assertEqual(idx.knn(q, 5), brute)

    def test_greedy_dedupe_matches_brute(self):
        packs = _packs(2500)
        kept_brute = []
        for i, pk in enumerate(packs):
            if all(_ham(pk, packs[j]) > 20 for j in kept_brute):
                kept_brute.append(i)
        idx, kept_idx = HamIndex(), []
        for i, pk in enumerate(packs):
            if not idx.radius(pk, 20):
                idx.add(pk)
                kept_idx.append(i)
        self.assertEqual(kept_idx, kept_brute)

    def test_empty_index_and_self_hit(self):
        idx = HamIndex()
        self.assertEqual(idx.knn((1, 2), 3), [])
        i = idx.add((0xFFFF, 0x0F0F))
        self.assertEqual(idx.radius((0xFFFF, 0x0F0F), 0), [(i, 0)])

    def test_bench_reports_exact(self):
        from ham_index import bench
        res = bench(n=1500, queries=40)
        self.assertTrue(res["exact_vs_brute_20q"])
        self.assertEqual(res["radius"], 20)


if __name__ == "__main__":
    unittest.main()
