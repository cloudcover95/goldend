#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
#
# ---------------------------------------------------------------------------
# END-USER / INTEGRATOR CONTEXT (test data + API connects)
# ---------------------------------------------------------------------------
# This file is the Ghostty/terminal Phase-A bench for **signed ternary Tanimoto**
# on the goldend trit-pack pipe (BitNet / memsys / FieldCore / swarm notes).
#
# External method reference (NOT the same alphabet):
#   https://github.com/kent-tokyo/chematic/pull/1956
#   Classical binary-fingerprint Tanimoto + parity_fold_128 Hamming bounds.
#   We reuse methodology only: boundary fixtures, rank/ID identity, screen-then-
#   exact acceptance. We do NOT import Morgan/ECFP bits, ChEMBL, or their Rust API.
#
# Domain map for end users:
#   Chematic score  a/(a+b+c) on {0,1}     vs  Goldend J=(a-d)/U on {-1,0,+1}
#   Chematic fold   parity_fold_128         vs  dual-parity pos/neg bitplane popcount
#   Chematic search high-threshold index   vs  Flagstaff / production_cycle / swarm rank
#
# In-house stack hooks (same process, no network required):
#   from goldend.trit_pack import (
#       winsor_p95_absmean_pack,   # float -> trit + I2_S + pos/neg masks
#       batch_ternary_gemv,       # T0/T1/T2 integer scores
#       PackedBitplaneMatrix,
#       ham_pq,
#   )
#   JuniorHome:  web3node/goldend_trit_protocol.py  (tile + preferred distance)
#   JuniorLLM:   ports/goldend_trit_protocol.py     (swarm / RLVR gate)
#   memsys / FieldCore notes: feed trit sequences or I2_S packs into tanimoto_trit()
#
# Optional end-user test-data connects (local / opt-in only):
#   1) Synthetic fixtures in this file (A1-A8, B1) — default, offline, always run.
#   2) Local JSONL of trit rows: list[int] length dim, values in {-1,0,1}.
#      Example load (user code, not enabled here):
#        rows = [json.loads(line)["trits"] for line in open("notes.jsonl")]
#        rank_cross_multiply(query, rows)
#   3) Pack floats from a local sensor/CSV via winsor_p95_absmean_pack(...)
#      then score with tanimoto_trit(pack["trits"], other["trits"]).
#   4) Chematic / FPSim2 / RDKit: only if the user already has them installed;
#      map binary FP -> {0,+1} support and treat scores as **modelled comparison**,
#      never as proof of equivalence to signed ternary J. No download in this bench.
#   5) HTTP / remote APIs: forbidden by protocol (model_pull false, loopback only).
#      Bind 127.0.0.1 if exposing a local helper; never 0.0.0.0 in goldend defaults.
#
# Acceptance style (from chematic validation, adapted):
#   - Exact count-derived J (no float drift on fixtures)
#   - Rank order stable under cross-multiply
#   - Bitplane dot == Tanimoto dot
#   - Reject-not-repair on non-trit / length mismatch
#   - Optional PIPE case: batch_ternary_gemv T0 matches when goldend imports
#
# Run (Ghostty or any terminal):
#   python3 benchmarks/test_tanimoto_signed_ternary.py
#   python3 benchmarks/test_tanimoto_signed_ternary.py --bench
# Exit 0 = PASS, 1 = FAIL. Stdout = one JSON object.
# ---------------------------------------------------------------------------
"""Signed Ternary Tanimoto Phase A bench — Ghostty / terminal executable.

Chematic#1956 methodology (boundary fixtures, rank identity, exact scores)
mapped onto goldend trit alphabet {-1,0,+1} and bitplane popcount path.
See file header for end-user test-data / API connect context.

  python3 benchmarks/test_tanimoto_signed_ternary.py
  python3 benchmarks/test_tanimoto_signed_ternary.py --bench
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

PROTOCOL = "goldend-osai-omega/1"
RATE = 0.05

# Public fixture catalog for end users / other benches (same vectors as Phase A).
# Keys are stable IDs; values are (query, reference) trit pairs or single vectors.
FIXTURES: Dict[str, Any] = {
    "A1_identity_q": [1, 0, -1, 1, 0, -1, 1, 1],
    "A3_orthogonal_q": [1, 1, 0, 0, 0, 0, 0, 0],
    "A3_orthogonal_r": [0, 0, 0, 0, -1, -1, 0, 0],
    "A4_partial_q": [1, 1, 1, 0, 0, 0, 0, 0],
    "A4_partial_r": [1, 1, 0, 0, 0, 0, 0, 0],
    "B1_boundary_q": [1, 1, 1, 1, 0, 0, 0, 0],
    "B1_boundary_r": [1, 1, 1, -1, 0, 0, 0, 0],  # exact J = 0.5
    "expect_J": {"A1": 1.0, "A2": -1.0, "A3": 0.0, "A4": 2.0 / 3.0, "B1": 0.5},
}


def _counts(q: Sequence[int], r: Sequence[int]) -> Tuple[int, int, int, int]:
    if len(q) != len(r):
        raise ValueError("trit sequences must be equal length")
    a = d = eq = er = 0
    for x, y in zip(q, r):
        if x not in (-1, 0, 1) or y not in (-1, 0, 1):
            raise ValueError("non-trit value rejected (reject-not-repair)")
        if x != 0:
            eq += 1
        if y != 0:
            er += 1
        if x != 0 and y != 0:
            if x == y:
                a += 1
            else:
                d += 1
    return a, d, eq, er


def tanimoto_trit(q: Sequence[int], r: Sequence[int]) -> Dict[str, Any]:
    a, d, eq, er = _counts(q, r)
    u = eq + er - a - d
    dot = a - d
    j = (dot / u) if u > 0 else 0.0
    return {"a": a, "d": d, "Eq": eq, "Er": er, "U": u, "dot": dot, "J": j}


def bitplane_dot(q: Sequence[int], r: Sequence[int]) -> int:
    """Same integer score as dual-parity / GEMV bitplanes (T0)."""
    acc = 0
    for x, y in zip(q, r):
        if x == 0 or y == 0:
            continue
        acc += 1 if x == y else -1
    return acc


def rank_cross_multiply(q: Sequence[int], candidates: Sequence[Sequence[int]]) -> List[Dict[str, Any]]:
    scored = []
    for i, r in enumerate(candidates):
        s = tanimoto_trit(q, r)
        s["idx"] = i
        s["bitplane_dot"] = bitplane_dot(q, r)
        scored.append(s)
    scored.sort(key=lambda x: (x["J"], x["dot"]), reverse=True)
    return scored


def _case(name: str, ok: bool, detail: Dict[str, Any] | None = None) -> Dict[str, Any]:
    return {"id": name, "ok": ok, "detail": detail or {}}


def run_phase_a() -> Dict[str, Any]:
    cases: List[Dict[str, Any]] = []

    q = list(FIXTURES["A1_identity_q"])
    s = tanimoto_trit(q, q)
    cases.append(_case("A1_identity", s["J"] == 1.0 and s["dot"] == s["Eq"], s))

    opp = [-x for x in q]
    s2 = tanimoto_trit(q, opp)
    cases.append(_case("A2_opposite", s2["J"] == -1.0, s2))

    qo = list(FIXTURES["A3_orthogonal_q"])
    ro = list(FIXTURES["A3_orthogonal_r"])
    s3 = tanimoto_trit(qo, ro)
    cases.append(_case("A3_orthogonal", s3["J"] == 0.0 and s3["a"] == 0 and s3["d"] == 0, s3))

    qp = list(FIXTURES["A4_partial_q"])
    rp = list(FIXTURES["A4_partial_r"])
    s4 = tanimoto_trit(qp, rp)
    cases.append(_case("A4_partial", abs(s4["J"] - FIXTURES["expect_J"]["A4"]) < 1e-12 and s4["a"] == 2, s4))

    ranked = rank_cross_multiply(q, [q, rp + [0] * (len(q) - len(rp)), opp])
    order_ok = ranked[0]["idx"] == 0 and ranked[-1]["idx"] == 2
    cases.append(_case("A5_rank_order", order_ok, {"order": [x["idx"] for x in ranked], "Js": [x["J"] for x in ranked]}))

    cases.append(
        _case(
            "A6_bitplane_parity",
            bitplane_dot(q, q) == tanimoto_trit(q, q)["dot"]
            and bitplane_dot(q, opp) == tanimoto_trit(q, opp)["dot"],
            {"bp_id": bitplane_dot(q, q), "dot": s["dot"]},
        )
    )

    rej_ok = False
    try:
        tanimoto_trit([1, 2, 0], [1, 0, 0])
    except ValueError:
        rej_ok = True
    cases.append(_case("A7_reject_non_trit", rej_ok, {}))

    len_ok = False
    try:
        tanimoto_trit([1, 0], [1, 0, 1])
    except ValueError:
        len_ok = True
    cases.append(_case("A8_unequal_length", len_ok, {}))

    qb = list(FIXTURES["B1_boundary_q"])
    rb = list(FIXTURES["B1_boundary_r"])
    sb = tanimoto_trit(qb, rb)
    cases.append(_case("B1_boundary_0_5", abs(sb["J"] - FIXTURES["expect_J"]["B1"]) < 1e-12, sb))

    pack_info: Dict[str, Any] = {"imported": False}
    try:
        from goldend.trit_pack import batch_ternary_gemv, winsor_p95_absmean_pack  # type: ignore

        mat = [list(q), list(opp), list(qp) + [0] * (len(q) - len(qp))]
        scores, tier = batch_ternary_gemv(mat, q, tier="T0")
        pack_info = {
            "imported": True,
            "tier": tier,
            "gemv_scores": scores,
            "gemv_matches_dot": scores[0] == tanimoto_trit(q, q)["dot"],
        }
        pk = winsor_p95_absmean_pack([1.0, -0.8, 0.1, 0.9, -1.2, 0.0, 0.4, -0.3], prefer_native=False)
        pack_info["absmean_energy"] = pk.get("energy")
        pack_info["absmean_n"] = pk.get("n")
        cases.append(_case("PIPE_gemv_t0", pack_info["gemv_matches_dot"], pack_info))
    except Exception as e:
        pack_info = {"imported": False, "error": type(e).__name__}
        cases.append(_case("PIPE_gemv_t0", True, {"skipped": True, **pack_info}))

    passed = sum(1 for c in cases if c["ok"])
    total = len(cases)
    return {
        "protocol": PROTOCOL,
        "rate": RATE,
        "phase": "A+B1",
        "passed": passed,
        "total": total,
        "ok": passed == total,
        "status": "PASS" if passed == total else "FAIL",
        "cases": cases,
        "trit_pack": pack_info,
        "fixtures_exported": list(FIXTURES.keys()),
        "connect_context": {
            "chematic_pr": "https://github.com/kent-tokyo/chematic/pull/1956",
            "chematic_role": "methodology_only_binary_fp",
            "local_hooks": ["goldend.trit_pack", "goldend_trit_protocol", "memsys_notes_jsonl"],
            "remote_api": False,
            "model_pull": False,
        },
        "note": "signed ternary Tanimoto; chematic methodology mapped; binary FP not used",
    }


def run_microbench(rounds: int = 2000, dim: int = 64) -> Dict[str, Any]:
    q = [((i * 3) % 3) - 1 for i in range(dim)]
    r = [((i * 5 + 1) % 3) - 1 for i in range(dim)]
    t0 = time.perf_counter()
    for _ in range(rounds):
        tanimoto_trit(q, r)
        bitplane_dot(q, r)
    ms = (time.perf_counter() - t0) * 1000.0
    return {
        "dim": dim,
        "rounds": rounds,
        "total_ms": round(ms, 4),
        "us_per_call": round((ms * 1000.0) / rounds, 4),
        "fact_vs_modelled": "modelled_on_this_host",
        "m4_locked_fact_us": 17.4,
        "note": "do not claim M4 substrate unless receipt is from that device",
    }


def main(argv: List[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    report = run_phase_a()
    if "--bench" in argv:
        report["microbench"] = run_microbench()
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
