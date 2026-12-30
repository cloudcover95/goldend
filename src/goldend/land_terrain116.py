# SPDX-License-Identifier: MIT
"""Stage116 (unpackaged): JuniorLand terrain operability sweep.

Grid amp {0,0.6,1.2,2.4,4.8,9.6} x wl {10,20,40,80}, versus land
lane start/zone/controller/score, 3600-tick cap, physics unchanged
(bench/landsea/land_terrain.py untouched). Measured
bench/results/land_terrain116.json close 1c591bc1a39e1eaa,
deterministic, koirig parity step_max_dev 0.0, receipts verify
24/24, watts_measured=false x86.

Baselines exact: flat 484/513.1583 (all wl), amp1.2/wl40
491/506.2482, sea 561/427.9377 unchanged. Operability trit
(+1 capture slip0 / 0 capture slip>0 / -1 no capture):
10 / 11 / 3 of 24. Capture tick monotone non-decreasing in amp at
every wl. Failures amp4.8/wl20, amp9.6/wl20, amp9.6/wl40: slip
3600/3600 saturated, rollback (min speed after tick60
-0.352/-1.102/-4.0), max grade encountered 0.302/0.603/0.706 vs
analytic sustained-stall grade 0.219147 (accel*mu_floor=2.1 m/s^2).
Negative: amp/wl ratio does NOT predict failure -- amp9.6/wl10
(ratio 0.96) captures 629 while amp4.8/wl20 (0.24) stalls; phase/
geometry along course + momentum carry decide, instantaneous
grade exceedance is not sufficient. Slip onset amp0.6/wl10
(185 ticks) before any capture loss >19 ticks. No physics/balance
change without Cloud word; candidate operability trit for L1
envelope placement only, not wired as routing default.
Registry28/22 Land26 Sea27 goldend28, composite slot=None
probe-only. Trit only, no SVD.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

# amp -> {wl: (capture_tick|None, score, slip_ticks, trit)}
CELLS = {
    0.0: {10: (484, 513.1583, 0, 1), 20: (484, 513.1583, 0, 1),
          40: (484, 513.1583, 0, 1), 80: (484, 513.1583, 0, 1)},
    0.6: {10: (503, 495.0964, 185, 0), 20: (493, 504.9523, 0, 1),
          40: (487, 510.3013, 0, 1), 80: (485, 512.1473, 0, 1)},
    1.2: {10: (522, 476.448, 451, 0), 20: (506, 491.2958, 152, 0),
          40: (491, 506.2482, 0, 1), 80: (485, 512.1725, 0, 1)},
    2.4: {10: (532, 465.5098, 506, 0), 20: (575, 422.7921, 495, 0),
          40: (499, 499.5873, 100, 0), 80: (486, 511.2719, 0, 1)},
    4.8: {10: (566, 431.8362, 561, 0), 20: (None, 0.0, 3600, -1),
          40: (539, 458.3189, 449, 0), 80: (487, 510.7215, 121, 0)},
    9.6: {10: (629, 369.2425, 627, 0), 20: (None, 0.0, 3600, -1),
          40: (None, 0.0, 3600, -1), 80: (497, 500.9715, 403, 0)},
}
FAILURES = {
    "amp4.8_wl20": {"max_grade": 0.301593, "min_speed_after60": -0.352108,
                    "stall_ticks": 643, "final_range_m": 63.5245},
    "amp9.6_wl20": {"max_grade": 0.603186, "min_speed_after60": -1.102282,
                    "stall_ticks": 215, "final_range_m": 63.1253},
    "amp9.6_wl40": {"max_grade": 0.706245, "min_speed_after60": -4.0,
                    "stall_ticks": 59, "final_range_m": 55.4595},
}
STALL_GRADE = 0.219147

def verdict():
    trits = [c[3] for row in CELLS.values() for c in row.values()]
    mono = {}
    for wl in (10, 20, 40, 80):
        caps = [CELLS[a][wl][0] or 3601 for a in sorted(CELLS)]
        mono[wl] = all(caps[i] <= caps[i + 1] for i in range(5))
    return {
        "trit_counts": {"+1": trits.count(1), "0": trits.count(0),
                        "-1": trits.count(-1)},
        "capture_monotone_in_amp": mono,
        "failures_exceed_stall_grade": all(
            f["max_grade"] > STALL_GRADE for f in FAILURES.values()),
        "failures_roll_back": all(
            f["min_speed_after60"] < 0 for f in FAILURES.values()),
        "amp_wl_ratio_predicts_failure": False,
        "ratio_counterexample": "amp9.6/wl10 ratio0.96 captures629 vs "
                                "amp4.8/wl20 ratio0.24 stalls",
        "physics_changed": False,
        "silent_default_change": False,
    }

def land_terrain116_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 74,
            "stage": 116, "pack116": "stage_unpackaged",
            "domain": "JuniorLand Touring slot26 pin:live",
            "cells": {f"amp{a}_wl{w}": {"capture_tick": c[0],
                      "score": c[1], "slip_ticks": c[2],
                      "operability_trit": c[3]}
                      for a, row in CELLS.items() for w, c in row.items()},
            "failures": {k: dict(v) for k, v in FAILURES.items()},
            "analytic_stall_grade_mu_floor": STALL_GRADE,
            "baselines": {"flat": [484, 513.1583],
                          "terrain_amp1.2_wl40": [491, 506.2482],
                          "sea": [561, 427.9377]},
            "verdict": verdict(),
            "close": "1c591bc1a39e1eaa",
            "close_256": "1c591bc1a39e1eaa04198f538003016b0ff7e98c"
                         "3344e6d5b092e9ff7629adce",
            "label": "deterministic analytic heightfield sim; "
                     "synthetic; trit only; no SVD",
            "watts_measured": False}

def inference(prev="0" * 16):
    s = land_terrain116_status()
    note = ("land_terrain116 24cells trit10/11/3 monotone-amp "
            "fail4.8/20,9.6/20,9.6/40 stall-grade0.219147 "
            "amp/wl-ratio falsified flat484/513.1583")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
