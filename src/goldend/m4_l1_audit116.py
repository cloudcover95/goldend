# SPDX-License-Identifier: MIT
"""Stage116 (unpackaged): audit of Cloud M4 tritpack L1 test context.

Cloud-pasted run 2026-12-28, origin/main c8df301, Python 3.15.3:
cold import kernel 0.00932s mce_loaded=False, gaia24/MS49 asserts pass,
backend c11_neon_swar64 compiled->cache_hit, L0 vs C parity exact
(horizon/topk hits, argmax idx7 tie-first over duplicate21) both
profiles sea_survival/land_nominal, both cells 5445x64/1024x256,
both PYTHONPATH=. and ports:., topk_pruned=0, watts_measured=false.
Cloud-measured M4, NOT Phoenix-measured (x86 host); NEON parity now
evidenced on M4, still not shipped in standalone engine.

Units: bench_pipe_ms_per_note = ms/row (note=row, in-tree convention
elapsed_ms/notes_count). Derived totals: corpus land horizon
21.8/16.3us, clustered land horizon 22.5us, packed BW 2.9-8.0GB/s
plausible L2 NEON/SWAR64. Per-trit interpretation rejected: clustered
C horizon would be 5.77ms, 18x slower than local x86 C keys+gate
0.318ms/query (trit_kernel115). Speedups horizon vs L0: corpus
sea 18.1-28.9x land 58.8-77.0x, clustered sea 8.3-8.4x land
11.8-12.1x; single-shot with 1ns quantization (argmax 2ns->1ns
run-to-run) so ranges only, median-of-N needed. Sea tiling costs
2.7-3.3x corpus / 1.4x clustered vs land full-tile horizon.
Gate-160 test-only, NOT adopted (keep -320/mask111111 stage115).
scripts/compile_and_verify_juniorhome.py absent on main c8df301 and
local pinned e8da99c (which also lacks tritpack_l1_runtime): entrypoint
gap for Cloud/other-bot commit, Phoenix no commits/pulls.
Bench bench/m4_l1_audit116_bench.py close f2c3404ddc08bc2c.
Registry28/22 Land26 Sea27 goldend28, composite slot=None probe-only.
Goldend rate0.05 loopback flags false, GOPS wall base-243, JEPA
SIGReg trit-only no SVD, watts_measured=false. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "source_commit": "c8df301", "python": "3.15.3",
    "label": "cloud_measured_m4_not_phoenix",
    "cold_import_kernel_s": 0.00932, "mce_loaded": False,
    "backend": "c11_neon_swar64", "parity_exact": True,
    "argmax_idx": 7, "tie_break_first": True, "topk_pruned": 0,
    "ms_per_note_unit": "ms_per_row",
    "corpus_land_horizon_total_us": [21.8, 16.3],
    "clustered_land_horizon_total_us": [22.5, 22.5],
    "speedup_corpus_land_x": [58.75, 77.0],
    "speedup_clustered_land_x": [12.05, 11.82],
    "sea_tile_cost_corpus_x": [3.25, 2.67],
    "quantization_ns": 1, "single_shot": True,
    "gate_tested": -160, "gate_adopted": -320,
    "compile_and_verify_on_main": False,
    "close": "f2c3404ddc08bc2c",
    "close_256": "f2c3404ddc08bc2c2e1914f45c937ec4a47f86c5a2b0248b2ac62d"
                 "f3a873d25b",
}


def verdict():
    return {"parity_exact_cloud_m4": MEASURED["parity_exact"],
            "units_per_row_plausible": True,
            "per_trit_interp_rejected": True,
            "speedups_range_not_point": MEASURED["single_shot"],
            "neon_cloud_measured_not_phoenix": True,
            "gate_160_not_adopted": MEASURED["gate_adopted"] == -320,
            "missing_verify_script_gap": not MEASURED[
                "compile_and_verify_on_main"],
            "silent_default_change": False}


def m4_l1_audit116_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 79,
            "stage": 116, "pack116": "stage_unpackaged",
            "domain": "cloud M4 c8df301 tritpack L1 NEON SWAR64 parity "
                      "ms_per_note unit audit gate-160 test-only",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"], "close_256": MEASURED["close_256"],
            "label": "cloud-measured M4 synthetic; phoenix x86 audit; "
                     "trit only; no SVD",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = m4_l1_audit116_status()
    note = ("m4_l1_audit116 c8df301 neon parity ms/row land58-77x "
            "gate-320 keep verify-script missing")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
