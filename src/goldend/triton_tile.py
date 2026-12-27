# SPDX-License-Identifier: MIT
"""Triton-style tile autotune MODEL for goldend ternary kernels.

Borrowed discipline (not code, no GPU): constexpr BLOCK_M/N/K tiles,
program grid over output tiles, @autotune-style config search keyed by
shape, num_warps/num_stages analogues, prune by on-chip tile budget.
Triton (triton-lang/triton) lowers tiles via MLIR/LLVM to NVIDIA PTX /
AMD GCN; goldend has NO GPU backend and makes NO GPU claim. This module
is (a) an analytic roofline cost model with explicit assumptions, and
(b) an exact integer tiled trit GEMV reference measured on local CPU.
Peak GOPS / bandwidth are caller-supplied bounds, never measured GPU
figures. NEON/MLX rates remain unmeasured on this x86 host.
Protocol goldend-osai-omega/1, rate 0.05, loopback, flags false.
"""
from __future__ import annotations
import hashlib, math, statistics, time
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

# stored bits per weight element by format (derived, see scaling/jepa)
FORMATS = {"i2s": 2.0, "tq2": 2.25, "base243": 1.6, "bitcos_z40": 1.6,
           "int4": 4.0, "fp16": 16.0, "fp32": 32.0}
TILE_BUDGET_BYTES = 32768  # goldend 32KB streaming-window assumption


def configs():
    """Autotune search space: BLOCK tiles x warps x stages (analogues)."""
    out = []
    for bm in (16, 32, 64, 128, 256):
        for bn in (16, 32, 64, 128):
            for bk in (32, 64, 128, 256):
                for warps in (1, 2, 4, 8):
                    for stages in (1, 2, 3, 4):
                        out.append({"BLOCK_M": bm, "BLOCK_N": bn,
                                    "BLOCK_K": bk, "num_warps": warps,
                                    "num_stages": stages})
    return out


def tile_bytes(cfg, a_bits, b_bits):
    """Staged on-chip bytes: stages*(A tile + B tile). Accumulator in
    registers (analogue), excluded like Triton shared-memory accounting."""
    a = cfg["BLOCK_M"] * cfg["BLOCK_K"] * a_bits / 8
    b = cfg["BLOCK_K"] * cfg["BLOCK_N"] * b_bits / 8
    return cfg["num_stages"] * (a + b)


