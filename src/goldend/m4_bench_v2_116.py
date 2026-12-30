# SPDX-License-Identifier: MIT
"""Stage116: Cloud M4 bench v2 codified + zero-dict raw API slice.

Cloud-measured M4 (worktree 5c93869, real corpus 5445x64 z0.3153,
25 interleaved rounds plugged/battery + selftest), NOT Phoenix:
raw_gate 17.38-17.67us 77.6-81.7x L0 (CV0.7%), dicts_horizon
185.5-261.5us = 10.6-14.8x raw, topk ~20us, argmax 13.6us,
hits -320 1026.83 (18.86% rows) / -160 248.67 (4.57%), pruned144.54,
clustered1024x256 raw 19.8-20.1us 14.7x, packer131k base243 26215B
bitcos22902 block_adaptive22851B 1.3947bpw -30.26% vs I2_S
(block only -0.223% vs bitcos here, -12.83% vs base243),
cold import2.2-2.3ms cache_bind13.7-13.9ms RSS23.7-23.9MiB,
sustained60s plugged331.8M rows/s 21.235GOPS throttle1.0585,
battery335.9M 21.495GOPS 0.9886 (battery/plugged1.0122, no throttle,
AC=battery), watts_measured=false. Closes selftest719c2044...
plugged a642f56d... battery8d1b046d...

Derived: dict materialization = 90.6-93.2% of dict-horizon time ->
dominant cost is Python dict per hit (~1027 hits), not kernel.
Gate-320 hit flood 4.13x vs -160 is materialization cost; keep -320
canonical (stage115), fix via zero-dict, no silent gate flip.
Implemented: engine scan_raw/argmax_raw caller-owned array('i')
buffers, buffer reuse, parity exact vs dict scan (bench
m4_bench_v2_116 close1e44a9278befac1f). Phoenix x86 synthetic:
raw~=dict (1.002x) because Python planes() dominates both; zero-dict
payoff is at C11 boundary where kernel is 17us. M4 re-measure next.
Registry28/22 Land26 Sea27 goldend28. Goldend rate0.05 loopback
flags false, trit-only no SVD. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
 "label": "cloud_measured_m4_not_phoenix", "worktree": "5c93869",
 "rows": 5445, "dim": 64, "z_mean": 0.3153,
 "raw_gate_us": [17.67, 17.46, 17.38], "raw_vs_l0_x": [81.71, 77.84, 77.64],
 "dicts_horizon_us": [261.5, 185.8, 185.5], "dict_cost_x": [14.8, 10.64, 10.68],
 "dict_share": [0.9324, 0.906, 0.9064],
 "topk_us": [21.9, 21.0, 19.7], "argmax_us": [10.1, 13.7, 13.6],
 "hits_m320": 1026.83, "hits_m160": 248.67, "pruned": 144.54,
 "hits_m320_frac": 0.1886, "gate_flood_ratio": 4.129, "gate_adopted": -320,
 "clustered_raw_us": [20.1, 19.8, 19.9],
 "packer_B": {"base243": 26215, "bitcos": 22902, "block": 22851},
 "block_bpw": 1.3947, "saved_vs_i2s_pct": 30.26,
 "cold_import_ms": [2.318, 2.316, 2.212], "rss_mib": [23.73, 23.89, 23.8],
 "sustained_gops": {"plugged": 21.235, "battery": 21.495},
 "battery_over_plugged": 1.0122, "throttle_observed": False,
 "zero_dict_api": "scan_raw/argmax_raw array buffers parity exact",
 "close": "1e44a9278befac1f",
 "close_256": "1e44a9278befac1fccad56a94147cb82a91724dbfe6b09bf159172ef1fd9fc81",
 "cloud_closes": {"selftest": "719c2044", "plugged": "a642f56d",
                  "battery": "8d1b046d"}}

def verdict():
    return {"cloud_measured_m4_labelled": True, "dict_dominant": True,
            "zero_dict_implemented": True, "gate_320_kept": MEASURED["gate_adopted"] == -320,
            "ac_equals_battery_no_throttle": not MEASURED["throttle_observed"],
            "silent_default_change": False}

def m4_bench_v2_116_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 83,
            "stage": 116, "pack116": "stage_unpackaged",
            "domain": "cloud M4 bench v2 real corpus raw17.4us dict90%+ "
                      "zero-dict scan_raw gate-320 sustained21.2-21.5GOPS",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"], "close_256": MEASURED["close_256"],
            "label": "cloud-measured M4 real corpus; phoenix x86 raw parity; "
                     "trit only; no SVD", "watts_measured": False}

def inference(prev="0" * 16):
    s = m4_bench_v2_116_status()
    note = "m4_bench_v2_116 raw17.4us dict90pct zero-dict gate-320 21.5GOPS battery=ac"
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
