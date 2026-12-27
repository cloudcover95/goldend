#!/usr/bin/env python3
"""Exact ham_pq index >1k: multi-index hashing over concatenated bit-planes.

Pack = (pos_mask, neg_mask), width W bits each. ham_pq(a,b) =
popcount(pos^) + popcount(neg^) = popcount over the 2W-bit key pos|neg<<W.
Split key into P substrings. Pigeonhole: ham<=r => some substring ham<=r//P,
so enumerating substring variants within r//P and verifying candidates
exactly is exact (no recall loss), unlike LSH. kNN expands radius until
>=k hits inside r, which proves exactness. Trit compute only, no SVD.
"""
from itertools import combinations


class HamIndex:
    def __init__(self, width=64, parts=8):
        assert (2 * width) % parts == 0
        self.width, self.parts = width, parts
        self.sub = (2 * width) // parts
        self.tables = [dict() for _ in range(parts)]
        self.keys = []          # concatenated int keys
        self.last_candidates = 0

    def _key(self, pack):
        pos, neg = pack
        return int(pos) | (int(neg) << self.width)

    def add(self, pack):
        idx = len(self.keys)
        k = self._key(pack)
        self.keys.append(k)
        mask = (1 << self.sub) - 1
        for p in range(self.parts):
            self.tables[p].setdefault((k >> (p * self.sub)) & mask, []).append(idx)
        return idx

    def __len__(self):
        return len(self.keys)

    def _variants(self, sub_val, q):
        yield sub_val
        for d in range(1, q + 1):
            for bits in combinations(range(self.sub), d):
                v = sub_val
                for b in bits:
                    v ^= 1 << b
                yield v

    def radius(self, pack, r):
        """Exact [(idx, ham)] with ham<=r, sorted by (ham, idx)."""
        k = self._key(pack)
        q = r // self.parts
        mask = (1 << self.sub) - 1
        cand = set()
        for p in range(self.parts):
            sv = (k >> (p * self.sub)) & mask
            for v in self._variants(sv, q):
                cand.update(self.tables[p].get(v, ()))
        self.last_candidates = len(cand)
        out = []
        for i in cand:
            h = (k ^ self.keys[i]).bit_count()
            if h <= r:
                out.append((i, h))
        out.sort(key=lambda t: (t[1], t[0]))
        return out

    def knn(self, pack, k=5, r0=8):
        """Exact kNN by radius expansion; returns [(idx, ham)]."""
        if not self.keys:
            return []
        r = r0
        while True:
            hits = self.radius(pack, r)
            if len(hits) >= k or r >= 2 * self.width:
                return hits[:k]
            r = min(2 * self.width, r * 2)


def brute_radius(packs, pack, r):
    pos, neg = pack
    out = [(i, (pos ^ a).bit_count() + (neg ^ b).bit_count())
           for i, (a, b) in enumerate(packs)]
    return sorted([t for t in out if t[1] <= r], key=lambda t: (t[1], t[0]))


def bench(n=10000, queries=200, seed=42):
    """Clustered near-dupe corpus (realistic: bulk dup mass) + timing."""
    import random, time
    rng = random.Random(seed)
    centers = [(rng.getrandbits(64), rng.getrandbits(64)) for _ in range(200)]
    packs = []
    for _ in range(n):
        pos, neg = centers[rng.randrange(len(centers))]
        for _ in range(rng.randrange(0, 12)):  # flip <=11 plane bits
            if rng.random() < 0.5:
                pos ^= 1 << rng.randrange(64)
            else:
                neg ^= 1 << rng.randrange(64)
        packs.append((pos, neg))
    qs = [packs[rng.randrange(n)] for _ in range(queries)]
    idx = HamIndex()
    for p in packs:
        idx.add(p)
    exact = all(idx.radius(q, 20) == brute_radius(packs, q, 20) for q in qs[:20])
    t0 = time.perf_counter()
    cand = 0
    for q in qs:
        idx.radius(q, 20)
        cand += idx.last_candidates
    t_idx = (time.perf_counter() - t0) / queries * 1e3
    t0 = time.perf_counter()
    for q in qs:
        brute_radius(packs, q, 20)
    t_br = (time.perf_counter() - t0) / queries * 1e3
    return {"n": n, "queries": queries, "radius": 20, "exact_vs_brute_20q": exact,
            "index_ms_per_query": round(t_idx, 4), "brute_ms_per_query": round(t_br, 4),
            "speedup": round(t_br / max(t_idx, 1e-9), 2),
            "mean_candidates": round(cand / queries, 1),
            "candidate_frac": round(cand / queries / n, 4)}


if __name__ == "__main__":
    import json
    print(json.dumps(bench()))
