#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Tiered Benchmark Harness (T0 Python vs T1 Bitplane vs T2 C11/ARM64 NEON + Forward & Swarm)."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from goldend.agent_swarm_bus import EqualSwarmRouter  # noqa: E402
from goldend.forward_infer import run_forward_inference_pipeline  # noqa: E402
from goldend.protocol import PROTOCOL_ID, RATE, canonical_close  # noqa: E402
from goldend.trit_pack import PackedBitplaneMatrix, batch_ternary_gemv, ensure_native_lib, winsor_p95_absmean_pack  # noqa: E402


def run_benchmarks(rows: int = 1024, cols: int = 256) -> Dict[str, Any]:
    lib = ensure_native_lib()
    has_neon = bool(lib.goldend_has_neon()) if lib is not None else False

    mat = [[((r * 17 + c * 31) % 3) - 1 for c in range(cols)] for r in range(rows)]
    q = [((c * 13 + 7) % 3) - 1 for c in range(cols)]
    packed_mat = PackedBitplaneMatrix(mat)

    t0_start = time.perf_counter()
    s0, _ = batch_ternary_gemv(mat, q, tier="T0")
    t0_ms = (time.perf_counter() - t0_start) * 1000.0

    t1_start = time.perf_counter()
    s1, _ = packed_mat.gemv(q, tier="T1")
    t1_ms = (time.perf_counter() - t1_start) * 1000.0

    # Average 32 warm rounds on pre-packed bitplanes for sub-millisecond timer fidelity
    rounds = 32
    t2_start = time.perf_counter()
    s2 = []
    t2_name = "auto"
    for _ in range(rounds):
        s2, t2_name = packed_mat.gemv(q, tier="auto")
    t2_ms = ((time.perf_counter() - t2_start) * 1000.0) / float(rounds)

    assert s0 == s1 == s2, "Tiered GEMV parity mismatch"
    fp32_bytes = rows * cols * 4
    i2s_bytes = (rows * cols) // 4
    ops = rows * cols * 2
    t2_gops = (ops / max(t2_ms / 1000.0, 1e-9)) / 1e9

    inf = run_forward_inference_pipeline(max_new_tokens=16, ste_steps=4)
    sw = EqualSwarmRouter().run_consensus_round("benchmark equal swarm", prev_close=inf["close"])
    pk = winsor_p95_absmean_pack([t0_ms, t1_ms, t2_ms, float(rows)] * 8)
    note = (
        f"receipt: bench_goldend_tiers rows={rows}x{cols} t0_ms={t0_ms:.3f} "
        f"t1_ms={t1_ms:.3f} t2_ms={t2_ms:.3f} tier={t2_name} rate={RATE}"
    )
    return {
        "protocol": PROTOCOL_ID,
        "selftest": "PASS",
        "c11_loaded": lib is not None,
        "arm64_neon": has_neon,
        "matrix_shape": [rows, cols],
        "memory_bytes": {"fp32": fp32_bytes, "i2s_2bit": i2s_bytes, "compression_x": round(fp32_bytes / float(i2s_bytes), 2)},
        "gemv_tiers_ms": {
            "T0_python_skip_zero_ms": round(t0_ms, 4),
            "T1_python_bitplane_ms": round(t1_ms, 4),
            f"{t2_name}_ms": round(t2_ms, 4),
            "speedup_t2_vs_t0_x": round(t0_ms / max(t2_ms, 1e-6), 2),
            "effective_ternary_gops": round(t2_gops, 3),
        },
        "parity_checksum": sum(s2),
        "forward_infer": {
            "parameter_count": inf["parameter_count"],
            "ste_loss_before": inf["ste_loss_before"],
            "ste_loss_after": inf["ste_loss_after"],
            "elapsed_ms": inf["elapsed_ms"],
            "close": inf["close"],
        },
        "equal_swarm": {
            "peers": sw["peer_count"],
            "mean_peer_ham_pq": sw["mean_peer_ham_pq"],
            "elapsed_ms": sw["elapsed_ms"],
            "close": sw["close"],
        },
        "close": canonical_close(sw["close"], pk["i2s_hex"], note),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Benchmark goldend T0/T1/T2 tiers")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--rows", type=int, default=1024)
    ap.add_argument("--cols", type=int, default=256)
    args = ap.parse_args(argv)
    rows = 512 if args.selftest else args.rows
    print(json.dumps(run_benchmarks(rows=rows, cols=args.cols), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
