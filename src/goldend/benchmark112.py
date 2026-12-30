# SPDX-License-Identifier: MIT
"""Pack112 benchmark reconciliation: Cloud external claims vs local measured.
External JuniorHome-live 64/64, NEON, golden 139/139, bundle stats are
labelled external/unmeasured unless reproduced on this x86 host.
Local: make gate 40 commands rc0 13.135s after pin_registry 25->28 fix,
phase checks 4/4 python3, suite 26 modules/452 files/453 packaged,
goldend 299/299, alignment+freshness rc0, watts_measured=false."""
from .core import PROTOCOL, RATE, BIND, FLAGS
CLAIMS = {
 "gate_64_of_64_11s": {"external": "64/64 PASS 11s JuniorHome-live",
   "local": "40 gate commands rc0 13.135s; 64-count not reproduced",
   "verdict": "external_unmeasured"},
 "engines_12_runtimes_6": {"external": "12 rails/6 dispatches",
   "local": "kernel/engines 7 py + kernel/runtimes 10 py (incl init/index/orchestrator/linux_probe)",
   "verdict": "count_divergence"},
 "phase_checks_4": {"external": "stock/runtime/session/train",
   "local": "4/4 PASS python3 -m; Makefile python absent rc127",
   "verdict": "reproduced_with_python3"},
 "golden_42_139": {"external": "42 JuniorOSai golden files 139/139",
   "local": "no such golden set found in local tree",
   "verdict": "external_unmeasured"},
 "trit_mcp_timing": {"external": "0.0015ms N=1024, 0.0994ms warm stdio search",
   "local": "x86 C11 t0_1024 0.0599ms, n131072 7.6552ms 4.38GOPS, mcpd SKIPPED_NO_SQLITE3_H stdio null",
   "verdict": "external_unmeasured_neon"},
 "arch_bench_close": {"external": "close b9ac8a911512f178 6/6",
   "local": "bench_juniorhome_architecture close 1142f790f7518e32 total 3629.47ms",
   "verdict": "local_close_differs_timing"},
 "suite_bundle": {"external": "23 modules 401 files 2477998B 291 sprawl close28644485c2f93a02 tar402 588847B sha3a3f1b38",
   "local": "26 modules 452 files 2931257B 312 sprawl close bf7f34052c08fa28 tar453 679507B sha ac246e23",
   "verdict": "superseded_local_registry28"},
 "flagstaff_close": {"external": "57e218cd7c9d4604 prev6bcc5991f8dd432f",
   "local": "alignment rc0 ecosystem62, freshness rc0 registry28 swarm tip ca08d2dbf5752daf",
   "verdict": "external_chain_not_local"},
}
def reconcile():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND, "flags": dict(FLAGS),
      "watts_measured": False, "host_arch": "x86_64", "claims": CLAIMS,
      "local_gate_rc": 0, "local_gate_s": 13.135, "goldend_tests": "299/299",
      "registry": "28/22 Land26 Sea27 goldend28"}
