#!/usr/bin/env python3
"""JuniorMemSys-style optimizations for JuniorHome inference math +
training-data curation, codified in goldend (notes plane).

Provenance / gate: concepts only -- ham_pq, bit-drift, delta-etch,
palace-style retrieval -- as already internalized locally
(bench/ham_index.py, goldend/deferred.py memsys_palace parity,
JuniorMemSys rename digest head 59690dd read via connector).
The local JuniorMemSys clone is Cloud-gated and was NOT read,
processed, or edited for this module. No new math: objective is
the JuniorHome integer key 11*dot-9*ham (== argmin pure distance
D, pack77), energies/planes from junior_absmean embed.

Pieces:
1. planes_from_gaia_i2s: decode gaia I2_S hex (0->0,+1->1,-1->2,
   LSB-first) to bitplane ints + energy. Code 3 rejected, not
   repaired.
2. topk_exact: inference context retrieval. Energy-bound prune
   (key_upper_bound) + route_key_planes (2 bit_counts). Prune iff
   bound < current k-th key, so ties resolve exactly by index;
   result identical to brute-force sort, asserted in tests/bench.
3. delta_etch / etch_apply: store a record as sparse delta vs a
   base (centroid/predecessor): positions where trit differs +
   new values. Reconstruction exact. Byte model labelled:
   1B count + 1B/entry (dim<=64: 6b pos + 2b value); pays only
   when ham_pq(base,rec) small -- bench reports honest crossover
   vs I2_S 16B/record at dim64.
4. bit_drift: ham/dim between successive/query vectors; drift
   gate for re-etch vs delta chain (chain length capped, base
   refreshed when drift exceeds threshold -- exactness unaffected,
   storage only).
5. curate_greedy: training-data selection. Order by domain
   round-robin (balance), keep record iff min ham to kept > r
   (near-dupe suppression, strat ham<=20 doctrine) and per-domain
   cap not hit. Candidate generation is caller-supplied exact
   radius lookup (bench uses HamIndex multi-index); this module
   keeps the policy, index keeps the speed. Deterministic.
6. context_pack: greedy token-budget context assembly for
   inference: rank by key, take while tokens_est fits budget,
   skip-oversize (not stop) so small records fill the tail.
   Greedy, not knapsack-optimal -- labelled.

No SVD, no network, flags false, model_pull=false, JSONL only.
Generator/model surface: none -- retrieval/curation only, any
local model consumes the packed context (model-agnostic).
"""
from __future__ import annotations
import hashlib
from .trit_filter import key_upper_bound, route_key_planes

PROTOCOL = "goldend-osai-omega/1"; RATE = 0.05
FLAGS = {"mint": False, "socket": False, "fetch": False,
         "model_pull": False, "ue5_launch": False, "ml_kem": False}
GAIA_DECODE = {0: 0, 1: 1, 2: -1}  # code 3 invalid


def planes_from_gaia_i2s(hexstr, dim=64):
    """gaia I2_S hex -> (pos_int, neg_int, energy, trits).
    Bit i of pos_int set iff trit i == +1 (same convention as
    trit_filter planes_to_ints big-endian bytes: trit0 is MSB).
    Wait: planes_to_ints uses int.from_bytes(pos,'big') with
    trit i at byte i//8 bit 7-(i&7), i.e. trit0 = bit dim-1.
    Match that exactly so route_key_planes interops."""
    raw = bytes.fromhex(hexstr)
    if len(raw) * 4 < dim:
        raise ValueError("i2s hex too short for dim")
    pos = neg = energy = 0
    trits = []
    for i in range(dim):
        code = (raw[i >> 2] >> (2 * (i & 3))) & 3
        if code == 3:
            raise ValueError("gaia I2_S code 3 rejected, not repaired")
        t = GAIA_DECODE[code]
        trits.append(t)
        bit = 1 << (dim - 1 - i)
        if t == 1:
            pos |= bit; energy += 1
        elif t == -1:
            neg |= bit; energy += 1
    return pos, neg, energy, trits


def ham_pq(a, b):
    """a,b = (pos,neg,energy[,trits]). Exact plane hamming."""
    return (a[0] ^ b[0]).bit_count() + (a[1] ^ b[1]).bit_count()


def bit_drift(a, b, dim=64):
    return ham_pq(a, b) / dim


