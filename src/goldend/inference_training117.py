# SPDX-License-Identifier: MIT
"""Stage117 (unpackaged): gathered inference math -> LLM training.
Unifies rain_mesh117/black_hole117/omni_legacy117/deep_search117
features into one deterministic training feature vector, trit
centroid classifier with held-out split, JSONL dataset rows with
sha256 per record (parquet transient only, never storage).
JEPA lambda0.5 candidate / 0.75 tradeoff labels retained, no
silent default, no SVD, model_pull=false, paper-only.
"""
from __future__ import annotations
import hashlib, json, math, statistics
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt, junior_absmean
from .deep_search117 import shannon_entropy, entropy_router, adf_lite
from .omni_legacy117 import robust_z, kinematics, mesh_fold

FEATURES = ["z", "q", "entropy", "fold", "velocity", "acceleration",
            "adf_t", "sign", "magnitude"]

def feature_vector(prices):
    p = [float(x) for x in prices]
    if len(p) < 30 or any(not math.isfinite(x) or x <= 0 for x in p):
        raise ValueError(">=30 positive finite prices required")
    z = robust_z(p)
    rets = [math.log(p[i]/p[i-1]) for i in range(1, len(p))]
    cur = statistics.pstdev(rets[-10:]) if len(rets) >= 10 else 0.0
    base = statistics.pstdev(rets) or 1e-9
    vol_ratio = cur / base
    q = 1 - math.exp(-abs(z) * max(vol_ratio - 1, 0))
    kin = kinematics(p)
    ent = shannon_entropy(rets[-60:])
    adf = adf_lite(p[-60:])["adf_t_lite"] if len(p) >= 10 else 0.0
    sign = (z > 0) - (z < 0)
    vec = [z, q, ent, mesh_fold(p), kin["velocity"],
           kin["acceleration"], adf, float(sign), q]
    return {"features": dict(zip(FEATURES, [round(v, 6) for v in vec])),
            "trits": junior_absmean(vec)["trits"],
            "sign_channel": sign, "magnitude_channel": round(q, 6)}

def dataset_row(text, label, prices=None):
    row = {"text": text, "label": label,
           "sha256": hashlib.sha256(text.encode()).hexdigest()}
    if prices:
        row["features"] = feature_vector(prices)["features"]
    return row

def to_jsonl(rows):
    seen, out = set(), []
    for r in rows:
        if not r["text"].strip() or r["sha256"] in seen:
            continue
        seen.add(r["sha256"]); out.append(json.dumps(r, sort_keys=True))
    return "\n".join(out) + ("\n" if out else "")

def train_centroids(samples):
    """samples: [(trits,label)] -> per-label trit centroid."""
    by = {}
    for trits, label in samples:
        by.setdefault(label, []).append(trits)
    cent = {}
    for label, rows in sorted(by.items()):
        dim = len(rows[0])
        cent[label] = junior_absmean(
            [statistics.fmean(r[j] for r in rows) for j in range(dim)])["trits"]
    return cent

def predict(trits, centroids):
    best, best_key, margin = None, None, 0
    keys = {}
    for label, cent in centroids.items():
        dot = sum(a*b for a, b in zip(trits, cent))
        ham = sum(abs(a-b) for a, b in zip(trits, cent))
        keys[label] = 11*dot - 9*ham
    ranked = sorted(keys.items(), key=lambda kv: -kv[1])
    best, best_key = ranked[0]
    margin = best_key - ranked[1][1] if len(ranked) > 1 else best_key
    return {"label": best if best_key >= -320 and margin > 0 else None,
            "key": best_key, "margin": margin,
            "abstain": best_key < -320 or margin == 0}

def heldout_eval(samples, holdout_every=5):
    train = [s for i, s in enumerate(samples) if i % holdout_every]
    test = [s for i, s in enumerate(samples) if not i % holdout_every]
    cent = train_centroids(train)
    correct = covered = 0
    for trits, label in test:
        pred = predict(trits, cent)
        if not pred["abstain"]:
            covered += 1
            correct += pred["label"] == label
    return {"train": len(train), "test": len(test), "covered": covered,
            "coverage": round(covered/len(test), 4) if test else 0,
            "accuracy_covered": round(correct/covered, 4) if covered else 0,
            "labels": "synthetic_or_scorer_not_ground_truth"}

def inference_training117_status(prev="7c617788277c4253"):
    note = "inference_training117 gathered-math features trit-centroid heldout jsonl paper"
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"module": "inference_training117", "features": FEATURES,
            "jepa_lambda_candidate": 0.5, "jepa_lambda_tradeoff": 0.75,
            "silent_default": False, "protocol": PROTOCOL, "rate": RATE,
            "bind": BIND, "flags": dict(FLAGS), "receipt": r,
            "watts_measured": False, "ecosystem_modules": 96}
