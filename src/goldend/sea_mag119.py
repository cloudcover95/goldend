# SPDX-License-Identifier: MIT
"""Stage119 (unpackaged): JuniorSea magnitude-boundary refinement.

Guard v4 pre: pack118 close ea9f9de22b70a1f6 DRIVE_VERIFIED landed;
pack build only via pack-chain token, this lane staged unpackaged.
No email/commits/pushes. Trit only, no SVD. Goldend
goldend-osai-omega/1 rate0.05 loopback127.0.0.1 flags
mint/socket/fetch/model_pull/ue5_launch/ml_kem=false,
registry28/22 pin:live Land26/Sea27/goldend28, composite slot=None
probe-only seal v2 3a7d61acd4394af6, gate-320 held, GOPS wall
base-243, JEPA SIGReg, watts_measured=false x86. Physics unchanged,
A=+1=left Touring, envelope Land L0+L1 Sea L0+L1-optional L3 trit.

Measured 2026-12-29 (bench/sea_mag119_bench.py,
bench/results/sea_mag119.json close 944875ec1545889f, 4.28s,
432 new runs + sea_dir119 anchors): mag{6.25,6.5,6.75,7.25,7.5,7.75}
x 72 directions at 5deg, same start/zone/pure-pursuit/3600 cap.
Versus land 484/513.1583 sea 561/427.9377; tournament 9/9 land,
coop 9/9, sea mean 566.8889/421.9484; koirig parity max_dev 0.0
(speed divergence 0.0, mixed 390t); receipts verify 432/432.

- Capture count monotone nonincreasing over quarter grid 6.0-8.0:
  72,72,72,59,46,36,27,16,8 (/72). Smooth window narrowing, no
  cliff; onset between mag6.5 (72/72, worst 3160) and mag6.75
  (59/72, fail 40-100deg) -- well below terminal speed 7.880168,
  which is not the operability onset.
- Capture window contiguous at every mag>6.5, center 250.0-252.5deg
  vs approach axis 251.57deg (sampled 5deg); half-width 147.5
  (6.75), 115 (7), 90 (7.25), 67.5 (7.5), 40 (7.75), 20 (8).
  Envelope metric candidate: capture fraction + window
  center/half-width; no silent routing default.
- Corridor (+1) count 7,7,7,5,5,4,4,4,4; corridor interval
  stabilizes 245-260deg from mag7.25 on (240-260 at 6.75/7).
- Opp component separates per-mag at every refined mag (e.g. mag7.25
  max captured -0.198011 < min failed +0.198011; mag7.5 -2.982807 <
  -2.756680), still not pooled (sea_dir119). Threshold is
  mag-relative geometry label, not a routing rule.
- Tail survivorship: worst capture 3576 (6.75), 3511 (7.25), 3525
  (7.5) near 3600 cap, then 2994 (7.75), 309 (8) -- worst tick
  falls at high mag only because near-boundary directions fail
  outright. Report fraction + worst/median together.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

# mag -> capture/72, corridor, capture window [start,end] deg (end may
# exceed 360; None = full circle), center, half-width, worst, median
PER_MAG = {
    6.0: {"capture": 72, "corridor": 7, "window": None,
          "center_deg": None, "half_width_deg": 180.0,
          "worst_capture": 2320, "median_capture": 1310.0},
    6.25: {"capture": 72, "corridor": 7, "window": None,
           "center_deg": None, "half_width_deg": 180.0,
           "worst_capture": 2675, "median_capture": 1485.0},
    6.5: {"capture": 72, "corridor": 7, "window": None,
          "center_deg": None, "half_width_deg": 180.0,
          "worst_capture": 3160, "median_capture": 1724.5},
    6.75: {"capture": 59, "corridor": 5, "window": [105, 395],
           "center_deg": 250.0, "half_width_deg": 147.5,
           "worst_capture": 3576, "median_capture": 1543.0},
    7.0: {"capture": 46, "corridor": 5, "window": [140, 365],
          "center_deg": 252.5, "half_width_deg": 115.0,
          "worst_capture": 3573, "median_capture": 1293.0},
    7.25: {"capture": 36, "corridor": 4, "window": [165, 340],
           "center_deg": 252.5, "half_width_deg": 90.0,
           "worst_capture": 3511, "median_capture": 1100.0},
    7.5: {"capture": 27, "corridor": 4, "window": [185, 315],
          "center_deg": 250.0, "half_width_deg": 67.5,
          "worst_capture": 3525, "median_capture": 867.0},
    7.75: {"capture": 16, "corridor": 4, "window": [215, 290],
           "center_deg": 252.5, "half_width_deg": 40.0,
           "worst_capture": 2994, "median_capture": 322.0},
    8.0: {"capture": 8, "corridor": 4, "window": [235, 270],
          "center_deg": 252.5, "half_width_deg": 20.0,
          "worst_capture": 309, "median_capture": 281.5},
}
DIRECTIONS = 72
APPROACH_AXIS_DEG = 251.57


def capture_fraction(mag):
    try:
        return PER_MAG[float(mag)]["capture"] / DIRECTIONS
    except (KeyError, TypeError, ValueError):
        raise ValueError(f"unmeasured mag={mag}") from None


def sea_mag119_status(prev="ea9f9de22b70a1f6"):
    note = ("sea_mag119 capture 72/72/72/59/46/36/27/16/8 monotone "
            "onset6.5-6.75 window center250-252.5 koirig0.0")
    r = gaia_receipt(note, prev,
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    counts = [PER_MAG[m]["capture"] for m in sorted(PER_MAG)]
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 104, "stage": 119,
            "pack118_close": "ea9f9de22b70a1f6",
            "registry": "28 slots/22 pin:live Land26 Sea27 goldend28",
            "composite": "JuniorLandSea slot=None pin:probe-only "
                         "seal v2 3a7d61acd4394af6",
            "bench_close": "944875ec1545889f",
            "bench_close_256": "944875ec1545889f91b9a62c50e6b5acf388"
                               "ec094481eb2c59d5135da74a104d",
            "runs_new": 432, "approach_axis_deg": APPROACH_AXIS_DEG,
            "per_mag": {str(m): {**v,
                                 "capture_fraction":
                                     round(v["capture"] / DIRECTIONS, 4)}
                        for m, v in PER_MAG.items()},
            "capture_counts_ordered": counts,
            "capture_monotone_nonincreasing": all(
                counts[i] >= counts[i + 1]
                for i in range(len(counts) - 1)),
            "onset_between_mag": [6.5, 6.75],
            "opp_separates_per_mag": True,
            "opp_separates_pooled": False,
            "versus_land": [484, 513.1583], "versus_sea": [561, 427.9377],
            "tournament": {"matches": 9, "wins_land": 9, "wins_sea": 0,
                           "coop_complete": 9},
            "kernel_parity_max_dev": 0.0,
            "physics_changed": False, "silent_default_change": False,
            "svd": False, "watts_measured": False,
            "receipt": r, "close": r["close"]}


def inference(prev="ea9f9de22b70a1f6"):
    return sea_mag119_status(prev)
