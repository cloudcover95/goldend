# SPDX-License-Identifier: MIT
"""seqmodel121 — more capable modeling inside the
protocol, generic sequence modelling over trit packs.
Two upgrades over the model_block121 reference:

1. TritLinear: weight rows are quantized ONCE through
   junior_absmean (pre-quantized rows — the fix
   identified on model_block121, applied here as the
   default path). Forward is integer dot over trits
   times the row gamma; the float reference path is
   kept for parity reporting, and the parity delta is
   REPORTED, never hidden (quantization is lossy and
   says so).

2. LatentPredictor (JEPA-shaped): given a context of
   sealed window packs (pointstream121), predict the
   next window's embedding with a TritLinear head and
   score prediction vs actual by the protocol scorer.
   Horizon abstention: when the context packs disagree
   with each other below the gate, the predictor
   ABSTAINS instead of predicting from noise — the
   stack's filter rule (symmetric transforms, soft
   weights, horizon abstention) applied to modeling.

Weights are seeded FIXTURES (labelled, not learned).
No training happens here: train=false stands; this is
inference machinery and its parity evidence.
"""
from __future__ import annotations

import math
import random

from .core import junior_absmean
from .gamma_scale121 import gamma_of

GATE = -320


class TritLinear:
    """Pre-quantized rows: quantize once, forward many."""

    def __init__(self, weights):
        self.rows = []
        for w in weights:
            g = gamma_of([float(x) for x in w])
            self.rows.append((g["trits"], g["gamma"]))
        self.dim = len(weights[0]) if weights else 0

    def forward(self, x):
        return [sum(t * v for t, v in zip(trits, x)) * gamma
                for trits, gamma in self.rows]

    @staticmethod
    def forward_ref(weights, x):
        return [sum(w * v for w, v in zip(row, x))
                for row in weights]

    def parity(self, weights, x):
        a = self.forward(x)
        b = self.forward_ref(weights, x)
        return max(abs(p - q) for p, q in zip(a, b)) if a else 0.0


def _score(a, b):
    return (11 * sum(x * y for x, y in zip(a, b))
            - 9 * sum(abs(x - y) for x, y in zip(a, b)))


def _mean_trits(packs):
    n = len(packs[0])
    return [round(sum(p[i] for p in packs) / len(packs))
            for i in range(n)]


class LatentPredictor:
    def __init__(self, dim, seed=121):
        rng = random.Random(seed)
        w = [[rng.uniform(-1, 1) for _ in range(dim)]
             for _ in range(dim)]
        self.head = TritLinear(w)
        self.weights = w
        self.dim = dim

    def context_agreement(self, context_packs):
        """Mean pairwise scorer agreement of the context
        with its own mean — the horizon check."""
        if len(context_packs) < 2:
            return None  # not enough context to judge
        m = _mean_trits(context_packs)
        scores = [_score(m, p) for p in context_packs]
        return sum(scores) / len(scores)

    def predict(self, context_packs):
        agree = self.context_agreement(context_packs)
        # Horizon rule: the context must agree with its
        # own mean (positive mean scorer agreement). At
        # or below zero the mean pack represents nothing
        # the context actually said — abstain.
        if agree is not None and agree <= 0:
            return {"abstained": True, "agreement": agree,
                    "reason": "context below horizon gate"}
        m = _mean_trits(context_packs)
        pred = self.head.forward([float(v) for v in m])
        g = gamma_of(pred)
        return {"abstained": False, "agreement": agree,
                "pred_trits": g["trits"], "pred_gamma": g["gamma"],
                "weights_label": "seeded_fixture_not_learned"}

    def score_prediction(self, pred, actual_pack):
        return _score(pred["pred_trits"], actual_pack)


def seqmodel121_status():
    return {"module": "seqmodel121",
            "prequantized_rows": True,
            "horizon_abstention": True,
            "weights_label": "seeded_fixture_not_learned",
            "train": False, "model_pull": False}
