#!/usr/bin/env python3
"""Trit pack scoring/filtering optimization, Goldend protocol.

Exact, multiplier-free. Three pieces:
1. dot_ham_fast: bitplane dot/hamming via single big-int bit_count
   ops instead of per-byte loop. Bit-identical to bench scorer.
2. key_upper_bound + filter_route: energy-bound pruning of the
   integer route key key=11*dot-9*ham. With a=agree, d=disagree
   nonzero positions: key=29a-11d-9(ea+eb), a<=min(ea,eb), d>=0,
   so key<=29*min(ea,eb)-9(ea+eb). Prune only when bound cannot
   beat incumbent (strict > routing) or current domain peak:
   exact, zero false prunes, verified vs brute force in tests.
3. layout_stream: aggregate trit stream zero-fraction -> BITCOS
   (2-z bpw) vs base-243 (1.6 bpw) via jepa.choose_format
   hysteresis band 0.375-0.40, crossover z=0.40 exact. Packed
   bytes vs I2_S 2bpw baseline, roundtrip bit-exact.
No SVD, no network, model_pull=false. JuniorOS/os plane.
"""
from __future__ import annotations
from .jepa import choose_format, pack_weights, unpack_weights

PROTOCOL = "goldend-osai-omega/1"; RATE = 0.05
FLAGS = {"mint": False, "socket": False, "fetch": False,
         "model_pull": False, "ue5_launch": False, "ml_kem": False}

def planes_to_ints(pos: bytes, neg: bytes):
    return int.from_bytes(pos, "big"), int.from_bytes(neg, "big")

def dot_ham_fast(ap: int, an: int, bp: int, bn: int):
    dot = ((ap & bp).bit_count() + (an & bn).bit_count()
           - (ap & bn).bit_count() - (an & bp).bit_count())
    ham = (ap ^ bp).bit_count() + (an ^ bn).bit_count()
    return dot, ham

def route_key(dot: int, ham: int) -> int:
    return 11 * dot - 9 * ham  # 11=8+2+1, 9=8+1 shift-add

def key_upper_bound(ea: int, eb: int) -> int:
    return 29 * min(ea, eb) - 9 * (ea + eb)

def filter_route(file_planes, centroids, peak_keys, dim=64):
    """file_planes: (pos,neg,energy); centroids: {dom:(pos,neg,energy)};
    peak_keys: caller dict dom->best key so far (mutated, exact).
    Returns (best_dom, best_key, stats). Prune iff bound can neither
    beat route incumbent (strict >) nor raise domain peak."""
    fp, fn = planes_to_ints(file_planes[0], file_planes[1]); fe = file_planes[2]
    best_dom, best_key = "general", None
    evaluated = pruned = 0
    for dom, (cp, cn, ce) in centroids.items():
        bound = key_upper_bound(fe, ce)
        peak = peak_keys.get(dom)
        if (best_key is not None and bound <= best_key
                and peak is not None and bound <= peak):
            pruned += 1; continue
        evaluated += 1
        cip, cin = planes_to_ints(cp, cn)
        key = route_key(*dot_ham_fast(fp, fn, cip, cin))
        if peak is None or key > peak: peak_keys[dom] = key
        if key > -29 * dim and (best_key is None or key > best_key):
            best_key, best_dom = key, dom
    return best_dom, best_key, {"evaluated": evaluated, "pruned": pruned}

def trits_from_planes(pos: bytes, neg: bytes, dim=64):
    out = []
    for i in range(dim):
        bit = 1 << (7 - (i & 7)); byte = i >> 3
        out.append(1 if pos[byte] & bit else -1 if neg[byte] & bit else 0)
    return out

def layout_stream(trits, prev=None):
    """Choose BITCOS/base243 for an aggregate trit stream; exact
    roundtrip; bytes vs I2_S 2bpw and hex-text baselines."""
    n = len(trits)
    z = sum(1 for t in trits if t == 0) / max(1, n)
    packed = pack_weights(trits, prev)
    assert unpack_weights(packed) == list(trits), "layout roundtrip"
    i2s_bytes = (n + 3) // 4
    return {"protocol": PROTOCOL, "rate": RATE, "flags": dict(FLAGS),
            "n_trits": n, "zero_fraction": round(z, 4),
            "format": packed["format"], "bpw": packed["bpw"],
            "actual_bpw": packed["actual_bpw"],
            "packed_bytes": packed["bytes"], "i2s_bytes": i2s_bytes,
            "i2s_hex_bytes": i2s_bytes * 2,
            "saved_vs_i2s": i2s_bytes - packed["bytes"],
            "crossover_z_exact": 0.40, "hysteresis_band": [0.375, 0.40],
            "roundtrip_exact": True}

def seal_layout(per_file_planes, dim=64, prev=None):
    """Aggregate layout over pack seal file embeddings."""
    trits = []
    for pos, neg, _e in per_file_planes:
        trits.extend(trits_from_planes(pos, neg, dim))
    return layout_stream(trits, prev)

