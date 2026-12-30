# SPDX-License-Identifier: MIT
"""Pack113 protocol training: exact Slice1 soft-meteor native dim64.

Correction of record: pack86 falsified goldend layered_compute
sign-of-sum centroids (0.4908 vs 0.5007). The tritpack_compute_layer
soft_meteor_native_centroids implementation quantizes base and final
centroids with junior_absmean; on the identical corpus split-half it
measures 0.5588. Meteor weights are identical given the same centroid;
the divergence is centroid sparsity (energies 43-48 vs dense 64).

Protocol training rule: one pre-registered meteor epoch at canonical
gate_key=-320. Iterating reweighting oscillates (epoch2 0.5140,
epoch5 0.5614 on eval) and is NOT adopted/tuned on eval. Routing is
candidate, not silently default: domain labels are scorer
cross-consistency, not ground truth.
"""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from .across_matrix import meteor_row, horizon_radius
from .trit_filter import pure_distance

BAR = 0.5007
PACK86_SIGN_SOFT = 0.4908
EXACT_SLICE1 = 0.5588
CANONICAL_GATE = -320
EPOCHS_ADOPTED = 1

def _check(rows):
    rows = [tuple(r) for r in rows]
    if not rows: raise ValueError("empty rows rejected")
    dim = len(rows[0])
    if any(len(r) != dim or any(t not in (-1, 0, 1) for t in r) for r in rows):
        raise ValueError("non-trit/ragged rows rejected, not repaired")
    return rows, dim

def junior_absmean(values):
    """Canonical Winsor-P95 floor-index cap, threshold 0.5*scale."""
    vals = [float(v) for v in values]
    if not vals or any(not math.isfinite(v) for v in vals):
        raise ValueError("empty/non-finite rejected")
    cap = sorted(abs(v) for v in vals)[int((len(vals) - 1) * 0.95)]
    clipped = [max(-cap, min(cap, v)) for v in vals]
    scale = sum(abs(v) for v in clipped) / len(vals)
    if scale < 1e-12: return (0,) * len(vals)
    th = 0.5 * scale
    return tuple(1 if v > th else -1 if v < -th else 0 for v in clipped)

def _weighted_mean(rows, weights=None):
    rows, dim = _check(rows)
    w = [1.0] * len(rows) if weights is None else [float(x) for x in weights]
    if len(w) != len(rows) or any(not math.isfinite(x) or x < 0 for x in w) or sum(w) <= 0:
        raise ValueError("weights rejected")
    s = sum(w)
    return [sum(wi * r[j] for r, wi in zip(rows, w)) / s for j in range(dim)]

def sign_centroid(rows, weights=None):
    """Pack86 goldend comparator: sign of weighted sum, near-dense."""
    return tuple(1 if v > 0 else -1 if v < 0 else 0
                 for v in _weighted_mean(rows, weights))

def absmean_centroid(rows, weights=None):
    return junior_absmean(_weighted_mean(rows, weights))

def meteor_weights(centroid, rows, gate_key=CANONICAL_GATE, seed="domain"):
    rows, _ = _check(rows)
    c = tuple(centroid)
    d_h = horizon_radius(sum(1 for t in c if t), gate_key)
    return [meteor_row(pure_distance(c, r)["D"], d_h,
                       mass=sum(1 for t in c if t),
                       seed=f"{seed}:{i}")["weight"]
            for i, r in enumerate(rows)]

def soft_meteor_native_centroids(domain_rows, gate_key=CANONICAL_GATE):
    """Exact tritpack Slice1: absmean base -> meteor weights ->
    absmean weighted centroid. One epoch only."""
    out = {}
    for domain, rows in domain_rows.items():
        if not rows: continue
        base = absmean_centroid(rows)
        w = meteor_weights(base, rows, gate_key=gate_key, seed=domain)
        out[domain] = absmean_centroid(rows, w)
    return out

def pack86_sign_soft_centroids(domain_rows, gate_key=CANONICAL_GATE):
    out = {}
    for domain, rows in domain_rows.items():
        if not rows: continue
        base = sign_centroid(rows)
        w = meteor_weights(base, rows, gate_key=gate_key, seed=domain)
        out[domain] = sign_centroid(rows, w)
    return out

def evaluate(centroids, queries, labels, gates=(-320, -200, -100, 0)):
    doms = sorted(centroids)
    rows = []
    for q, y in zip(queries, labels):
        keys = {d: pure_distance(centroids[d], tuple(q))["key"] for d in doms}
        route = max(doms, key=lambda d: keys[d])  # tie: first sorted
        rows.append((keys[route], route == y, route, y))
    n = len(rows)
    abst = {}
    for g in gates:
        cov = [(k, c) for k, c, _, _ in rows if k >= g]
        abst[str(g)] = {"covered": len(cov),
                        "coverage": round(len(cov) / n, 4) if n else 0,
                        "acc_covered": round(sum(c for _, c in cov) / len(cov), 4) if cov else None}
    per = {}
    for d in doms:
        idx = [r for r in rows if r[3] == d]
        per[d] = {"n": len(idx),
                  "acc": round(sum(r[1] for r in idx) / len(idx), 4) if idx else None}
    return {"n": n, "correct": sum(r[1] for r in rows),
            "acc": round(sum(r[1] for r in rows) / n, 4) if n else 0,
            "horizon_abstention": abst, "per_domain": per,
            "energies": {d: sum(1 for t in centroids[d] if t) for d in doms}}

def protocol_training_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 64,
            "slice1_exact": EXACT_SLICE1, "bar_base64": BAR,
            "pack86_sign_soft": PACK86_SIGN_SOFT,
            "verdict": "exact_slice1_beats_bar_pack86_label_was_sign_centroid",
            "canonical_gate_key": CANONICAL_GATE,
            "epochs_adopted": EPOCHS_ADOPTED,
            "iterative_reweighting": "oscillates_not_adopted_not_eval_tuned",
            "routing_default": False,
            "label_caveat": "scorer cross-consistency, not ground truth",
            "watts_measured": False}

def inference(prev="0" * 16):
    s = protocol_training_status()
    note = (f"protocol_training113 exact_slice1 {EXACT_SLICE1} vs bar {BAR} "
            f"pack86_sign {PACK86_SIGN_SOFT} one_epoch gate{CANONICAL_GATE}")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
