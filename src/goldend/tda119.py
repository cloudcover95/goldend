# SPDX-License-Identifier: MIT
"""Stage119 (unpackaged): TDA strata on corpus117 delta candidate +
merged-5914 pin scaling + scorer-mask delta-size rule.

Guard v4 pre: pack118 close ea9f9de22b70a1f6 DRIVE_VERIFIED landed;
pack build only via pack-chain token, this lane staged unpackaged.
No email/commits/pushes. Trit only junior_absmean/ham_pq/bit-planes/
Betti cap64, key=11*dot-9*ham, no SVD. Goldend goldend-osai-omega/1
rate0.05 loopback127.0.0.1 flags mint/socket/fetch/model_pull/
ue5_launch/ml_kem=false, registry28/22 pin:live Land26/Sea27/
goldend28, composite slot=None probe-only, gate-320 held, GOPS wall
base-243, JEPA SIGReg, watts_measured=false x86.

Measured 2026-12-29 (bench/tda119_bench.py, bench/results/tda119.json
close 543c96d244f7395c, wall 8.971s):
- Strata matched cap19 from corpus117 delta candidate (canonical
  corpus5445 had zero slot26/27/28 records; delta Land19/Sea19/
  goldend159, merged5914 NOT adopted): ham_median/mst_max/b1_peak
  Land 46/46/0, Sea 45/41/2, goldend 54/50/11 (goldend cap32
  53/49/11, cap64 50/48/26 -- b1 cap artefact, never cross-cap).
  Direction vs tda115 fresh-embed (45/42/0, 46/44/3, 52/47/5):
  L3-more-dispersed holds; Land/Sea order flips within 1 ham, so
  L0-vs-L0+L1opt ordering is NOT stable. Embed differs (corpus
  snippet8192 vs path+2048B): direction check, not bit-comparable.
  Dupe-mass matched null seeds1-5: Land/Sea real outside band on
  ham_median+mst_max+b1_peak (null ham 56-58/55-57 vs real 46/45:
  strata far more clustered than random marginals); goldend outside
  on ham/mst, b1 inside band [6,13]. All pin:live => pin variance
  zero, placement->pin undefined, not a predictor claim.
- Merged candidate per-plane cap64: pin_live_share os0.9219
  vault/notes/cad/stock1.0 media0.1719; Spearman n=6 ham_median
  -0.8008 (LOO -0.8030..-0.7454), b1 -0.5488, mst -0.4287,
  corpus_n -0.3043 -- identical ranks to canonical tda115, still
  circular (same maximin set), n=6, no held-out plane: topology
  does NOT predict pin/test success, do not wire.
- Pin_ok cap scaling merged raw 0.7143/0.7333/0.7931/0.7895/0.8276
  @8/16/32/64/128, deduped 0.7143/0.7143/0.7857/0.8136/0.7966:
  non-monotone, selection-reach effect, not topology prediction.
  Global deduped merged 5914->3593.
- Scorer mask: cumulative peaks frozen 6/6 pack117->118 (mask
  111111 gate-320, hottest kernel_engines -100): cumulative mask
  carries 0 slice bits. Delta 117->118 is only 12 files: delta keys
  http_ui-237 kernel-246 web3-324 landsea-362 ports-395 brain-424,
  delta hottest http_ui, delta mask gate-320 = 100100 (http+kernel,
  DOMAIN_SEEDS order) NOT saturated -- refines scorer_mask117
  (delta=100 files saturated 111111): delta-mask signal is a
  function of delta size. Recommendation: seal carries
  delta_domain_keys + delta_hottest_domain + delta file count
  (additive candidate, not wired); read delta mask only with its n;
  slice on loo_margin; gate-320 held, gate-160 test-only, no
  threshold retune, no silent default change.
"""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

STRATA_CAP19 = {
    "JuniorLand26": {"records": 19, "deduped": 19, "ham_median": 46,
                     "mst_max": 46, "b1_peak": 0},
    "JuniorSea27": {"records": 19, "deduped": 19, "ham_median": 45,
                    "mst_max": 41, "b1_peak": 2},
    "goldend28": {"records": 159, "deduped": 150, "ham_median": 54,
                  "mst_max": 50, "b1_peak": 11},
}
PIN_OK_RAW = (0.7143, 0.7333, 0.7931, 0.7895, 0.8276)
PIN_OK_DEDUPED = (0.7143, 0.7143, 0.7857, 0.8136, 0.7966)
SCORER_GATE_KEY = -320
DELTA_117_118 = {"files": 12, "mask_gate320": "100100",
                 "hottest": "http_ui", "hottest_key": -237}
DELTA_115_116 = {"files": 100, "mask_gate320": "111111",
                 "hottest": "landsea_sim", "hottest_key": -104}

def delta_mask_signal(delta_files, mask):
    """Delta-mask readability: saturated mask carries 0 slice bits
    regardless of n; unsaturated mask is readable only with its
    delta file count attached (signal shrinks as delta grows --
    12 files -> 100100, 100 files -> 111111 at gate-320)."""
    if not isinstance(delta_files, int) or delta_files <= 0:
        raise ValueError("delta_files positive int required")
    if not (isinstance(mask, str) and len(mask) == 6
            and set(mask) <= {"0", "1"}):
        raise ValueError("mask must be 6 bits")
    saturated = mask == "111111"
    return {"delta_files": delta_files, "mask": mask,
            "saturated": saturated,
            "slice_signal_bits": 0 if saturated else mask.count("0"),
            "readable_with_n": not saturated,
            "gate_key": SCORER_GATE_KEY}

def strata_order_stable(a, b):
    """Land/Sea ham_median order flipped tda115->tda119 within 1:
    a 1-ham gap at cap19 is not a stable ordering claim."""
    if not (math.isfinite(a) and math.isfinite(b)):
        raise ValueError("finite ham medians required")
    return abs(a - b) > 1

def tda119_status(prev="ea9f9de22b70a1f6"):
    note = ("tda119 strata cap19 land46 sea45 goldend54 ham_median "
            "pin variance zero topology not pin predictor delta12 "
            "mask100100 gate320 held")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 97, "stage": 119,
            "pack118_close": "ea9f9de22b70a1f6",
            "registry": "28 slots/22 pin:live Land26 Sea27 goldend28",
            "strata_cap19": STRATA_CAP19,
            "placement_predicts_pin": False, "pin_variance_strata": 0,
            "topology_predicts_pin_success": False,
            "land_sea_order_stable": strata_order_stable(46, 45),
            "merged_corpus_adopted": False,
            "pin_ok_raw": PIN_OK_RAW, "pin_ok_deduped": PIN_OK_DEDUPED,
            "scorer_gate_key": SCORER_GATE_KEY,
            "cumulative_mask": "111111", "peaks_frozen_117_118": "6/6",
            "delta_117_118": DELTA_117_118,
            "delta_mask_signal": delta_mask_signal(12, "100100"),
            "mask_slice": "delta_domain_keys+delta_hottest+delta_n, loo_margin",
            "gate_retune_adopted": False, "silent_default_change": False,
            "svd": False, "watts_measured": False,
            "receipt": r, "close": r["close"]}

def inference(prev="ea9f9de22b70a1f6"):
    return tda119_status(prev)
