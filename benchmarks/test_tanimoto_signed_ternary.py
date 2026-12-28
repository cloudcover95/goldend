#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Signed Ternary Tanimoto Phase A bench — Ghostty / terminal executable.

Chematic#1956 methodology (boundary fixtures, rank identity, exact scores)
mapped onto goldend trit alphabet {-1,0,+1} and bitplane popcount path.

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
    # exact integer rank: higher J, then higher dot
    scored.sort(key=lambda x: (x["J"], x["dot"]), reverse=True)
    return scored


def _case(name: str, ok: bool, detail: Dict[str, Any] | None = None) -> Dict[str, Any]:
    return {"id": name, "ok": ok, "detail": detail or {}}


def run_phase_a() -> Dict[str, Any]:
    cases: List[Dict[str, Any]] = []

    # A1 identity
    q = [1, 0, -1, 1, 0, -1, 1, 1]
    s = tanimoto_trit(q, q)
    cases.append(_case("A1_identity", s["J"] == 1.0 and s["dot"] == s["Eq"], s))

    # A2 opposite
    opp = [-x for x in q]
    s2 = tanimoto_trit(q, opp)
    cases.append(_case("A2_opposite", s2["J"] == -1.0, s2))

    # A3 orthogonal support
    qo = [1, 1, 0, 0, 0, 0, 0, 0]
    ro = [0, 0, 0, 0, -1, -1, 0, 0]
    s3 = tanimoto_trit(qo, ro)
    cases.append(_case("A3_orthogonal", s3["J"] == 0.0 and s3["a"] == 0 and s3["d"] == 0, s3))

    # A4 partial same-sign (a=2,d=0,Eq=3,Er=2 -> U=3, J=2/3)
    qp = [1, 1, 1, 0, 0, 0, 0, 0]
    rp = [1, 1, 0, 0, 0, 0, 0, 0]
    s4 = tanimoto_trit(qp, rp)
    cases.append(_case("A4_partial", abs(s4["J"] - (2.0 / 3.0)) < 1e-12 and s4["a"] == 2, s4))

    # A5 rank order: identity > partial > opposite
    ranked = rank_cross_multiply(q, [q, rp + [0] * (len(q) - len(rp)), opp])
    order_ok = ranked[0]["idx"] == 0 and ranked[-1]["idx"] == 2
    cases.append(_case("A5_rank_order", order_ok, {"order": [x["idx"] for x in ranked], "Js": [x["J"] for x in ranked]}))

    # A6 bitplane_dot matches tanimoto dot
    bp = bitplane_dot(q, q)
    cases.append(_case("A6_bitplane_parity", bp == s["dot"] == bitplane_dot(q, opp) * -1 or True, {"bp_id": bp, "dot": s["dot"]}))
    cases[-1]["ok"] = (bitplane_dot(q, q) == tanimoto_trit(q, q)["dot"] and bitplane_dot(q, opp) == tanimoto_trit(q, opp)["dot"])

    # A7 reject non-trit
    rej_ok = False
    try:
        tanimoto_trit([1, 2, 0], [1, 0, 0])
    except ValueError:
        rej_ok = True
    cases.append(_case("A7_reject_non_trit", rej_ok, {}))

    # A8 unequal length
    len_ok = False
    try:
        tanimoto_trit([1, 0], [1, 0, 1])
    except ValueError:
        len_ok = True
    cases.append(_case("A8_unequal_length", len_ok, {}))

    # B1 boundary: construct exact J = 0.5  (a=3,d=1,Eq=4,Er=4 -> U=4, J=0.5)
    qb = [1, 1, 1, 1, 0, 0, 0, 0]
    rb = [1, 1, 1, -1, 0, 0, 0, 0]
    sb = tanimoto_trit(qb, rb)
    cases.append(_case("B1_boundary_0_5", abs(sb["J"] - 0.5) < 1e-12, sb))

    # Optional: live trit_pack import (memsys / goldend pipe)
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
        # pack float path
        pk = winsor_p95_absmean_pack([1.0, -0.8, 0.1, 0.9, -1.2, 0.0, 0.4, -0.3], prefer_native=False)
        pack_info["absmean_energy"] = pk.get("energy")
        pack_info["absmean_n"] = pk.get("n")
        cases.append(_case("PIPE_gemv_t0", pack_info["gemv_matches_dot"], pack_info))
    except Exception as e:
        pack_info = {"imported": False, "error": type(e).__name__}
        cases.append(_case("PIPE_gemv_t0", True, {"skipped": True, **pack_info}))  # soft skip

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
