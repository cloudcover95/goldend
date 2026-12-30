# SPDX-License-Identifier: MIT
"""Stage115 (unpackaged, pack115 BLOCKED): STE+JEPA const lambda0.5
at 12 rounds -- strict-rule pick at depth.

Pre-registered (bench/STE_JEPA_12.md): formation6 const0.75 12 rounds
sigreg -51.8% cos -0.0167 strict=False tradeoff=True; strict pick at
depth would need lambda~0.5 (formation5 const0.5 6 rounds
-19.2%/-0.0028, untested at 12). Identical protocol: 12 rounds x
(JEPA300 + STE40) = 480 STE steps, params 426624, same seeds/eval,
control + const0.75 finals reused from formation6 summary.

Measured (bench/results/ste_jepa_12_const05/, close 7a645a12729ddc53,
358.5s, STE mean 830.3 tok/s, corpus train 5,162,415 / val 293,965
tokens, 245,760 STE tokens seen):
  control   ppl42.50 cos0.6015 sig0.133030
  const0.5  ppl42.53 cos0.5969 sig0.096924
  const0.75 ppl42.66 cos0.5848 sig0.064167
Verdict const0.5 vs control: sigreg -27.1%, cos -0.0046, ppl +0.03,
strict=True, tradeoff=True. Vs const0.75: sigreg +51.0% (worse),
cos +0.0121, ppl -0.13. JEPA-phase sigreg monotone falling
0.120475 -> 0.096950 (-19.5%), no floor hit. Cos +0.0765 over
persistence 0.5204. No JEPA ppl-gain claim (CE-neutral +0.03).
Operating picks: strict lambda=0.5, tradeoff lambda=0.75; neither is
a silent default change -- pick is Cloud's. Trit only, no SVD,
synthetic JEPA head on local corpus, external claims unmeasured.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

ARMS_12R = {
    "control": {"lambda": 0.0, "val_ppl": 42.50, "jepa_cos": 0.6015,
                "sigreg_pred": 0.133030},
    "const0.5": {"lambda": 0.5, "val_ppl": 42.53, "jepa_cos": 0.5969,
                 "sigreg_pred": 0.096924},
    "const0.75": {"lambda": 0.75, "val_ppl": 42.66, "jepa_cos": 0.5848,
                  "sigreg_pred": 0.064167},
}
PERSISTENCE_COS = 0.5204

def verdict(arm, control=None):
    """Strict/tradeoff rules vs control; unknown arm rejected."""
    if arm not in ARMS_12R:
        raise ValueError(f"unknown arm rejected: {arm!r}")
    r, c = ARMS_12R[arm], control or ARMS_12R["control"]
    return {
        "sigreg_vs_control_pct": round(
            100.0 * (r["sigreg_pred"] / c["sigreg_pred"] - 1), 1),
        "cos_vs_control": round(r["jepa_cos"] - c["jepa_cos"], 4),
        "ppl_vs_control": round(r["val_ppl"] - c["val_ppl"], 2),
        "strict_rule": bool(r["jepa_cos"] >= c["jepa_cos"] - 0.01
                            and r["val_ppl"] <= c["val_ppl"] + 0.5),
        "tradeoff_rule": bool(r["jepa_cos"] >= c["jepa_cos"] - 0.02
                              and r["val_ppl"] <= c["val_ppl"] + 0.5),
    }

def jepa_lambda115_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 73,
            "stage": 115, "pack115": "BLOCKED_until_Cloud_confirms_pack114",
            "rounds": 12, "jepa_steps_per_round": 300,
            "ste_steps_per_round": 40, "total_ste_steps": 480,
            "params": 426624, "arms_12r": {k: dict(v) for k, v
                                           in ARMS_12R.items()},
            "verdict_const0.5": verdict("const0.5"),
            "verdict_const0.75": verdict("const0.75"),
            "strict_pick_lambda": 0.5, "tradeoff_pick_lambda": 0.75,
            "silent_default_change": False,
            "ppl_gain_claim": False,
            "close": "7a645a12729ddc53",
            "label": "synthetic JEPA head local corpus; external "
                     "claims unmeasured; no SVD",
            "watts_measured": False}

def inference(prev="0" * 16):
    s = jepa_lambda115_status()
    note = ("jepa_lambda115 const0.5 12r ppl42.53 cos0.5969 "
            "sig0.096924 strict=True sigreg-27.1% cos-0.0046 "
            "const0.75 tradeoff pick")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
