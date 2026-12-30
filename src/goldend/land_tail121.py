# SPDX-License-Identifier: MIT
"""Stage121 (unpackaged): JuniorLand phase-tail analysis.

Guard v4 pre: pack120 close bcca06152086b418 DRIVE_VERIFIED landed;
pack build only via pack-chain token, this lane staged unpackaged.
No email/commits/pushes. Trit only, no SVD. Goldend
goldend-osai-omega/1 rate0.05 loopback127.0.0.1 flags
mint/socket/fetch/model_pull/ue5_launch/ml_kem=false,
registry28/22 pin:live Land26/Sea27/goldend28, composite slot=None
probe-only, gate-320 held, GOPS wall base-243, JEPA SIGReg,
watts_measured=false x86. Physics/balance unchanged.

Measured 2026-12-30 (bench/land_tail121_bench.py,
bench/results/land_tail121.json close d677c6f13e914711, derived from
stored land_phase119 384 runs + 2 live spot reruns exact: 9.6/20
sole capture tick1048 phase(1,0), 4.8/80 worst tick560 phase(0,3);
koirig parity step_max_dev 0.0; versus land 484/513.1583 sea
561/427.9377; tournament coop 9/9):

- Tail trit (pre-registered convention: +1 iff fraction==1 AND
  worst <= 1.25*flat484 = 605 ticks; -1 iff fraction 0; else 0)
  agrees with the 119 fraction trit on 24/24 cells. No frac==1 cell
  exceeds 1.25x flat (max 4.8/80 worst560 = 1.157x).
- Within-cell phase tail is bounded: worst/median <= 1.2574 on all
  24 cells (max at 9.6/80). The 119 tail concern (tick1048) is not a
  within-cell outlier -- it is the ONLY capture of a 1/16 cell, so
  median == worst == 1048 (2.1653x flat); slow captures concentrate
  in low-fraction cells already trit 0 by fraction.
- Sensitivity: tail-vs-fraction disagreements by bound = 4 at
  1.10x flat (0.6/10, 1.2/20, 2.4/40, 4.8/80), 0 at 1.25/1.50/2.00x.
  A tail trit only adds discrimination under a bound stricter than
  any measured frac==1 worst (1.157x) -- i.e. it is a policy knob,
  not a measured discriminator on this grid.
- Verdict: do NOT adopt a separate tail trit. Envelope reporting =
  capture fraction + median + worst (119 recommendation implemented
  as reporting). Fraction trit stays the L1 envelope metric,
  candidate only, not silent routing default; no physics change
  without Cloud word.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

FLAT_TICK = 484
TAIL_BOUND = 1.25  # convention: worst <= 1.25*flat for tail +1

# (amp, wl) -> (capture_phases/16, median_tick, worst_tick) from
# land_phase119 stored runs; median/worst over capturing phases only.
TAIL = {
    (0.0, 10): (16, 484.0, 484), (0.0, 20): (16, 484.0, 484),
    (0.0, 40): (16, 484.0, 484), (0.0, 80): (16, 484.0, 484),
    (0.6, 10): (16, 498.0, 533), (0.6, 20): (16, 488.0, 503),
    (0.6, 40): (16, 486.0, 492), (0.6, 80): (16, 485.0, 488),
    (1.2, 10): (12, 521.0, 555), (1.2, 20): (16, 496.0, 545),
    (1.2, 40): (16, 487.5, 504), (1.2, 80): (16, 486.0, 493),
    (2.4, 10): (10, 542.5, 594), (2.4, 20): (14, 527.5, 575),
    (2.4, 40): (16, 491.5, 550), (2.4, 80): (16, 488.5, 505),
    (4.8, 10): (5, 591, 616), (4.8, 20): (8, 541.0, 604),
    (4.8, 40): (13, 511, 558), (4.8, 80): (16, 493.5, 560),
    (9.6, 10): (2, 608.5, 629), (9.6, 20): (1, 1048, 1048),
    (9.6, 40): (1, 541, 541), (9.6, 80): (13, 509, 640),
}
PHASES_PER_CELL = 16
DISAGREE_BY_BOUND = {"1.1": 4, "1.25": 0, "1.5": 0, "2.0": 0}


def tail_trit(capture_phases, worst, bound=TAIL_BOUND, phases=PHASES_PER_CELL):
    """+1 all phases capture and worst within bound*flat, 0 some,
    -1 none. Bound is a policy convention, not a measurement."""
    if not isinstance(capture_phases, int) or not isinstance(phases, int):
        raise ValueError("int phase counts required")
    if phases <= 0 or not 0 <= capture_phases <= phases:
        raise ValueError("0 <= capture_phases <= phases required")
    if capture_phases == 0:
        return -1
    if capture_phases == phases and worst is not None \
            and worst <= bound * FLAT_TICK:
        return 1
    return 0


def cell_tail(amp, wl):
    try:
        n, med, worst = TAIL[(float(amp), int(wl))]
    except (KeyError, TypeError, ValueError):
        raise ValueError(f"unmeasured cell amp={amp} wl={wl}") from None
    return {"capture_phases": n, "capture_fraction": n / PHASES_PER_CELL,
            "median_capture": med, "worst_capture": worst,
            "worst_over_flat": round(worst / FLAT_TICK, 4),
            "tail_trit": tail_trit(n, worst)}


def land_tail121_status(prev="bcca06152086b418"):
    note = ("land_tail121 tail-trit==fraction-trit 24/24 @1.25xflat "
            "worst/median<=1.2574 1048=sole-capture1/16 adopt-reporting "
            "not-new-trit koirig0.0")
    r = gaia_receipt(note, prev,
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    agree = sum(1 for (a, w), (n, m, wo) in
                zip(TAIL.keys(), TAIL.values())
                if tail_trit(n, wo) == (1 if n == 16 else (0 if n else -1)))
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 136, "stage": 121,
            "pack120_close": "bcca06152086b418",
            "registry": "28 slots/22 pin:live Land26 Sea27 goldend28",
            "composite": "JuniorLandSea slot=None pin:probe-only",
            "bench_close": "d677c6f13e914711",
            "source_close": "7c87b46e37ecd5a5",
            "cells": len(TAIL), "tail_fraction_agree_cells": agree,
            "disagreements_by_bound": dict(DISAGREE_BY_BOUND),
            "max_worst_over_median": 1.2574,
            "max_frac1_worst_over_flat": 1.157,
            "worst_cell": {"amp": 9.6, "wl": 20, "tick": 1048,
                           "worst_over_flat": 2.1653,
                           "capture_phases": 1},
            "tail_trit_adopted": False,
            "envelope_reporting": ["capture_fraction", "median_capture",
                                   "worst_capture"],
            "versus_land": [484, 513.1583], "versus_sea": [561, 427.9377],
            "tournament_coop": [9, 9], "koirig_step_max_dev": 0.0,
            "physics_changed": False, "silent_default_change": False,
            "svd": False, "watts_measured": False,
            "receipt": r, "close": r["close"]}


def inference(prev="bcca06152086b418"):
    return land_tail121_status(prev)
