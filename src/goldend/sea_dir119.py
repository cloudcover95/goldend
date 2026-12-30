# SPDX-License-Identifier: MIT
"""Stage119 (unpackaged): JuniorSea direction-resolution robustness.

Guard v4 pre: pack118 close ea9f9de22b70a1f6 DRIVE_VERIFIED landed;
pack build only via pack-chain token, this lane staged unpackaged.
No email/commits/pushes. Trit only, no SVD. Goldend
goldend-osai-omega/1 rate0.05 loopback127.0.0.1 flags
mint/socket/fetch/model_pull/ue5_launch/ml_kem=false,
registry28/22 pin:live Land26/Sea27/goldend28, composite slot=None
probe-only seal v2 3a7d61acd4394af6, gate-320 held, GOPS wall
base-243, JEPA SIGReg, watts_measured=false x86. Physics unchanged,
A=+1=left Touring, envelope Land L0+L1 Sea L0+L1-optional L3 trit.

Measured 2026-12-29 (bench/sea_dir119_bench.py,
bench/results/sea_dir119.json close 4f7717f700e86ec0, 2.76s,
360 runs): mag{2,4,6,7,8} x 72 directions at 5deg (0=E 90=S
180=W 270=N in (x,z)), same start/zone/pure-pursuit/3600 cap.
Compass subset reproduces sea_current116 capture/trit/score 40/40
exact; koirig parity ok; receipts verify 360/360; versus land
484/513.1583 sea 561/427.9377; landsea tests 11/11 rc0 incl C11
kernel bridge parity max_dev 0.0 asserted.

- Capture fraction is sample-robust, corridor trit is not. 8-dir
  sample error vs fine: mag7 -0.0139 (0.625 vs 46/72=0.6389),
  mag8 +0.0139 (0.125 vs 8/72=0.1111), mag<=6 exact (72/72 all
  directions capture -- stronger than 116 compass claim). But
  corridor (+1, max_cross<=4) cells exist where 116 saw none:
  mag4 11/72, mag6 7/72, mag7 5/72, mag8 4/72 (245-260deg);
  116 compass trit at mag>=4 was all 0/-1. Corridor is a narrow
  angular lobe around approach-axis direction 251.6deg, missed by
  45deg sampling. Envelope metric = capture fraction + corridor
  angular interval, not compass trit. Candidate, no silent default.
- Failure geometry single contiguous interval per mag: mag7 fail
  10-135deg (26/72, centered ~72.5 vs anti-approach 71.6), mag8
  capture window 235-270deg only (8/72, center 252.5 vs approach
  251.6; compass N=270 is the window edge, not its center).
- Approach-axis opposing component separates per-mag (mag7 max
  captured opp 2.784 < min failed 3.130; mag8 -7.589 < -7.440,
  i.e. favorable component >7.44 needed) but NOT pooled across
  mags (mag6 captures at opp 5.998): opp threshold is mag-relative,
  terminal speed 7.880168 still not a cutoff. Labelled geometry,
  not a routing rule.
- Tail: mag7 worst capture 3573/3600 cap (median 1293) -- near-
  boundary directions capture at >6x baseline ticks; report worst
  with fraction, same lesson as land_phase119.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

# mag -> capture_count/72, corridor_count, failure interval, corridor
# intervals (deg, 0=E 90=S 180=W 270=N), worst capture tick
PER_MAG = {
    2.0: {"capture": 72, "corridor": 23, "fail_intervals": [],
          "corridor_intervals": [[50, 95], [220, 280]],
          "worst_capture": 742, "median_capture": 590.0},
    4.0: {"capture": 72, "corridor": 11, "fail_intervals": [],
          "corridor_intervals": [[65, 80], [235, 265]],
          "worst_capture": 1124, "median_capture": 740.0},
    6.0: {"capture": 72, "corridor": 7, "fail_intervals": [],
          "corridor_intervals": [[70, 75], [240, 260]],
          "worst_capture": 2320, "median_capture": 1310.0},
    7.0: {"capture": 46, "corridor": 5, "fail_intervals": [[10, 135]],
          "corridor_intervals": [[240, 260]],
          "worst_capture": 3573, "median_capture": 1293.0},
    8.0: {"capture": 8, "corridor": 4, "fail_intervals": [[275, 590]],
          "corridor_intervals": [[245, 260]],
          "worst_capture": 309, "median_capture": 281.5},
}
DIRECTIONS = 72


def capture_fraction(mag):
    try:
        return PER_MAG[float(mag)]["capture"] / DIRECTIONS
    except (KeyError, TypeError, ValueError):
        raise ValueError(f"unmeasured mag={mag}") from None


def sea_dir119_status(prev="ea9f9de22b70a1f6"):
    note = ("sea_dir119 capture mag7 46/72 mag8 8/72 window235-270 "
            "corridor mag8 245-260 compass116 40/40 koirig0.0")
    r = gaia_receipt(note, prev,
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 101, "stage": 119,
            "pack118_close": "ea9f9de22b70a1f6",
            "registry": "28 slots/22 pin:live Land26 Sea27 goldend28",
            "composite": "JuniorLandSea slot=None pin:probe-only "
                         "seal v2 3a7d61acd4394af6",
            "bench_close": "4f7717f700e86ec0",
            "bench_close_256": "4f7717f700e86ec02e0ac024ca326224439022"
                               "e12f858ad735b0025d1f88f199",
            "runs": 360, "compass116_match": "40/40",
            "per_mag": {str(m): {**v,
                                 "capture_fraction":
                                     round(v["capture"] / DIRECTIONS, 4)}
                        for m, v in PER_MAG.items()},
            "capture_sample_robust": True,
            "corridor_sample_blind_at_mag_ge_4": True,
            "opp_separates_per_mag": True,
            "opp_separates_pooled": False,
            "versus_land": [484, 513.1583], "versus_sea": [561, 427.9377],
            "kernel_parity_max_dev": 0.0,
            "physics_changed": False, "silent_default_change": False,
            "svd": False, "watts_measured": False,
            "receipt": r, "close": r["close"]}


def inference(prev="ea9f9de22b70a1f6"):
    return sea_dir119_status(prev)