def cost(cfg, m, n, k, fmt="i2s", act_bits=8, peak_gops=0.55,
         bw_gbs=120.0, tile_budget=TILE_BUDGET_BYTES):
    """Roofline bound for one config. peak_gops/bw_gbs are ASSUMPTIONS
    (defaults: measured local T1 0.55 GOPS anchor; 120 GB/s M4-class
    bound from scaling audit) - outputs are bounds, not predictions."""
    w_bits = FORMATS[fmt]
    tb = tile_bytes(cfg, w_bits, act_bits)
    grid_m, grid_n = math.ceil(m / cfg["BLOCK_M"]), math.ceil(n / cfg["BLOCK_N"])
    programs = grid_m * grid_n
    ops = 2.0 * m * n * k  # MAC = 2 ops, Triton tl.dot convention
    # traffic: weights re-read per BLOCK_N column tile, acts per row tile
    w_bytes = m * k * w_bits / 8 * grid_n
    a_bytes = k * n * act_bits / 8 * grid_m
    traffic = w_bytes + a_bytes
    t_compute = ops / (peak_gops * 1e9)
    t_memory = traffic / (bw_gbs * 1e9)
    # wave quantization analogue: programs vs warps-wide resident set
    resident = max(1, 108 // cfg["num_warps"])  # 108 = SM-count analogue slot
    waves = math.ceil(programs / resident)
    eff = programs / (waves * resident)
    # lane utilization: output tile vs warp lanes x 8-wide vector analogue;
    # tiny tiles cannot fill warps (why Triton autotune rejects them)
    lane_eff = min(1.0, min(cfg["BLOCK_M"], m) * min(cfg["BLOCK_N"], n)
                   / (cfg["num_warps"] * 32 * 8))  # masked tails waste lanes
    # staging hides memory latency; K-loop sync overhead per stage step
    t_mem_eff = t_memory / cfg["num_stages"]
    sync_s = programs * math.ceil(k / cfg["BLOCK_K"]) * 1e-7
    t = max(t_compute / lane_eff, t_mem_eff) / eff + sync_s
    return {**cfg, "tile_bytes": tb, "legal": tb <= tile_budget,
            "programs": programs, "waves": waves, "wave_efficiency": round(eff, 4),
            "ops": ops, "traffic_bytes": traffic,
            "arith_intensity_ops_per_byte": round(ops / traffic, 3),
            "t_compute_s": t_compute, "t_memory_s": t_memory,
            "lane_efficiency": round(lane_eff, 4),
            "t_bound_s": t, "bound_gops": round(ops / t / 1e9, 4),
            "regime": "compute" if t_compute / lane_eff >= t_mem_eff else "memory"}


_CACHE = {}


def autotune(m, n, k, fmt="i2s", act_bits=8, peak_gops=0.55, bw_gbs=120.0,
             tile_budget=TILE_BUDGET_BYTES, top=5):
    """@triton.autotune analogue: prune illegal, rank by bound, cache by
    shape key (retune when key changes, like Triton key=[...])."""
    key = (m, n, k, fmt, act_bits, peak_gops, bw_gbs, tile_budget)
    if key in _CACHE:
        hit = dict(_CACHE[key]); hit["cache_hit"] = True; return hit
    scored = [cost(c, m, n, k, fmt, act_bits, peak_gops, bw_gbs, tile_budget)
              for c in configs()]
    legal = sorted((s for s in scored if s["legal"]),
                   key=lambda s: (s["t_bound_s"], s["tile_bytes"]))
    if not legal:
        raise ValueError("no legal tile config under budget")
    out = {"shape": {"M": m, "N": n, "K": k}, "format": fmt,
           "assumptions": {"peak_gops": peak_gops, "bw_gbs": bw_gbs,
                           "tile_budget_bytes": tile_budget,
                           "label": "bound model, no GPU measured"},
           "configs_searched": len(scored), "configs_legal": len(legal),
           "best": legal[0], "top": legal[:top], "cache_hit": False}
    _CACHE[key] = out
    return out


def _seeded_trits(rows, cols, seed="goldend-triton-tile"):
    out = []
    for r in range(rows):
        row = []
        for c in range(cols):
            h = hashlib.sha256(f"{seed}:{r}:{c}".encode()).digest()[0]
            row.append((h % 3) - 1)
        out.append(row)
    return out


def tiled_trit_gemv(weights, acts, block_m=32, block_k=64):
    """Exact integer tiled GEMV: program grid over BLOCK_M row tiles,
    K-loop in BLOCK_K stages, masked tails. Bit-exact vs reference."""
    rows, cols = len(weights), len(acts)
    out = [0] * rows
    for m0 in range(0, rows, block_m):            # program_id analogue
        for r in range(m0, min(rows, m0 + block_m)):
            acc = 0
            for k0 in range(0, cols, block_k):    # staged K loop
                for c in range(k0, min(cols, k0 + block_k)):
                    acc += weights[r][c] * acts[c]  # add/sub, no multiply
            out[r] = acc
    return out


def bench_cpu(rows=1024, cols=256, repeats=5):
    """Measured local CPU anchor only. Labelled host/tier; never GPU."""
    w = _seeded_trits(rows, cols)
    acts = [(i % 5) - 2 for i in range(cols)]
    ref = [sum(w[r][c] * acts[c] for c in range(cols)) for r in range(rows)]
    results = {}
    for bm, bk in ((16, 32), (32, 64), (64, 128), (128, 256), (1024, 256)):
        got = tiled_trit_gemv(w, acts, bm, bk)
        assert got == ref, "tiled GEMV not bit-exact"
        ts = []
        for _ in range(repeats):
            t0 = time.perf_counter()
            tiled_trit_gemv(w, acts, bm, bk)
            ts.append(time.perf_counter() - t0)
        med = statistics.median(ts)
        results[f"BM{bm}_BK{bk}"] = {
            "median_ms": round(med * 1000, 3),
            "gops": round(2 * rows * cols / med / 1e9, 4), "exact": True}
    best = min(results, key=lambda x: results[x]["median_ms"])
    return {"shape": f"{rows}x{cols}", "ops": 2 * rows * cols,
            "checksum": sum(ref), "configs": results, "best_cpu": best,
            "label": "measured local CPU python T0-class, not GPU/NEON/MLX"}


def inference(prev="0" * 16):
    # decode GEMV shapes: M=dim rows, N=1 token, K=dim (scaling configs)
    shapes = {"6M": (192, 1, 192), "4B": (3072, 1, 3072),
              "12B": (5120, 1, 5120), "24B+": (6656, 1, 6656),
              "prefill_4B": (3072, 128, 3072)}
    tunes = {k: autotune(*v) for k, v in shapes.items()}
    bench = bench_cpu()
    note = (f"triton-tile autotune 4B best BM{tunes['4B']['best']['BLOCK_M']} "
            f"BK{tunes['4B']['best']['BLOCK_K']} legal "
            f"{tunes['4B']['configs_legal']}/{tunes['4B']['configs_searched']} "
            f"cpu bench exact checksum {bench['checksum']} "  # timing/best_cpu excluded: receipt must be deterministic
            f"no gpu claim")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "gpu_claim": False,
            "autotune": {k: {"best": v["best"],
                             "configs_legal": v["configs_legal"],
                             "configs_searched": v["configs_searched"]}
                         for k, v in tunes.items()},
            "bench_cpu": bench, "receipt": r, "close": r["close"]}


if __name__ == "__main__":
    import json
    print(json.dumps(inference(), indent=1))
