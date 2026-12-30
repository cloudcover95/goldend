# SPDX-License-Identifier: MIT
"""Stage119 (unpackaged): MathForge lam0.5 multi-seed confirm.

Pre-registered 2026-12-29 inference-jepa lane before new arms ran:
scale115 single init seed7 masked lam0=0.805761 lam0.5=0.810082
lam0.75=0.806584 (1600 rec train1400/val200 seed0=1000, 600ep
full-CE+copy-gate). New init seeds 8,9 x lam {0,0.5,0.75},
identical dataset/protocol; seed7 reused -> n=3 paired by init
seed. Confirm rule fixed in advance: mean paired masked delta
lam0.5-lam0 > 0 AND >=2/3 seeds positive.

Measured (bench/mathforge_multiseed119.py, results/
mathforge_multiseed119.json close 618c96908548bde2, 1072.3s,
watts_measured=false x86, synthetic analytic fields, cell CE not
LM CE/ppl, not 4B):
  masked mean(sd)  lam0 0.804630(0.001458) lam0.5 0.808573(0.002438)
                   lam0.75 0.806859(0.000857)
  copy-gated mean  lam0 0.901094 lam0.5 0.903090 lam0.75 0.902222
  val SIGReg mean  lam0 0.050773 lam0.5 0.045612 lam0.75 0.043636
                   (monotone falling in lambda, every seed)
  paired masked lam0.5-lam0:    [+0.004321,+0.000617,+0.006893]
                                mean +0.003944 sd 0.003155, 3/3 pos
  paired masked lam0.5-lam0.75: [+0.003498,-0.002058,+0.003704]
                                mean +0.001715 sd 0.003269, 2/3 pos
  paired copy-gated lam0.5-lam0 mean +0.001997, 3/3 pos
Verdict: pre-registered confirm rule MET for lam0.5 vs lam0
(mean>0, 3/3). Scope honestly: n=3 init seeds, ONE dataset/val200
shared across seeds (init variance only, not data variance);
delta sd ~ mean, seed8 near-tie +0.000617 (~6/9720 cells);
lam0.5 vs lam0.75 NOT separated (2/3, mean < sd). Consistent with
LM jepa_lambda115/train_seed117 const0.5 strict pick (2 seed sets)
but MathForge cell accuracy is not LM ppl evidence. Candidate
strengthened, still no silent default flip -- Cloud call.
Data scale (+0.0641, scale115) remains ~16x this lambda delta.
Trit only, no SVD, native identity, no per-row key selection,
FrameForge arena untouched. Guard v4: pack118 ea9f9de22b70a1f6
Drive-verified landed; staged unpackaged, pack build only via
pack-chain token. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib, statistics
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

# init seed -> lam -> (masked, copy_gated, val_sigreg)
ARMS = {
    7: {0.0: (0.805761, 0.901667, 0.051299),
        0.5: (0.810082, 0.903854, 0.04655),
        0.75: (0.806584, 0.902083, 0.043688)},
    8: {0.0: (0.805144, 0.901354, 0.050036),
        0.5: (0.805761, 0.901667, 0.045109),
        0.75: (0.807819, 0.902708, 0.042608)},
    9: {0.0: (0.802984, 0.90026, 0.050984),
        0.5: (0.809877, 0.90375, 0.045177),
        0.75: (0.806173, 0.901875, 0.044612)},
}
MASKED_CELLS = 9720

def _paired(lam_a, lam_b, idx=0):
    d = [ARMS[s][lam_a][idx] - ARMS[s][lam_b][idx] for s in sorted(ARMS)]
    return {"per_seed": [round(x, 6) for x in d],
            "mean": round(statistics.mean(d), 6),
            "sd": round(statistics.stdev(d), 6),
            "positive": sum(1 for x in d if x > 0), "n": len(d)}

def verdict():
    d05_0 = _paired(0.5, 0.0)
    d05_75 = _paired(0.5, 0.75)
    return {
        "paired_masked_lam05_minus_lam0": d05_0,
        "paired_masked_lam05_minus_lam075": d05_75,
        "paired_copygated_lam05_minus_lam0": _paired(0.5, 0.0, 1),
        "confirm_rule": "mean paired masked lam0.5-lam0 > 0 and "
                        ">=2/3 seeds positive (pre-registered)",
        "lam05_confirmed_vs_lam0": bool(
            d05_0["mean"] > 0 and d05_0["positive"] >= 2),
        "lam05_separated_from_lam075": bool(
            d05_75["positive"] == 3 and d05_75["mean"] > d05_75["sd"]),
        "sigreg_monotone_every_seed": all(
            ARMS[s][0.0][2] > ARMS[s][0.5][2] > ARMS[s][0.75][2]
            for s in ARMS),
        "n_init_seeds": 3, "shared_dataset_val": True,
        "silent_default_change": False,
    }

def mathforge_multiseed119_status():
    agg = {}
    for lam in (0.0, 0.5, 0.75):
        for idx, field in enumerate(
                ("masked_accuracy", "copy_gated_accuracy",
                 "val_sigreg_expected")):
            vals = [ARMS[s][lam][idx] for s in sorted(ARMS)]
            agg[f"lam{lam}_{field}"] = {
                "per_seed": vals,
                "mean": round(statistics.mean(vals), 6),
                "sd": round(statistics.stdev(vals), 6)}
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 99,
            "stage": 119, "pack118_close": "ea9f9de22b70a1f6",
            "records": 1600, "train": 1400, "val": 200,
            "seed0": 1000, "epochs": 600, "full_ce": True,
            "copy_gate": True, "masked_ce": False,
            "init_seeds": [7, 8, 9], "new_seeds_this_run": [8, 9],
            "aggregate_n3": agg, "verdict": verdict(),
            "masked_cells": MASKED_CELLS,
            "close": "618c96908548bde2",
            "close_256": "92ec9381a0f47c269de9ef3b856506136b9ff62fe"
                         "90bc1cf0ef1263c926b00b0",
            "label": "synthetic analytic fields; cell CE not LM "
                     "CE/ppl; not 4B; n=3 init seeds, shared "
                     "dataset/val; no SVD",
            "watts_measured": False}

def inference(prev="ea9f9de22b70a1f6"):
    s = mathforge_multiseed119_status()
    note = ("mathforge_multiseed119 n3init masked_mean lam0=0.80463 "
            "lam0.5=0.808573 lam0.75=0.806859 paired_d05_0=0.003944 "
            "pos3/3 confirmed=True")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
