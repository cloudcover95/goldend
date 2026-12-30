# SPDX-License-Identifier: MIT
"""Stage124 (unpackaged): JuniorSea onset refinement + drag guard.

Guard v4 pre: pack120 close bcca06152086b418 DRIVE_VERIFIED landed;
pack build only via pack-chain token, this lane staged unpackaged.
No email/commits/pushes. Trit only, no SVD. Goldend
goldend-osai-omega/1 rate0.05 loopback127.0.0.1 flags
mint/socket/fetch/model_pull/ue5_launch/ml_kem=false,
registry28/22 pin:live Land26/Sea27/goldend28, composite slot=None
probe-only seal v2 3a7d61acd4394af6, gate-320 held, GOPS wall
base-243, JEPA SIGReg, watts_measured=false x86. Physics unchanged,
A=+1=left Touring, envelope Land L0+L1 Sea L0+L1-optional L3 trit.

Measured 2026-12-30 (bench/sea_onset124_bench.py,
bench/results/sea_onset124.json close 3963485ddbc838d0, 2.6s,
288 new runs + sea_mag119 anchors): mag{6.55,6.60,6.65,6.70} x 72
directions at 5deg, same start/zone/pure-pursuit/3600 cap.
Versus land 484/513.1583 sea 561/427.9377; tournament land 9/9
coop 9/9 sea mean 421.9484; receipts 288/288.

- Onset narrowed from (6.5,6.75] to (6.65,6.70]: capture 72/72 at
  6.55/6.60/6.65 (worst 3279/3407/3545, median 1783/1847/1915.5),
  first failure at 6.70 = 64/72, fail interval 55-90deg, capture
  window [95,410] center 252.5 half-width 160.0. Curve over
  6.5..6.75 = 72,72,72,72,64,59 monotone nonincreasing.
- Corridor +1 stays 7 through 6.65 (intervals 70-75 + 240-260),
  drops to 5 at 6.70 (240-260 only). Opp separates at 6.70
  (max captured 6.231006 < min failed 6.356178), per-mag only.
- Drag-divergence guard extended beyond the landed one-step sweep:
  24 one-step cases incl out-of-clamp starts v=+-12 dev 0.0,
  600-tick mixed script at start speeds -5/+10 (displaced y=0.8,
  vy=2.5, current (0.3,-0.1)) dev 0.0, 3600-tick full-throttle
  terminal 7.880168 both, dev 0.0. No divergence present: the
  x0.1-drag fix holds at clamp/long-horizon edges; guard is now a
  codified regression, not a repair. Koirig parity mixed 390t 0.0.
- Envelope metric candidate unchanged: capture fraction + window
  center/half-width; no silent routing default, no physics change.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

# mag -> capture/72, corridor, window [start,end] deg (None=full),
# center, half-width, worst, median (anchors 6.5/6.75 sea_mag119)
PER_MAG = {
    6.5: {"capture": 72, "corridor": 7, "window": None,
          "center_deg": None, "half_width_deg": 180.0,
          "worst_capture": 3160, "median_capture": 1724.5},
    6.55: {"capture": 72, "corridor": 7, "window": None,
           "center_deg": None, "half_width_deg": 180.0,
           "worst_capture": 3279, "median_capture": 1783.0},
    6.6: {"capture": 72, "corridor": 7, "window": None,
          "center_deg": None, "half_width_deg": 180.0,
          "worst_capture": 3407, "median_capture": 1847.0},
    6.65: {"capture": 72, "corridor": 7, "window": None,
           "center_deg": None, "half_width_deg": 180.0,
           "worst_capture": 3545, "median_capture": 1915.5},
    6.7: {"capture": 64, "corridor": 5, "window": [95, 410],
          "center_deg": 252.5, "half_width_deg": 160.0,
          "worst_capture": 3588, "median_capture": 1682.5},
    6.75: {"capture": 59, "corridor": 5, "window": [105, 395],
           "center_deg": 250.0, "half_width_deg": 147.5,
           "worst_capture": 3576, "median_capture": 1543.0},
}
DIRECTIONS = 72
APPROACH_AXIS_DEG = 251.57
ONSET_BETWEEN = [6.65, 6.70]


def capture_fraction(mag):
    try:
        return PER_MAG[float(mag)]["capture"] / DIRECTIONS
    except (KeyError, TypeError, ValueError):
        raise ValueError(f"unmeasured mag={mag}") from None


def sea_onset124_status(prev="bcca06152086b418"):
    note = ("sea_onset124 onset6.65-6.70 capture72x4/64/59 monotone "
            "drag-guard-extended dev0.0 koirig0.0")
    r = gaia_receipt(note, prev,
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    counts = [PER_MAG[m]["capture"] for m in sorted(PER_MAG)]
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 138, "stage": 124,
            "pack120_close": "bcca06152086b418",
            "registry": "28 slots/22 pin:live Land26 Sea27 goldend28",
            "composite": "JuniorLandSea slot=None pin:probe-only "
                         "seal v2 3a7d61acd4394af6",
            "bench_close": "3963485ddbc838d0",
            "bench_close_256": "3963485ddbc838d02c15363a7220869efb629e"
                               "135567d447b5487868a8319df",
            "runs_new": 288, "approach_axis_deg": APPROACH_AXIS_DEG,
            "per_mag": {str(m): {**v, "capture_fraction":
                                     round(v["capture"] / DIRECTIONS, 4)}
                        for m, v in PER_MAG.items()},
            "capture_counts_ordered": counts,
            "capture_monotone_nonincreasing": all(
                counts[i] >= counts[i + 1] for i in range(len(counts) - 1)),
            "onset_between_mag": ONSET_BETWEEN,
            "first_failing_mag": 6.70,
            "drag_guard_extended": {"one_step_cases": 24,
                                    "one_step_max_dev": 0.0,
                                    "mixed600_max_dev": 0.0,
                                    "terminal3600_dev": 0.0,
                                    "terminal_speed": 7.880168,
                                    "divergence_present": False},
            "opp_separates_per_mag": True, "opp_separates_pooled": False,
            "versus_land": [484, 513.1583], "versus_sea": [561, 427.9377],
            "tournament": {"matches": 9, "wins_land": 9, "wins_sea": 0,
                           "coop_complete": 9},
            "kernel_parity_max_dev": 0.0,
            "physics_changed": False, "silent_default_change": False,
            "svd": False, "watts_measured": False,
            "receipt": r, "close": r["close"]}


def inference(prev="bcca06152086b418"):
    return sea_onset124_status(prev)
