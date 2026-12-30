# SPDX-License-Identifier: MIT
"""Stage121 (unpackaged): TDA on corpus candidate6097 + scorer mask
packs118->119->120.

Guard v4 pre: pack120 close bcca06152086b418 DRIVE_VERIFIED landed;
pack build only via pack-chain token, this lane staged unpackaged.
No email/commits/pushes. Trit only junior_absmean/ham_pq/bit-planes/
Betti cap64, key=11*dot-9*ham, no SVD. Goldend goldend-osai-omega/1
rate0.05 loopback127.0.0.1 flags mint/socket/fetch/model_pull/
ue5_launch/ml_kem=false, registry28/22 pin:live Land26/Sea27/
goldend28, composite slot=None probe-only, gate-320 held, GOPS wall
base-243, JEPA SIGReg, watts_measured=false x86.

Measured 2026-12-30 (bench/tda121_bench.py, bench/results/
tda121.json close 8d935b5c2a8e8a01, wall 8.523s):
- Strata rerun-verified vs tda119: Land cap19 ham_median/mst_max/
  b1 46/46/0, Sea 45/41/2 (bit-identical, delta117 unchanged).
  goldend combined delta117+119 records 159->227 (deduped 184,
  dupe_frac 0.1894): cap19 54/50/11 and cap32 53/49/11 IDENTICAL
  to tda119 -- maximin set stable under +68 records; cap64 ham50
  mst 48->47, b1 26->35 (b1 cap artefact grows with cap, never
  cross-cap). Matched null cap19: Land/Sea outside band on all
  three; goldend outside ham/mst, b1 inside.
- Candidate6097 (5445+469+183, NOT adopted: corpus119 full@5
  0.5148 < canonical 0.5209): per-plane cap64 pin_live_share os
  0.9375->0.9062, vault/notes/cad/stock 1.0, media 0.1719.
  Spearman n=6 ham_median -0.8008 (LOO -0.8030..-0.7454), b1
  -0.5488, mst -0.4287, corpus_n -0.3043 -- identical ranks third
  run running, still circular (same maximin set), no held-out
  plane: topology does NOT predict pin/test success, do not wire.
  Pin_ok scaling raw 0.7143/0.7143/0.7931/0.8036/0.8125 @8/16/32/
  64/128, deduped 0.7143/0.6923/0.7778/0.8214/0.8125: deduped
  non-monotone (dip at 16), selection-reach not prediction.
  Global deduped candidate 6097->3673.
- Scorer mask: pack120 seal rescore EXACT (keys/mask/hottest).
  Peaks: 118->119 landsea_sim -104->-61 moved only (5/6 frozen);
  119->120 frozen 6/6. Cumulative mask 111111 saturated packs116->
  120, hottest landsea_sim -61: cumulative carries 0 slice bits
  for five packs. Delta119->120 = 57 files: keys landsea -99
  ports -188 kernel -260 http -308 web3 -324 brain -381, hottest
  landsea_sim, mask gate-320 101101 (http/ports/kernel/landsea,
  DOMAIN_SEEDS order) NOT saturated at n=57 -- refines the
  scorer119 saturation rule (median sat n=45 on stage119 extras
  distribution): saturation is distribution-dependent, not an
  n-only threshold; read delta mask only with its n AND keys.
  Recommendation unchanged: seal carries delta_domain_keys +
  delta_hottest_domain + delta_n (additive candidate, not wired);
  gate-320 held, gate-160 test-only, no retune, no silent default.
"""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

STRATA_CAP19 = {
    "JuniorLand26": {"records": 19, "deduped": 19, "ham_median": 46,
                     "mst_max": 46, "b1_peak": 0},
    "JuniorSea27": {"records": 19, "deduped": 19, "ham_median": 45,
                    "mst_max": 41, "b1_peak": 2},
    "goldend28": {"records": 227, "deduped": 184, "ham_median": 54,
                  "mst_max": 50, "b1_peak": 11},
}
PIN_OK_RAW = (0.7143, 0.7143, 0.7931, 0.8036, 0.8125)
PIN_OK_DEDUPED = (0.7143, 0.6923, 0.7778, 0.8214, 0.8125)
SCORER_GATE_KEY = -320
DELTA_119_120 = {"files": 57, "mask_gate320": "101101",
                 "hottest": "landsea_sim", "hottest_key": -99}

def delta_mask_signal(delta_files, mask):
    """Delta-mask readability (tda121 refinement): a saturated mask
    carries 0 slice bits; an unsaturated mask is readable only with
    its delta file count AND domain keys attached -- saturation is
    distribution-dependent (12 files -> 100100 unsaturated,
    57 files -> 101101 unsaturated, 100 files -> 111111 saturated
    at gate-320), never an n-only threshold."""
    if not isinstance(delta_files, int) or delta_files <= 0:
        raise ValueError("delta_files positive int required")
    if not (isinstance(mask, str) and len(mask) == 6
            and set(mask) <= {"0", "1"}):
        raise ValueError("mask must be 6 bits")
    saturated = mask == "111111"
    return {"delta_files": delta_files, "mask": mask,
            "saturated": saturated,
            "slice_signal_bits": 0 if saturated else mask.count("0"),
            "readable_with_n_and_keys": not saturated,
            "n_only_threshold_valid": False,
            "gate_key": SCORER_GATE_KEY}

def strata_order_stable(a, b):
    """Land/Sea ham_median gap of 1 at cap19 is not a stable
    ordering claim (tda119 rule, rerun-verified tda121)."""
    if not (math.isfinite(a) and math.isfinite(b)):
        raise ValueError("finite ham medians required")
    return abs(a - b) > 1

def tda121_status(prev="bcca06152086b418"):
    note = ("tda121 candidate6097 strata cap19 land46 sea45 "
            "goldend54 stable topology not pin predictor peaks "
            "frozen6/6 delta57 mask101101 gate320 held")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 133, "stage": 121,
            "pack120_close": "bcca06152086b418",
            "registry": "28 slots/22 pin:live Land26 Sea27 goldend28",
            "strata_cap19": STRATA_CAP19,
            "placement_predicts_pin": False, "pin_variance_strata": 0,
            "topology_predicts_pin_success": False,
            "land_sea_order_stable": strata_order_stable(46, 45),
            "candidate6097_adopted": False,
            "pin_ok_raw": PIN_OK_RAW, "pin_ok_deduped": PIN_OK_DEDUPED,
            "scorer_gate_key": SCORER_GATE_KEY,
            "cumulative_mask": "111111", "peaks_frozen_119_120": "6/6",
            "peaks_moved_118_119": {"landsea_sim": [-104, -61]},
            "pack120_seal_rescore_exact": True,
            "delta_119_120": DELTA_119_120,
            "delta_mask_signal": delta_mask_signal(57, "101101"),
            "mask_slice": "delta_domain_keys+delta_hottest+delta_n, loo_margin",
            "gate_retune_adopted": False, "silent_default_change": False,
            "svd": False, "watts_measured": False,
            "receipt": r, "close": r["close"]}

def inference(prev="bcca06152086b418"):
    return tda121_status(prev)
