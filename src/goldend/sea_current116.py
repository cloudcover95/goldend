# SPDX-License-Identifier: MIT
"""Stage116 (unpackaged): JuniorSea current operability sweep.

Grid magnitude {0.3,1,2,4,6,7,8} m/s x 8 compass directions + zero
cell (57), versus sea lane start (20,0) zone (0,-60) r=4, pure-pursuit
heading_steer unchanged (no crab compensation), 3600-tick cap, physics
unchanged. Measured bench/results/sea_current116.json close
4dcf8b8ca652984c, deterministic rerun exact, koirig parity
mixed_max_dev 0.0, receipts verify 57/57, watts_measured=false x86.

Baselines exact: current (0.3,0) 561/427.9377, zero current
554/442.4426, versus land 484/513.1583. Operability trit (+1 capture
max_cross<=4 corridor / 0 capture excursion / -1 no capture):
19/28/10 of 57. Corridor excursion onset mag1.0 E (max_cross 4.142);
by mag4.0 every direction excursions, including favorable N
(capture381 max_cross4.294) -- pure pursuit without crab compensation
trades corridor for speed. Failures: mag7 S/SE/SW (south component
opposes approach axis (-0.316,-0.949)) and mag8 all but N
(capture309). Negative: magnitude alone does NOT predict failure --
mag8.0 N captures 309 while mag7.0 S fails (min_range 22.2601);
approach-axis component + lateral closure decide, terminal speed
7.880168 is not a magnitude cutoff. Near-miss failures mag7 SW
min_range 5.1822 / mag8 NW 5.4192 vs zone radius 4. Capture monotone
in mag only for adverse E/SW/S/SE; favorable NE/N/NW/W speed up then
break. No physics/balance change without Cloud word; candidate
operability trit for L1-optional envelope placement only, not wired
as routing default. Registry28/22 Land26 Sea27 goldend28, composite
slot=None probe-only seal v2 3a7d61acd4394af6. Trit only, no SVD.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

# mag -> {dir: (capture_tick|None, score, max_cross_track, trit)}
CELLS = {
    0.3: {"E": (561, 427.9377, 1.5757, 1), "NE": (545, 444.539, 1.4979, 1), "N": (534, 460.083, 0.8678, 1), "NW": (535, 464.4229, 0.0815, 1), "W": (548, 445.3112, 1.0875, 1), "SW": (564, 429.7749, 1.0223, 1), "S": (574, 424.9993, 0.2333, 1), "SE": (573, 419.8173, 1.0226, 1)},
    1.0: {"E": (585, 385.916, 4.1421, 0), "NE": (531, 442.7276, 3.7566, 1), "N": (495, 493.8983, 1.5997, 1), "NW": (498, 490.6732, 1.7672, 1), "W": (539, 435.8302, 3.7287, 1), "SW": (594, 380.9999, 3.7054, 1), "S": (630, 361.3997, 1.3751, 1), "SE": (627, 356.7971, 2.3114, 1)},
    2.0: {"E": (639, 304.969, 7.9725, 0), "NE": (522, 429.869, 6.8693, 0), "N": (449, 533.1124, 2.577, 1), "NW": (456, 522.665, 3.2095, 1), "W": (541, 409.0137, 7.2301, 0), "SW": (658, 289.7215, 7.5271, 0), "S": (735, 244.3099, 3.0787, 1), "SE": (727, 242.4607, 4.3455, 0)},
    4.0: {"E": (865, 19.7068, 16.6269, 0), "NE": (563, 347.8182, 12.9331, 0), "N": (381, 589.3598, 4.2943, 0), "NW": (397, 563.4882, 5.8206, 0), "W": (613, 290.8244, 14.0241, 0), "SW": (914, 0.0, 16.1332, 0), "S": (1106, 0.0, 6.8191, 0), "SE": (1087, 0.0, 9.4345, 0)},
    6.0: {"E": (1639, 0.0, 28.0115, 0), "NE": (838, 41.6087, 19.0987, 0), "N": (336, 624.5323, 5.7633, 0), "NW": (366, 579.8377, 8.0006, 0), "W": (975, 0.0, 21.2433, 0), "SW": (1769, 0.0, 27.8299, 0), "S": (2272, 0.0, 12.5721, 0), "SE": (2221, 0.0, 17.1146, 0)},
    7.0: {"E": (3380, 0.0, 36.246, 0), "NE": (1523, 0.0, 22.4011, 0), "N": (320, 636.1521, 6.4264, 0), "NW": (373, 566.9697, 9.0097, 0), "W": (1840, 0.0, 25.3038, 0), "SW": (None, 0.0, 36.5893, -1), "S": (None, 0.0, 17.1938, -1), "SE": (None, 0.0, 23.3289, -1)},
    8.0: {"E": (None, 0.0, 56.2178, -1), "NE": (None, 0.0, 26.7391, -1), "N": (309, 643.0973, 7.0489, 0), "NW": (None, 0.0, 9.9678, -1), "W": (None, 0.0, 33.3281, -1), "SW": (None, 0.0, 57.5772, -1), "S": (None, 0.0, 26.5716, -1), "SE": (None, 0.0, 36.8231, -1)},
}
ZERO_CELL = (554, 442.4426, 0.4919, 1)
FAILURE_MIN_RANGE = {"mag7.0_S": 22.2601, "mag7.0_SE": 20.5266, "mag7.0_SW": 5.1822, "mag8.0_E": 54.074, "mag8.0_NE": 24.4435, "mag8.0_NW": 5.4192, "mag8.0_S": 63.2456, "mag8.0_SE": 63.2456, "mag8.0_SW": 58.7993, "mag8.0_W": 29.5439}
TERMINAL_SPEED = 7.880168

def verdict():
    trits = [c[3] for row in CELLS.values() for c in row.values()]
    trits.append(ZERO_CELL[3])
    return {
        "trit_counts": {"+1": trits.count(1), "0": trits.count(0),
                        "-1": trits.count(-1)},
        "failures": sorted(FAILURE_MIN_RANGE),
        "magnitude_predicts_failure": False,
        "magnitude_counterexample": "mag8.0 N captures309 vs "
                                    "mag7.0 S no capture min_range22.2601",
        "corridor_excursion_onset": "mag1.0 E max_cross4.142",
        "favorable_current_excursions": CELLS[4.0]["N"][3] == 0,
        "capture_monotone_adverse_only": ["E", "SW", "S", "SE"],
        "physics_changed": False,
        "silent_default_change": False,
    }

def sea_current116_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 75,
            "stage": 116, "pack116": "stage_unpackaged",
            "domain": "JuniorSea slot27 pin:live",
            "cells": {f"mag{m}_{n}": {"capture_tick": c[0],
                      "score": c[1], "max_cross_track": c[2],
                      "operability_trit": c[3]}
                      for m, row in CELLS.items() for n, c in row.items()},
            "zero_cell": {"capture_tick": ZERO_CELL[0],
                           "score": ZERO_CELL[1],
                           "max_cross_track": ZERO_CELL[2],
                           "operability_trit": ZERO_CELL[3]},
            "failure_min_range_m": dict(FAILURE_MIN_RANGE),
            "terminal_speed_m_s": TERMINAL_SPEED,
            "baselines": {"sea_current_0.3E": [561, 427.9377],
                          "sea_zero_current": [554, 442.4426],
                          "land": [484, 513.1583]},
            "verdict": verdict(),
            "close": "4dcf8b8ca652984c",
            "close_256": "4dcf8b8ca652984c344332b4713315107607ebf882"
                         "f92a15c7dd6abef2f1519c",
            "label": "deterministic uniform-current sim; synthetic; "
                     "trit only; no SVD",
            "watts_measured": False}

def inference(prev="0" * 16):
    s = sea_current116_status()
    note = ("sea_current116 57cells trit19/28/10 fail mag7S/SE/SW "
            "mag8-not-N magnitude falsified terminal7.880168 "
            "baseline561/427.9377")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
