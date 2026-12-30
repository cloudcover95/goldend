#!/usr/bin/env python3
import hashlib, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from goldend.memsys_infer import (planes_from_gaia_i2s, ham_pq, bit_drift,
    topk_exact, delta_etch, etch_apply, curate_greedy,
    domain_round_robin, context_pack, inference)
from goldend.trit_filter import route_key_planes, trits_from_planes, planes_to_ints

def rand_rec(rng, dim=64, density=0.65):
    trits = [rng.choice((-1, 1)) if rng.random() < density else 0
             for _ in range(dim)]
    pos = neg = e = 0
    for i, t in enumerate(trits):
        if t == 1: pos |= 1 << (dim - 1 - i); e += 1
        elif t == -1: neg |= 1 << (dim - 1 - i); e += 1
    return (pos, neg, e), trits

def test_gaia_decode_interop():
    # vector [0,1,-1,0] gaia hex 24 (pack: 0|1<<2|2<<4|0) dim4
    pos, neg, e, trits = planes_from_gaia_i2s("24", dim=4)
    assert trits == [0, 1, -1, 0] and e == 2
    # interop: embed-style planes bytes for same vector
    pb, nb = bytes([0b01000000]), bytes([0b00100000])
    assert trits_from_planes(pb, nb, dim=8)[:4] == [0, 1, -1, 0]
    pi, ni = planes_to_ints(pb, nb)
    # dim8 convention: trit1 -> bit6, trit2 -> bit5
    assert pi == 1 << 6 and ni == 1 << 5
    try:
        planes_from_gaia_i2s("ff", dim=4); assert False
    except ValueError:
        pass

def test_topk_exact_vs_brute():
    rng = random.Random(7)
    for density in (0.1, 0.65, 1.0):
        recs = [rand_rec(rng, density=density)[0] for _ in range(300)]
        for _ in range(20):
            q, _ = rand_rec(rng, density=density)
            got, stats = topk_exact(q, recs, k=5)
            brute = sorted(
                ((route_key_planes(q[0], q[1], r[0], r[1], q[2], r[2]), i)
                 for i, r in enumerate(recs)),
                key=lambda t: (-t[0], t[1]))[:5]
            assert [(i, k) for i, k, _h in got] == [(i, k) for k, i in brute]
            assert stats["evaluated"] + stats["pruned"] == 300
    # exclude self
    recs = [rand_rec(rng)[0] for _ in range(50)]
    got, _ = topk_exact(recs[3], recs, k=5, exclude=3)
    assert all(i != 3 for i, _k, _h in got)

def test_delta_etch_exact_and_crossover():
    rng = random.Random(11)
    for _ in range(200):
        _r, base = rand_rec(rng); _r2, rec = rand_rec(rng)
        etch = delta_etch(base, rec)
        assert etch_apply(base, etch) == rec
        assert etch["n_delta"] == sum(1 for a, b in zip(base, rec) if a != b)
    # identical: 1B model vs 16B i2s; all-differ: 65B model loses
    base = [1] * 64
    assert delta_etch(base, base)["etch_bytes_model"] == 1
    assert delta_etch(base, [-1] * 64)["etch_bytes_model"] == 65
    assert delta_etch(base, base)["i2s_bytes"] == 16

def test_bit_drift():
    a = (0b1100, 0, 2); b = (0b1010, 0, 2)
    assert ham_pq(a, b) == 2 and bit_drift(a, b, dim=4) == 0.5

def test_curate_greedy_policy():
    domains = ["a", "a", "b", "b", "a", "b"]
    order = domain_round_robin(domains)
    assert [domains[i] for i in order] == ["a", "b", "a", "b", "a", "b"]
    near = {0: [1], 1: [0], 2: [], 3: [2], 4: [], 5: []}  # within r
    kept, stats = curate_greedy(order, domains, lambda i: near[i], r=20)
    # order 0,2,1,3,4,5: keep 0,2; 1 dupe of 0; 3 dupe of 2; keep 4,5
    assert kept == [0, 2, 4, 5], kept
    assert stats["skipped_dupe_ham_le_r"] == 2
    kept2, stats2 = curate_greedy(order, domains, lambda i: [],
                                  cap_per_domain=1)
    assert kept2 == [0, 2] and stats2["skipped_cap"] == 4

def test_context_pack_greedy_skip_oversize():
    ranked = [(0, 100, 5), (1, 90, 6), (2, 80, 7), (3, 70, 8)]
    tokens = [500, 900, 300, 100]
    picked, used = context_pack(ranked, tokens, budget=1000)
    assert picked == [0, 2, 3] and used == 900  # 1 skipped, tail fills

def test_inference_demo():
    out = inference()
    assert out["etch"]["n_delta"] == 2 and len(out["close"]) == 16

import unittest
class T(unittest.TestCase):
    pass
for _n, _f in list(globals().items()):
    if _n.startswith("test_"):
        setattr(T, _n, lambda self, f=_f: f())

if __name__ == "__main__":
    for name, fn in sorted(dict(globals()).items()):
        if name.startswith("test_"):
            fn(); print("ok", name)
    print("memsys_infer tests pass")
