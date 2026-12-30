# SPDX-License-Identifier: MIT
"""Stage115 (unpackaged, pack115 BLOCKED): MathForge full-CE +
copy-gate at 5x data, lambda 0 / 0.5 / 0.75.

Pre-registered: training_dataset(320/family, seed0=1000) = 1600
records, 1400 train / 200 val, seeds disjoint from pinned 320 set;
600 full-batch epochs, same init, full-CE (masked_ce=False, pack66
verdict), copy-gate eval. Lam0.75 280-train subset ablation on the
SAME val200 isolates data scale. Amendment before any lam>0 result:
pure-Python sigreg_grad did not finish one B=1400 arm in ~570s;
same math vectorized NumPy, parity value diff 1.4e-16 / grad
2.4e-19 asserted (bench/mathforge_scale115.py).

Measured (bench/results/mathforge_scale115.json, close
ff4ee5d5cf24c235, 583.6s, watts_measured=false x86):
  persistence masked0.2586; zero masked0.2561
  lam0    masked0.8058 cg0.9017 sig0.051299 ce599 0.2071
  lam0.5  masked0.8101 cg0.9039 sig0.046550 ce599 0.2068
  lam0.75 masked0.8066 cg0.9021 sig0.043688 ce599 0.2143
  lam0.75 sub280 masked0.7425 cg0.8696 (same val200)
Data scale is the win: 280->1400 train = +0.0641 masked /
+0.0324 copy-gated at lam0.75, same val. Lambda at scale: 0.5
best masked (+0.0043 vs lam0, +0.0035 vs 0.75), SIGReg monotone
falling with lambda; single seed/init, delta ~42/9720 masked
cells -- candidate, not a silent default change. Consistent
with jepa_lambda115 strict pick 0.5 (LM 12r) and LOFO SIGReg
neutral: SIGReg is not the accuracy cause, data is. Fourier
hardest family in every arm. Synthetic analytic fields, cell CE
not LM CE, not 4B. Trit only, no SVD, no per-row key selection.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

ARMS = {
    "lam0.0": {"lambda": 0.0, "masked_accuracy": 0.805761,
               "copy_gated_accuracy": 0.901667,
               "val_sigreg_expected": 0.051299, "ce_final": 0.2071},
    "lam0.5": {"lambda": 0.5, "masked_accuracy": 0.810082,
               "copy_gated_accuracy": 0.903854,
               "val_sigreg_expected": 0.04655, "ce_final": 0.2068},
    "lam0.75": {"lambda": 0.75, "masked_accuracy": 0.806584,
                "copy_gated_accuracy": 0.902083,
                "val_sigreg_expected": 0.043688, "ce_final": 0.2143},
}
SUB280_LAM075 = {"train_records": 280, "masked_accuracy": 0.74249,
                 "copy_gated_accuracy": 0.869635}
PERSISTENCE_MASKED = 0.258642
MASKED_CELLS = 9720

def verdict():
    best = max(ARMS, key=lambda k: ARMS[k]["masked_accuracy"])
    return {
        "best_masked_arm": best,
        "lam0.5_vs_lam0_masked": round(
            ARMS["lam0.5"]["masked_accuracy"]
            - ARMS["lam0.0"]["masked_accuracy"], 6),
        "lam0.5_vs_lam0.75_masked": round(
            ARMS["lam0.5"]["masked_accuracy"]
            - ARMS["lam0.75"]["masked_accuracy"], 6),
        "data_scale_masked_gain_lam0.75": round(
            ARMS["lam0.75"]["masked_accuracy"]
            - SUB280_LAM075["masked_accuracy"], 6),
        "data_scale_copy_gated_gain_lam0.75": round(
            ARMS["lam0.75"]["copy_gated_accuracy"]
            - SUB280_LAM075["copy_gated_accuracy"], 6),
        "sigreg_monotone_in_lambda": bool(
            ARMS["lam0.0"]["val_sigreg_expected"]
            > ARMS["lam0.5"]["val_sigreg_expected"]
            > ARMS["lam0.75"]["val_sigreg_expected"]),
        "silent_default_change": False,
        "single_seed": True,
    }

def mathforge_scale115_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 73,
            "stage": 115, "pack115": "BLOCKED_until_Cloud_confirms_pack114",
            "records": 1600, "train": 1400, "val": 200,
            "n_per_family": 320, "seed0": 1000, "epochs": 600,
            "full_ce": True, "copy_gate": True, "masked_ce": False,
            "arms": {k: dict(v) for k, v in ARMS.items()},
            "sub280_lam0.75": dict(SUB280_LAM075),
            "persistence_masked": PERSISTENCE_MASKED,
            "masked_cells": MASKED_CELLS,
            "verdict": verdict(),
            "sigreg_grad_np_parity_value_diff": 1.3877787807814457e-16,
            "close": "ff4ee5d5cf24c235",
            "close_256": "ff4ee5d5cf24c23505d7a84a01ac0311e3cbf13c"
                         "6027036c92485c1d6a37a2fb",
            "label": "synthetic analytic fields; cell CE not LM CE; "
                     "not 4B; single seed; no SVD",
            "watts_measured": False}

def inference(prev="0" * 16):
    s = mathforge_scale115_status()
    note = ("mathforge_scale115 1600rec masked lam0.5 0.810082 best "
            "lam0.75 0.806584 sub280 0.74249 data-scale +0.0641")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
