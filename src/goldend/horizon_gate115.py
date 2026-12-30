# SPDX-License-Identifier: MIT
"""Stage115 (unpackaged, pack115 BLOCKED): horizon-gate generalization.

Question: does exact Slice1 soft-meteor native dim64 (pack113, 0.5588
vs bar 0.5007) keep its advantage under horizon abstention, or is the
gain only inside the horizon band? Pre-registered gates
(-320,-200,-100,0) fixed before measurement, never tuned on eval.

Caveat found in reproduction: Slice1 centroids are sparser, so the
winning-key distribution shifts; at gate 0 coverage is LOWER for
Slice1 (A->B 0.2623 vs bar 0.3053) while acc_covered is higher
(0.7717 vs 0.7052). Fixed-gate acc@coverage therefore confounds
threshold shift with ranking quality. Matched-coverage comparison
(rank by winning key, top-fraction accuracy) is the decisive test.

Filter rule held: symmetric transform both sides, soft weight,
abstain at horizon; never select/fold per-row by the scoring key.
Domain labels are scorer cross-consistency, not ground truth.
JEPA bound: zero inference FLOPs claimed only for training-only
heads; this module is centroid routing, no JEPA claim. Trit only,
no SVD. Synthetic labelled where synthetic; corpus numbers are
measured on bench/corpus manifest order split-half + 5-fold.
"""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

PREREGISTERED_GATES = (-320, -200, -100, 0)
MATCHED_FRACTIONS = (0.25, 0.30, 0.50, 0.75, 0.90, 1.00)

def _check(pairs):
    pairs = [(float(k), bool(c)) for k, c in pairs]
    if not pairs:
        raise ValueError("empty pairs rejected")
    if any(not math.isfinite(k) for k, _ in pairs):
        raise ValueError("non-finite key rejected, not repaired")
    return pairs

def gate_curve(pairs, gates=PREREGISTERED_GATES):
    """Acc@coverage at fixed pre-registered winning-key gates."""
    pairs = _check(pairs)
    n = len(pairs)
    out = {}
    for g in gates:
        cov = [c for k, c in pairs if k >= g]
        out[str(g)] = {
            "covered": len(cov),
            "coverage": round(len(cov) / n, 4),
            "acc_covered": round(sum(cov) / len(cov), 4) if cov else None,
        }
    return out

def matched_coverage(pairs, fractions=MATCHED_FRACTIONS):
    """Top-fraction accuracy ranking by winning key desc.

    Ties keep input order (stable sort); k = floor(frac*n), min 1.
    This removes the key-distribution shift between centroid types.
    """
    pairs = _check(pairs)
    ranked = sorted(pairs, key=lambda p: -p[0])
    n = len(ranked)
    out = {}
    for f in fractions:
        if not (0 < f <= 1):
            raise ValueError("fraction out of (0,1] rejected")
        k = max(1, int(f * n))
        top = ranked[:k]
        out[str(f)] = {"k": k, "coverage": round(k / n, 4),
                       "acc": round(sum(c for _, c in top) / k, 4)}
    return out

def compare(bar_pairs, slice1_pairs):
    """Paired verdict at matched coverage; no gate tuning."""
    mb, ms = matched_coverage(bar_pairs), matched_coverage(slice1_pairs)
    deltas = {f: round(ms[f]["acc"] - mb[f]["acc"], 4) for f in mb}
    return {"bar_matched": mb, "slice1_matched": ms,
            "delta_acc": deltas,
            "slice1_wins_all_matched": all(d > 0 for d in deltas.values()),
            "bar_gates": gate_curve(bar_pairs),
            "slice1_gates": gate_curve(slice1_pairs)}

def horizon_gate_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 73,
            "stage": 115, "pack115": "BLOCKED_until_Cloud_confirms_pack114",
            "preregistered_gates": list(PREREGISTERED_GATES),
            "matched_fractions": list(MATCHED_FRACTIONS),
            "gate_tuning_on_eval": False,
            "routing_default": False,
            "label_caveat": "scorer cross-consistency, not ground truth",
            "watts_measured": False}

def inference(prev="0" * 16):
    s = horizon_gate_status()
    note = ("horizon_gate115 preregistered gates -320/-200/-100/0 "
            "matched-coverage decisive, fixed-gate confounded by "
            "key-distribution shift, candidate not default")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
