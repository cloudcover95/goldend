# SPDX-License-Identifier: MIT
"""Stage116 correction: Suite B WAS M4-measured arm64.

New RTF JH_dualpairtym4testdatav000-911f1753.rtf 147746B sha256
911f17535192170a12bc3345c931a1ad4cc417c3afed12ad3d0fbb5fb0d297b3 vs
prior 119207B a4b4f14c4ae7dfd981c30d8d74b7153586ba682985903253c29157
17ad878f2c: report body identical; new appends raw M4 terminal
transcript (m4_bench_suite patch/interrupts, ghostty runner,
selftest/plugged/battery/compare/clean, memsys_fetch_sandbox receipt
JSON) + font table. No new numeric values beyond prior report, BUT
prior dual_parity116 slice mislabelled RTF scripts unrun / no new M4
measurements -- corrected here: Suite B was M4-measured arm64:
dual_parity_topk8 22.75us vs L0 1576.25us = 69.29x in-process Python
L0 (not standalone Tanimoto executable), signed_topk8 30.54us,
scanned5445 skipped0 tau1/4, proofs exact top idx42 ratio45/45
polarity flips, fetch Land2048 active1990/9450 cull78.94% kept6
vault18, Sea768 active735 cull92.22% kept4 vault20, prefix
6b356b458e1c4ef3, loop guard stop true, close
d36f4d379582e48f6749b2510b9dbd354b0f03c51737c626854c3d4ea98f2d45,
watts false. Phoenix x86 dual_parity116 quality verdict stands
(P@8 tan0.5115<legacy0.5154<sym0.5346): Tanimoto parallel lane, not
default; gate-320 held. Bench m4_dual_receipt116 close
b72b1c74eed3f9ab (arithmetic re-derived exact). Registry28/22
Land26 Sea27 goldend28, rate0.05 loopback flags false, trit-only
no SVD. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
 "label": "cloud_measured_m4_arm64_not_phoenix; correction_of_dual_parity116_label",
 "rtf_new_bytes": 147746,
 "rtf_new_sha256": "911f17535192170a12bc3345c931a1ad4cc417c3afed12ad3d0fbb5fb0d297b3",
 "rtf_prior_bytes": 119207,
 "rtf_prior_sha256": "a4b4f14c4ae7dfd981c30d8d74b7153586ba682985903253c2915717ad878f2c",
 "report_body_identical": True,
 "new_numeric_values_beyond_prior_report": False,
 "dual_parity_topk8_us": 22.75, "l0_us": 1576.25, "speedup_x": 69.29,
 "l0_kind": "in_process_python_L0_not_standalone_tanimoto_executable",
 "signed_topk8_us": 30.54, "scanned": 5445, "skipped": 0, "tau": "1/4",
 "proofs": {"exact_top_idx": 42, "ratio": "45/45",
            "polarity_flips_exact": True},
 "fetch": {"land": {"budget": 2048, "active_tokens": 1990,
                    "total_tokens": 9450, "cull_pct": 78.94,
                    "kept": 6, "vaulted": 18},
           "sea": {"budget": 768, "active_tokens": 735,
                   "total_tokens": 9450, "cull_pct": 92.22,
                   "kept": 4, "vaulted": 20}},
 "receipt_prefix": "6b356b458e1c4ef3", "loop_guard_stop": True,
 "suite_b_close_256": "d36f4d379582e48f6749b2510b9dbd354b0f03c51737c626854c3d4ea98f2d45",
 "m4_wall_measured": True, "gate_adopted": -320,
 "close": "b72b1c74eed3f9ab",
 "close_256": "b72b1c74eed3f9ab4676903f71d50ff0bb33d759bd1082c52df6713e7077a244"}

def verdict():
    return {"prior_unrun_label_corrected": True,
            "suite_b_m4_measured_arm64": True,
            "speedup_vs_in_process_python_l0_only": True,
            "tanimoto_parallel_lane_not_default": True,
            "gate_320_kept": MEASURED["gate_adopted"] == -320,
            "silent_default_change": False}

def m4_dual_receipt116_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 83,
            "stage": 116, "pack116": "stage_unpackaged",
            "domain": "correction Suite B M4 arm64 dual_parity_topk8 "
                      "22.75us 69.29x in-process Python L0 signed30.54us "
                      "fetch cull land78.94 sea92.22 gate-320 held",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"], "close_256": MEASURED["close_256"],
            "label": "cloud-measured M4 arm64 receipt; phoenix x86 "
                     "quality verdict stands; trit only; no SVD",
            "watts_measured": False}

def inference(prev="0" * 16):
    s = m4_dual_receipt116_status()
    note = "m4_dual_receipt116 correction SuiteB M4 22.75us 69.29x gate-320"
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
