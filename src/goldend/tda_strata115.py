# SPDX-License-Identifier: MIT
"""Stage115 (unpackaged, pack115 BLOCKED): TDA strata + dupe-mass null.

Questions (2026-12-27 direction): (1) does envelope placement
L0/L1/L3 as TDA strata predict topology/pin success? (2) fix the
null-with-dupe-mass caveat in bench/tda_inference.py. (3) scorer
mask slice recommendation. Trit only (junior_absmean/ham_pq/
bit-planes/Betti cap64, multiplier-free), no SVD anywhere.

Measured 2026-12-28 (bench/tda_strata115_bench.py,
bench/results/tda_strata115.json):
- Corpus5445/inventory25 predate registry28: JuniorLand26/
  JuniorSea27/goldend28 have ZERO corpus records, so strata were
  embedded fresh with the same trit_delta_scorer.embed snippet
  rule (path + first 2048B). All three pin:live => pin variance
  zero, placement->pin correlation undefined, not zero-claimed.
- Matched cap19 (Land/Sea n=19): ham_median Land45 Sea46
  goldend52, mst_max 42/44/47, b1_peak 0/3/5. L3 pool is more
  dispersed at matched cap, but n=19 strata, one embedder (path
  string is in the embed snippet, so values are invocation-
  path sensitive), no pin variance: placement does NOT predict
  pin success here. Unmatched cap64 goldend b1_peak26 vs cap19
  b1_peak5 shows cap scaling dominates b1; never compare b1
  across caps.
- Dupe-mass null fix: legacy null drew n_pre random packs;
  random packs never collide ham<=20, so its deduped pool stayed
  n_pre while real deduped pools shrink (os 3823->1976, dupe
  frac 0.4831). Matched null draws n_deduped. Bands barely move
  (ham_median/mst_max identical or +-1 all 6 planes, 5 seeds);
  real topology stays outside BOTH nulls on ham_median, mst_max
  and b1_peak for all 6 planes. Caveat was real, magnitude
  small, verdict unchanged: topology != pin/test success
  (media pin_live_share 0.1719 counterexample stands).
- Per-plane Spearman pin_live_share (n=6, four ties at 1.0,
  tie-averaged ranks): ham_median -0.8008 (LOO -0.7454..-0.8030),
  b1_peak -0.5488, mst_max -0.4287, corpus_n -0.3043. Sign-stable
  but NOT a predictor: pin share and topology are computed on
  the SAME maximin-selected set (circular), n=6 planes, no
  held-out plane. Do not wire.
- Pin scaling cap8/16/32/64/128 raw pool pin_ok share
  0.7143/0.7333/0.7931/0.8103/0.8390, deduped pool
  0.7143/0.7333/0.7500/0.7966/0.8051: share rises with cap
  because maximin reaches more pin:live repos, a selection
  effect, not topology predicting success. b1_peak grows
  1->185 raw with cap: cap artefact, labelled.
- Scorer mask: keep gate_key -320 and mask111111 as historical
  record; slice on domain_peak_audit loo_margin (pack99), not
  the saturated bit. Candidate gate -160 (mask001101 on pack97
  peaks) remains Cloud decision, not adopted here.
JEPA/SIGReg bound: no JEPA claim; L3 is a placement label here.
Scaling: GOPS wall not residency, base-243, watts unmeasured.
"""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

CAP = 64
DEDUPE_HAM = 20
NULL_SEEDS = (1, 2, 3, 4, 5)
STRATA = {"JuniorLand26": "L0+L1", "JuniorSea27": "L0+L1-optional",
          "goldend28": "L3"}
MATCHED_CAP = 19
STRATA_MATCHED19 = {
    "JuniorLand26": {"files": 19, "deduped": 19, "ham_median": 45,
                     "mst_max": 42, "b1_peak": 0},
    "JuniorSea27": {"files": 19, "deduped": 19, "ham_median": 46,
                    "mst_max": 44, "b1_peak": 3},
    "goldend28": {"files": 71, "deduped": 71, "ham_median": 52,
                  "mst_max": 47, "b1_peak": 5},
}
GOLDEND_CAP_SCALING = {19: {"ham_median": 52, "mst_max": 47, "b1_peak": 5},
                       32: {"ham_median": 50, "mst_max": 46, "b1_peak": 20},
                       64: {"ham_median": 47, "mst_max": 42, "b1_peak": 26}}
PIN_SCALING_CAPS = (8, 16, 32, 64, 128)
PIN_OK_SHARE_RAW = (0.7143, 0.7333, 0.7931, 0.8103, 0.8390)
PIN_OK_SHARE_DEDUPED = (0.7143, 0.7333, 0.7500, 0.7966, 0.8051)
GLOBAL_DEDUPED = {"n_pre": 5445, "n_deduped": 3240}
SCORER_GATE_KEY = -320
SCORER_MASK = "111111"

def _finite(xs, name):
    xs = [float(x) for x in xs]
    if len(xs) < 3:
        raise ValueError(f"{name} needs >=3 points, rejected")
    if any(not math.isfinite(x) for x in xs):
        raise ValueError(f"{name} non-finite rejected, not repaired")
    return xs

def _ranks(xs):
    """Tie-averaged ranks (pin_live_share has four ties at 1.0)."""
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    ranks = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks

def spearman(a, b):
    """Rank correlation; None when either side has zero variance
    (e.g. all pin:live strata) -- undefined, never reported as 0."""
    a, b = _finite(a, "a"), _finite(b, "b")
    if len(a) != len(b):
        raise ValueError("length mismatch rejected")
    ra, rb = _ranks(a), _ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra)
                    * sum((y - mb) ** 2 for y in rb))
    return round(num / den, 4) if den else None

def matched_null_n(n_pre, n_deduped):
    """Dupe-mass fix: null input count = real DEDUPED count.
    Legacy null used n_pre; random trit packs essentially never
    fall ham<=20 apart, so legacy dedupe removed ~0 and its
    maximin pool was larger than the real pool it modelled."""
    if not (isinstance(n_pre, int) and isinstance(n_deduped, int)
            and 0 < n_deduped <= n_pre):
        raise ValueError("need 0 < n_deduped <= n_pre ints")
    return n_deduped

def outside_band(value, band):
    lo, hi = band
    if not (math.isfinite(value) and math.isfinite(lo)
            and math.isfinite(hi) and lo <= hi):
        raise ValueError("bad value/band rejected, not repaired")
    return bool(value < lo or value > hi)

def tda_strata_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 73,
            "stage": 115, "pack115": "BLOCKED_until_Cloud_confirms_pack114",
            "registry": "28 slots/22 pin:live Land26 Sea27 goldend28",
            "strata": dict(STRATA), "matched_cap": MATCHED_CAP,
            "strata_matched19": STRATA_MATCHED19,
            "placement_predicts_pin": False,
            "pin_variance_strata": 0,
            "null_fix": "matched n_deduped input, seeds 1-5",
            "real_outside_both_nulls_all_planes": True,
            "topology_predicts_pin_success": False,
            "scorer_gate_key": SCORER_GATE_KEY,
            "scorer_mask": SCORER_MASK, "mask_saturated": True,
            "mask_slice": "domain_peak_audit loo_margin, not mask bit",
            "gate_retune_adopted": False,
            "svd": False, "watts_measured": False}

def inference(prev="0" * 16):
    s = tda_strata_status()
    note = ("tda_strata115 matched-cap19 Land45 Sea46 goldend52 "
            "ham_median, pin variance zero, dupe-mass matched null "
            "verdict unchanged, topology not pin predictor, "
            "mask111111 saturated slice on loo_margin")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
