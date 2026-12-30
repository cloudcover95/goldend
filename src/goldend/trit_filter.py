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

def route_key_planes(ap: int, an: int, bp: int, bn: int,
                     ea: int, eb: int) -> int:
    """Route key direct from bitplane ints: 2 bit_counts, not 6.

    a=agree positions, d=disagree positions. Pos/neg planes are
    disjoint within each vector, so agree-pos and agree-neg masks
    are disjoint (likewise disagree): a and d are each ONE
    bit_count of an OR. dot=a-d, ham=ea+eb-2a, hence
    key=11(a-d)-9(ea+eb-2a)=29a-11d-9(ea+eb). Exact identity,
    verified vs route_key(dot_ham_fast(...)) in tests. Energies
    ea/eb are caller-known (embed/filter already carry them), so
    no extra pass. Precondition: ap&an==0 and bp&bn==0 (true by
    construction in junior_absmean embed)."""
    a = ((ap & bp) | (an & bn)).bit_count()
    d = ((ap & bn) | (an & bp)).bit_count()
    return 29 * a - 11 * d - 9 * (ea + eb)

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
        key = route_key_planes(fp, fn, cip, cin, fe, ce)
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
        key = route_key_planes(fp, fn, cip, cin, fe, ce)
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

# --- linear optimization: pure-distance matrix scan (pack77) ---
# Trit scoring as a linear objective over the coordinate matrix.
# For query q, row r (trits): ham = L1(q,r) exactly (disagree=2,
# zero-vs-nonzero=1), L2sq = eq+er-2dot. Hence
#   key = 11dot-9ham,  2*key = 11*eq - D,
#   D = 11*L2sq + 18*L1 - 11*er = sum_i C[q_i][r_i]
# with per-coordinate contribution table (pure distance, no dot):
#        r=-1  r=0  r=+1
#  q=-1   -11   29    69
#  q= 0    18    0    18
#  q=+1    69   29   -11
# Maximizing key over matrix rows == minimizing D (eq fixed).
# Scanning a row one side to the other, partial sum S is a linear
# program bound: unscanned coords contribute >= -11 each where
# q!=0 (agree) and >= 0 where q==0, so D >= S - 11*rem_qnz.
# Prune (exact early abandon) when that lower bound cannot beat
# the incumbent D, or cannot reach a key gate. This is the same
# objective web3node polarity/horizon and JuniorHome routing use
# (11dot-9ham), restated as distance so partial sums prune.
# No SVD, integer only, flags false.
DIST_C = ((-11, 29, 69), (18, 0, 18), (69, 29, -11))  # [q+1][r+1]

def pure_distance(q, r):
    """Exact D, L1, L2sq, dot, ham, key for trit vectors q, r."""
    if len(q) != len(r): raise ValueError("dim mismatch")
    l1 = l2 = dot = eq = er = 0
    for a, b in zip(q, r):
        if a not in (-1, 0, 1) or b not in (-1, 0, 1):
            raise ValueError("non-trit input rejected, not repaired")
        l1 += abs(a - b); l2 += (a - b) * (a - b); dot += a * b
        eq += a != 0; er += b != 0
    D = 11 * l2 + 18 * l1 - 11 * er
    key = route_key(dot, l1)  # ham == L1 for trits
    assert 2 * key == 11 * eq - D
    assert D == sum(DIST_C[a + 1][b + 1] for a, b in zip(q, r))
    return {"D": D, "l1": l1, "l2sq": l2, "dot": dot, "ham": l1,
            "eq": eq, "er": er, "key": key}

def _scan_order(q, order):
    n = len(q)
    if order == "ltr": return list(range(n))
    if order == "rtl": return list(range(n - 1, -1, -1))
    if order == "query_first":  # nonzero-q coords first: penalties early
        return sorted(range(n), key=lambda i: (q[i] == 0, i))
    raise ValueError(f"unknown order {order!r}")

def matrix_distance_scan(q, rows, order="ltr", gate_key=None):
    """Argmin D (== argmax key) over rows [(name, trits)] or [trits],
    exact early abandon one side of the matrix to the other.
    Ties keep first row. gate_key: also prune rows that cannot
    reach key>=gate_key (D <= 11eq-2*gate). Returns
    (best_name, best_key, stats) with coords_visited/pruned_rows."""
    idx = _scan_order(q, order)
    eq = sum(1 for a in q if a != 0)
    # suffix count of unscanned nonzero-q coords per scan position
    rem_qnz = [0] * (len(idx) + 1)
    for p in range(len(idx) - 1, -1, -1):
        rem_qnz[p] = rem_qnz[p + 1] + (q[idx[p]] != 0)
    gate_D = None if gate_key is None else 11 * eq - 2 * gate_key
    best_name, best_D = None, None
    visited = pruned = full = 0
    for row in rows:
        name, r = row if isinstance(row, tuple) else (None, row)
        if len(r) != len(q): raise ValueError("dim mismatch")
        S = 0; cut = False
        for p, i in enumerate(idx):
            a, b = q[i], r[i]
            if a not in (-1, 0, 1) or b not in (-1, 0, 1):
                raise ValueError("non-trit input rejected, not repaired")
            S += DIST_C[a + 1][b + 1]; visited += 1
            lb = S - 11 * rem_qnz[p + 1]
            if (best_D is not None and lb >= best_D) or \
               (gate_D is not None and lb > gate_D):
                pruned += 1; cut = True; break
        if cut: continue
        full += 1
        if best_D is None or S < best_D:
            best_D, best_name = S, name
    best_key = None if best_D is None else (11 * eq - best_D) // 2
    return best_name, best_key, {
        "coords_visited": visited, "coords_total": len(rows) * len(q),
        "visited_frac": round(visited / max(1, len(rows) * len(q)), 4),
        "pruned_rows": pruned, "full_rows": full, "order": order,
        "best_D": best_D}