def inference():
    """Deterministic self-demo for desktop manifest: bound prune +
    layout on a sparse (BITCOS) and dense (base243) stream."""
    import hashlib, json
    sparse = [0]*70 + [1, -1]*15          # z=0.70 -> bitcos
    dense = [1, -1, 0, 1]*25              # z=0.25 -> base243
    out = {"sparse": layout_stream(sparse), "dense": layout_stream(dense),
           "bound_example": key_upper_bound(20, 30)}
    note = f"trit_filter sparse={out['sparse']['format']} dense={out['dense']['format']}"
    out["close"] = hashlib.sha256(note.encode()).hexdigest()[:16]
    out["note"] = note
    return out

# --- skewed-domain index: energy buckets, precomputed centroid ints ---
def build_centroid_index(centroids, dim=64):
    """Precompute centroid bitplane ints once + per-file-energy bucket
    order. Bound(fe,ce) peaks at ce=fe (20ce-9fe below, 20fe-9ce
    above), so buckets nearest fe first evaluate likely incumbents
    early and maximize exact pruning. Sorting <=dim+1 energies once
    per fe replaces per-file centroid sort / dict rebuild."""
    buckets = {}
    for dom, (cp, cn, ce) in centroids.items():
        cip, cin = planes_to_ints(cp, cn)
        buckets.setdefault(ce, []).append((dom, cip, cin, ce))
    order = {}
    for fe in range(dim + 1):
        entries = []
        for ce in sorted(buckets, key=lambda e: -key_upper_bound(fe, e)):
            entries.extend(buckets[ce])
        order[fe] = entries
    return {"dim": dim, "n_domains": len(centroids),
            "energies": sorted(buckets), "order_by_fe": order}

def filter_route_indexed(file_planes, index, peak_keys):
    """filter_route over a build_centroid_index index. Exact same
    prune rule; best_key/peaks identical to brute force (tie domain
    may differ from insertion order). No per-call int conversion."""
    dim = index["dim"]
    fp, fn = planes_to_ints(file_planes[0], file_planes[1]); fe = file_planes[2]
    best_dom, best_key = "general", None
    evaluated = pruned = 0
    for dom, cip, cin, ce in index["order_by_fe"][min(fe, dim)]:
        bound = key_upper_bound(fe, ce)
        peak = peak_keys.get(dom)
        if (best_key is not None and bound <= best_key
                and peak is not None and bound <= peak):
            pruned += 1; continue
        evaluated += 1
        key = route_key(*dot_ham_fast(fp, fn, cip, cin))
        if peak is None or key > peak: peak_keys[dom] = key
        if key > -29 * dim and (best_key is None or key > best_key):
            best_key, best_dom = key, dom
    return best_dom, best_key, {"evaluated": evaluated, "pruned": pruned}

def _hash_planes(seed, density, dim=64):
    """Deterministic planes: sha256 stream bits, density via byte<256*d."""
    import hashlib
    pos = bytearray(dim // 8); neg = bytearray(dim // 8); e = 0; ctr = 0
    raw = b""
    while len(raw) < dim * 2:
        raw += hashlib.sha256(f"skew:{seed}:{ctr}".encode()).digest(); ctr += 1
    for i in range(dim):
        if raw[2*i] < density * 256:
            e += 1; bit = 1 << (7 - (i & 7))
            (pos if raw[2*i+1] & 1 else neg)[i >> 3] |= bit
    return bytes(pos), bytes(neg), e

def skew_bench(n_files=400, dim=64):
    """Domain-count x energy-skew sweep, plain vs indexed. Skew s:
    fraction s of domains sparse (density .08), rest dense (.75);
    files dense .75. Exactness: indexed best_key + peaks vs brute
    on the 64-domain skew.9 cell. Timings single-run, labelled."""
    import time
    cells = []
    exact = None
    for nd in (6, 24, 64, 192):
        for skew in (0.0, 0.5, 0.9):
            n_dense = max(1, round(nd * (1 - skew))) if skew else nd
            cents = {f"d{i}": _hash_planes(f"c{nd}-{skew}-{i}",
                     0.75 if i < n_dense else 0.08, dim) for i in range(nd)}
            files = [_hash_planes(f"f{nd}-{skew}-{i}", 0.75, dim)
                     for i in range(n_files)]
            row = {"n_domains": nd, "skew": skew, "n_dense": n_dense}
            for mode in ("plain", "indexed"):
                peaks = {}; ev = pr = 0; keys = []
                index = build_centroid_index(cents, dim) if mode == "indexed" else None
                t = time.perf_counter()
                for f in files:
                    if mode == "plain":
                        _d, k, st = filter_route(f, cents, peaks, dim)
                    else:
                        _d, k, st = filter_route_indexed(f, index, peaks)
                    keys.append(k); ev += st["evaluated"]; pr += st["pruned"]
                row[mode] = {"prune_rate": round(pr / max(1, ev + pr), 4),
                             "evaluated": ev, "pruned": pr,
                             "ms": round((time.perf_counter() - t) * 1000, 1)}
                if nd == 64 and skew == 0.9:
                    if mode == "plain": plain_keys, plain_peaks = keys, dict(peaks)
                    else: exact = (keys == plain_keys and peaks == plain_peaks)
            cells.append(row)
    return {"protocol": PROTOCOL, "rate": RATE, "flags": dict(FLAGS),
            "n_files": n_files, "dim": dim, "cells": cells,
            "exact_key_peaks_64_skew09": exact,
            "timing": "single-run wall, labelled not benchmark-grade"}
