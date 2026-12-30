# SPDX-License-Identifier: MIT
"""Stage115 (unpackaged, pack115 BLOCKED): Slice1 component ablation.

Question: which component of exact Slice1 (pack113: absmean base ->
one meteor epoch gate-320 -> absmean final, A->B 0.5588 vs bar
0.5007) carries the gain -- base sparsity, meteor weighting, or
final absmean quantization? Six pre-registered variants, no tuning:
sign/absmean unweighted, and sign|absmean base x sign|absmean final
with meteor weights. Corpus5445 dim64 manifest order, A even/B odd,
reverse, pooled 5-fold modulo. Labels = scorer cross-consistency,
not ground truth. Trit only, no SVD, model-agnostic.

Measured (bench/results/meteor_ablation115.json):
  pooled5fold: sign_unweighted 0.4830, absmean_unweighted 0.4826,
  sign_meteor_sign 0.4788, absmean_meteor_sign 0.4880,
  sign_meteor_absmean 0.5368, slice1 0.5478.
Verdict: neither absmean sparsity alone nor meteor weighting with a
dense sign final beats the bar pooled; the gain is the interaction
meteor weights x absmean FINAL quantization (+0.0538 pooled over
bar). Absmean base adds a further +0.0110 pooled over sign base
(sign-base variant wins both split-halves, loses pooled -- reported,
not cherry-picked). Candidate still NOT silent routing default.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from .protocol_training113 import (absmean_centroid, sign_centroid,
                                   meteor_weights, CANONICAL_GATE)

VARIANTS = ("sign_unweighted", "absmean_unweighted",
            "sign_meteor_sign", "sign_meteor_absmean",
            "absmean_meteor_sign", "absmean_meteor_absmean_slice1")
POOLED5FOLD = {"sign_unweighted": 0.4830, "absmean_unweighted": 0.4826,
               "sign_meteor_sign": 0.4788, "sign_meteor_absmean": 0.5368,
               "absmean_meteor_sign": 0.4880,
               "absmean_meteor_absmean_slice1": 0.5478}
A_TO_B = {"sign_unweighted": 0.5007, "absmean_unweighted": 0.5007,
          "sign_meteor_sign": 0.4908, "sign_meteor_absmean": 0.5599,
          "absmean_meteor_sign": 0.5162,
          "absmean_meteor_absmean_slice1": 0.5588}
B_TO_A = {"sign_unweighted": 0.4620, "absmean_unweighted": 0.4712,
          "sign_meteor_sign": 0.4730, "sign_meteor_absmean": 0.5288,
          "absmean_meteor_sign": 0.4943,
          "absmean_meteor_absmean_slice1": 0.5219}

def ablation_centroids(domain_rows, gate_key=CANONICAL_GATE):
    """All six variants; empty domains rejected, not repaired."""
    if not domain_rows or any(not rows for rows in domain_rows.values()):
        raise ValueError("empty domain rows rejected")
    out = {v: {} for v in VARIANTS}
    for domain, rows in domain_rows.items():
        out["sign_unweighted"][domain] = sign_centroid(rows)
        out["absmean_unweighted"][domain] = absmean_centroid(rows)
        for base_name, base_f in (("sign", sign_centroid),
                                  ("absmean", absmean_centroid)):
            w = meteor_weights(base_f(rows), rows, gate_key=gate_key,
                               seed=domain)
            out[f"{base_name}_meteor_sign"][domain] = sign_centroid(rows, w)
            key = (f"{base_name}_meteor_absmean_slice1"
                   if base_name == "absmean"
                   else f"{base_name}_meteor_absmean")
            out[key][domain] = absmean_centroid(rows, w)
    return out

def meteor_ablation_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 73,
            "stage": 115, "pack115": "BLOCKED_until_Cloud_confirms_pack114",
            "variants": list(VARIANTS), "pooled5fold": dict(POOLED5FOLD),
            "a_to_b": dict(A_TO_B), "b_to_a": dict(B_TO_A),
            "verdict": "gain_is_meteor_weights_x_absmean_final_interaction",
            "absmean_alone_beats_bar_pooled": False,
            "sign_meteor_sign_beats_bar_pooled": False,
            "absmean_meteor_sign_beats_bar_pooled": True,
            "routing_default": False,
            "label_caveat": "scorer cross-consistency, not ground truth",
            "watts_measured": False}

def inference(prev="0" * 16):
    s = meteor_ablation_status()
    note = ("meteor_ablation115 pooled slice1 0.5478 sign_meteor_absmean "
            "0.5368 absmean_alone 0.4826 bar 0.4830 interaction verdict "
            "candidate not default")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