def topk_exact(query, records, k=5, exclude=None):
    """records: [(pos,neg,energy)]. Returns ([(idx,key,ham)],
    stats). Exact vs brute sort by (-key, idx): prune only when
    energy bound < current k-th key (strict), so no tied record
    that could enter on index order is ever pruned."""
    qp, qn, qe = query[0], query[1], query[2]
    # v2 inner loop (bench iteration): inline bound 29*min-9*(qe+re),
    # no bisect/ham per record; keep unsorted candidates above the
    # running k-th key threshold, sort once at end. Threshold only
    # rises; candidates below final threshold filtered at end, ties
    # at threshold kept for exact index-order resolution.
    cand = []  # (key, idx)
    kth_key = None
    evaluated = pruned = 0
    for idx, rec in enumerate(records):
        if idx == exclude:
            continue
        re = rec[2]
        if kth_key is not None and \
                29 * (qe if qe < re else re) - 9 * (qe + re) < kth_key:
            pruned += 1
            continue
        evaluated += 1
        a = ((qp & rec[0]) | (qn & rec[1])).bit_count()
        d = ((qp & rec[1]) | (qn & rec[0])).bit_count()
        key = 29 * a - 11 * d - 9 * (qe + re)
        if kth_key is None or key >= kth_key:
            cand.append((key, idx))
            if len(cand) >= k:
                kth_key = sorted((c[0] for c in cand), reverse=True)[k - 1] \
                    if len(cand) == k or key > kth_key else kth_key
    cand.sort(key=lambda t: (-t[0], t[1]))
    best = [(i, key, ham_pq(query, records[i])) for key, i in cand[:k]]
    return best, \
        {"evaluated": evaluated, "pruned": pruned,
         "prune_rate": round(pruned / max(1, evaluated + pruned), 4)}


def delta_etch(base_trits, rec_trits):
    """Sparse delta vs base. Returns dict; bytes model labelled
    1B count + 1B/entry (dim<=64). Exact reconstruction."""
    if len(base_trits) != len(rec_trits):
        raise ValueError("dim mismatch")
    delta = [(i, t) for i, (b, t) in enumerate(zip(base_trits, rec_trits))
             if b != t]
    for _, t in delta:
        if t not in (-1, 0, 1):
            raise ValueError("non-trit rejected, not repaired")
    return {"delta": delta, "n_delta": len(delta),
            "etch_bytes_model": 1 + len(delta),
            "i2s_bytes": (len(rec_trits) + 3) // 4}


def etch_apply(base_trits, etch):
    out = list(base_trits)
    for i, t in etch["delta"]:
        out[i] = t
    return out


def curate_greedy(order, domains, radius_hits, r=20, cap_per_domain=None):
    """Training-data curation policy.
    order: record indices in visit order (caller: domain
    round-robin for balance). domains: idx->domain label.
    radius_hits(idx) -> iterable of kept-candidate indices within
    ham<=r of idx (exact, caller index; must include all kept
    within r). Keep iff no kept record within r and domain cap
    not hit. Returns (kept list in visit order, stats)."""
    kept, kept_set, per_domain = [], set(), {}
    skipped_dupe = skipped_cap = 0
    for idx in order:
        dom = domains[idx]
        if cap_per_domain is not None and \
                per_domain.get(dom, 0) >= cap_per_domain:
            skipped_cap += 1
            continue
        if any(j in kept_set for j in radius_hits(idx)):
            skipped_dupe += 1
            continue
        kept.append(idx); kept_set.add(idx)
        per_domain[dom] = per_domain.get(dom, 0) + 1
    return kept, {"kept": len(kept), "skipped_dupe_ham_le_r": skipped_dupe,
                  "skipped_cap": skipped_cap, "r": r,
                  "cap_per_domain": cap_per_domain,
                  "per_domain_kept": dict(sorted(per_domain.items()))}


def domain_round_robin(domains):
    """Deterministic balanced visit order: cycle domains sorted,
    records in index order within domain."""
    by = {}
    for idx, dom in enumerate(domains):
        by.setdefault(dom, []).append(idx)
    order, pos = [], {d: 0 for d in by}
    doms = sorted(by)
    while len(order) < len(domains):
        for d in doms:
            if pos[d] < len(by[d]):
                order.append(by[d][pos[d]]); pos[d] += 1
    return order


def context_pack(ranked, tokens_est, budget):
    """ranked: [(idx,key,ham)] best-first. Greedy fill token
    budget, skip oversize. Returns (picked idx list, used)."""
    picked, used = [], 0
    for idx, _key, _ham in ranked:
        t = tokens_est[idx]
        if used + t <= budget:
            picked.append(idx); used += t
    return picked, used


def inference():
    """Deterministic self-demo for desktop/ecosystem smoke."""
    base = [1, -1, 0, 1] * 16
    rec = list(base); rec[0] = -1; rec[5] = 1
    etch = delta_etch(base, rec)
    assert etch_apply(base, etch) == rec
    note = f"memsys_infer etch_delta={etch['n_delta']} drift=2/64"
    return {"etch": etch, "note": note,
            "close": hashlib.sha256(note.encode()).hexdigest()[:16]}
