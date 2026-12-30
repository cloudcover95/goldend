# SPDX-License-Identifier: MIT
"""Stage117 (unpackaged): zero-dict raw-buffer horizon harness.

Pack116 close 7c617788277c4253 guard v4 DRIVE_VERIFIED landed;
pack117 build only via pack-chain token, this lane stages only.
Gap: engine scan_raw drops per-hit dicts but rebuilds planes(r) per
row per query. bench/m4_raw_horizon117_bench.py binds rows once to
(pos,neg,energy) masks, scans caller-owned array('i') buffers, single
file stdlib-only so Cloud can rerun it verbatim on M4 against the
pack116 baselines (raw_gate 17.38-17.67us C, dicts_horizon
185.5-261.5us, dict share 90.6-93.2%).
Phoenix x86 measured (real corpus5445x64 z0.3231, 32 stride-17
queries, 25 rounds): parity exact vs inline dict horizon AND engine
scan_raw/argmax_raw at gate-320/-160, argmax exact; hits/query mean
1517.28 @-320 / 198.31 @-160 (query set differs from M4's 1026.83 --
not comparable, labelled); energy-bound prune pruned_mean=0 at -320
(bound ~+473 at eq/er~43: prune vacuous at canonical gate, full scan
5445 rows, zero-FN still exact). Timing x86 Python-vs-Python:
prebound_raw 3913.0us vs dict_horizon 38028.1us = 9.72x, argmax
2645.7us. Verdict: prebound removes dict materialization + planes
rebuild; Python loop floor remains ~220x the C raw_gate, so C11 L1
stays the kernel path and this harness closes the M4 Python-floor
number, not the kernel gap. Gate-320 held, -160 test-only, no silent
default. Bench close 596a8331ba1dd081 rc0. Goldend rate0.05 loopback
flags false, GOPS wall base-243, JEPA SIGReg trit-only no SVD,
watts_measured=false x86. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "pack116_close": "7c617788277c4253",
    "rows": 5445, "dim": 64, "z_mean": 0.3231, "label": "real_corpus",
    "host": "x86_64 Linux py3.12.3", "queries_parity": 32, "rounds": 25,
    "parity": {"dict_exact": True, "engine_exact": True,
               "argmax_exact": True},
    "hits_mean": {"-320": 1517.28, "-160": 198.31},
    "hits_note": "stride-17 first32 queries; M4 1026.83 different set",
    "pruned_mean_gate320": 0.0, "prune_vacuous_at_gate320": True,
    "timing_us_x86_python": {"dict_horizon": 38028.1,
                             "prebound_raw": 3913.0,
                             "prebound_argmax": 2645.7,
                             "prebound_vs_dict_x": 9.72},
    "m4_baseline_cloud_measured": {"raw_gate_us": [17.38, 17.67],
                                   "dicts_horizon_us": [185.5, 261.5]},
    "python_floor_vs_c_raw_gate_x_approx": 220,
    "gate_adopted": -320, "gate_test_only": -160,
    "close": "596a8331ba1dd081",
    "close_256": "596a8331ba1dd0810190566e4dab2b8b82ebc302fc4a92678856"
                 "f7420c2173ef",
}

def verdict():
    return {"parity_exact": all(MEASURED["parity"].values()),
            "dict_and_planes_rebuild_removed": True,
            "python_floor_not_kernel": True,
            "c11_l1_remains_kernel_path": True,
            "gate_320_kept": MEASURED["gate_adopted"] == -320,
            "m4_rerun_pending_cloud": True,
            "silent_default_change": False}

def m4_raw_horizon117_status(prev="7c617788277c4253"):
    note = (f"m4_raw_horizon117 rows{MEASURED['rows']} parity exact "
            f"prebound3913us dict38028us 9.72x x86 python floor "
            f"gate-320 held m4 rerun pending")
    r = gaia_receipt(note, prev,
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"module": "m4_raw_horizon117", "measured": MEASURED,
            "verdict": verdict(), "protocol": PROTOCOL, "rate": RATE,
            "bind": BIND, "flags": dict(FLAGS), "receipt": r,
            "watts_measured": False}
