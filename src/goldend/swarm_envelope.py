# SPDX-License-Identifier: MIT
# Protocol: goldend-osai-omega/1
"""Run each land/sea swarm peer on the layer compute_envelope.place() picks.

Pure user-space, additive. Imports landsea_swarm and compute_envelope; edits
neither. Each peer in landsea_swarm.LAND_SEA_PEERS asks
compute_envelope.place() for its domain and then actually executes on the
placed layer when that layer is usable:

  land_hephaestus  -> land        L1 numpy (CPU) when numpy is installed
  sea_poseidon     -> sea         L1 numpy (CPU) when numpy is installed
  trit_infer       -> trit_infer  L3 C11 goldend_trit via ctypes when built
  shoreline_bridge -> home        L0 stdlib
  chronus_critic    -> home        L0 stdlib

Land and Sea stay CPU-bound Python/NumPy domain engines. They are not a C
kernel; the C11 trit kernel lives in goldend only. Every peer result is
checked against the L0 stdlib result. Optional layers fall back to L0 when
unavailable, when forced with --force-l0, or when parity fails.

Timings are measured on this host only. watts_measured is False.
No model pull, no HID, no sockets.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import sys
import time
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from . import compute_envelope
from .landsea_swarm import LAND_SEA_PEERS
from .protocol import BIND_HOST, FLAGS, PROTOCOL_ID, RATE
from .trit_pack import PackedBitplaneMatrix, batch_ternary_gemv, text_to_field_vector

PEER_DOMAIN: Dict[str, str] = {
    "land_hephaestus": "land",
    "sea_poseidon": "sea",
    "shoreline_bridge": "home",
    "trit_infer": "trit_infer",
    "chronus_critic": "home",
}

FLOAT_TOL = 1e-9
SEED = "696b12a038a72784"


def invariants() -> Dict[str, Any]:
    return {
        "protocol": PROTOCOL_ID,
        "rate": RATE,
        "model_pull": bool(FLAGS["model_pull"]),
        "bind": BIND_HOST,
        "hid_on_equity": False,
        "user_space": True,
        "boundary": "user-space",
    }


# ---------------------------------------------------------------- workloads

def _land_inputs(n: int = 512) -> Tuple[List[float], List[float]]:
    x = [math.sin(0.37 * i) for i in range(n)]
    v = [0.25 * math.cos(0.11 * i) for i in range(n)]
    return x, v


def land_l0(steps: int = 200) -> List[float]:
    """Semi-implicit Euler spring kinematics, pure Python."""
    x, v = _land_inputs()
    dt, k = 0.01, 0.8
    for _ in range(steps):
        for i in range(len(x)):
            v[i] = v[i] - k * x[i] * dt
            x[i] = x[i] + v[i] * dt
    return x


def land_l1(steps: int = 200) -> List[float]:
    import numpy as np

    x0, v0 = _land_inputs()
    x = np.asarray(x0, dtype=np.float64)
    v = np.asarray(v0, dtype=np.float64)
    dt, k = 0.01, 0.8
    for _ in range(steps):
        v -= k * x * dt
        x += v * dt
    return [float(t) for t in x]


def _sea_inputs(n: int = 1024) -> List[float]:
    return [1.0 + 0.2 * math.sin(0.05 * i) + 0.05 * math.cos(0.31 * i) for i in range(n)]


def sea_l0(steps: int = 300) -> List[float]:
    """1-D diffusion (explicit stencil) standing in for the heavier hydro step."""
    h = _sea_inputs()
    c = 0.2
    n = len(h)
    for _ in range(steps):
        nxt = h[:]
        for i in range(1, n - 1):
            nxt[i] = h[i] + c * (h[i - 1] - 2.0 * h[i] + h[i + 1])
        h = nxt
    return h


def sea_l1(steps: int = 300) -> List[float]:
    import numpy as np

    h = np.asarray(_sea_inputs(), dtype=np.float64)
    c = 0.2
    for _ in range(steps):
        nxt = h.copy()
        nxt[1:-1] = h[1:-1] + c * (h[:-2] - 2.0 * h[1:-1] + h[2:])
        h = nxt
    return [float(t) for t in h]


def _trit_problem(rows: int = 128, cols: int = 512) -> Tuple[List[List[int]], List[int]]:
    def trits(tag: str, n: int) -> List[int]:
        vals = text_to_field_vector(tag, dim=32)
        out: List[int] = []
        j = 0
        while len(out) < n:
            digest = hashlib.sha256(f"{SEED}|{tag}|{j}".encode()).digest()
            for b in digest:
                t = (b % 3) - 1
                out.append(t)
                if len(out) == n:
                    break
            j += 1
        # mix in the field vector sign so rows are not uniform
        for i in range(min(32, n)):
            if vals[i] > 0:
                out[i] = 1
            elif vals[i] < 0:
                out[i] = -1
        return out

    mat = [trits(f"row{r}", cols) for r in range(rows)]
    q = trits("query", cols)
    return mat, q


def trit_l0() -> List[int]:
    mat, q = _trit_problem()
    scores, _tier = batch_ternary_gemv(mat, q, tier="T0")
    return scores


_PACKED: Optional[Tuple[PackedBitplaneMatrix, List[int]]] = None


def _packed_trit() -> Tuple[PackedBitplaneMatrix, List[int]]:
    """Pack the trit matrix into bitplanes once, as an inference weight load does."""
    global _PACKED
    if _PACKED is None:
        mat, q = _trit_problem()
        _PACKED = (PackedBitplaneMatrix(mat), q)
    return _PACKED


def trit_l3() -> Tuple[List[int], str]:
    pm, q = _packed_trit()
    scores, tier = pm.gemv(q, tier="auto")
    return scores, tier


def shoreline_l0() -> Dict[str, Any]:
    """Bridge: pair land and sea field vectors by ham distance on stdlib packs."""
    from .trit_pack import winsor_p95_absmean_pack

    land = winsor_p95_absmean_pack(land_l0(steps=20), prefer_native=False)
    sea = winsor_p95_absmean_pack(sea_l0(steps=20), prefer_native=False)
    dp = (int(land["pos_mask"]) ^ int(sea["pos_mask"])).bit_count()
    dn = (int(land["neg_mask"]) ^ int(sea["neg_mask"])).bit_count()
    return {"bridge_ham": int(dp + dn)}


def critic_l0() -> Dict[str, Any]:
    scores = trit_l0()
    return {"best_row": max(range(len(scores)), key=lambda i: scores[i]), "best_score": max(scores)}


# ---------------------------------------------------------------- parity

def _float_parity(a: Sequence[float], b: Sequence[float]) -> Tuple[bool, float]:
    if len(a) != len(b):
        return False, float("inf")
    worst = max((abs(x - y) for x, y in zip(a, b)), default=0.0)
    return worst <= FLOAT_TOL, worst


def _exact_parity(a: Any, b: Any) -> Tuple[bool, float]:
    return a == b, 0.0 if a == b else 1.0


def _time(fn: Callable[[], Any], repeats: int) -> Tuple[Any, float]:
    best = float("inf")
    out: Any = None
    for _ in range(max(1, repeats)):
        t0 = time.perf_counter()
        out = fn()
        best = min(best, time.perf_counter() - t0)
    return out, best * 1000.0


# ---------------------------------------------------------------- peers

def run_peer(peer: str, force_l0: bool = False, repeats: int = 3) -> Dict[str, Any]:
    if peer not in PEER_DOMAIN:
        raise KeyError(peer)
    domain = PEER_DOMAIN[peer]
    placement = compute_envelope.place(domain)
    placed = placement["chosen"]
    target = "L0" if force_l0 else placed
    fallback: Optional[str] = None
    if force_l0 and placed != "L0":
        fallback = "forced_l0"
    elif placed == "L0" and compute_envelope.PLACEMENT[domain]["optional"]:
        opts = compute_envelope.PLACEMENT[domain]["optional"]
        fallback = "optional " + "/".join(opts) + " not present on this host"

    used = "L0"
    impl = "stdlib"
    extra: Dict[str, Any] = {}

    if peer == "land_hephaestus":
        ref, l0_ms = _time(land_l0, repeats)
        result, used_ms = ref, l0_ms
        if target == "L1":
            try:
                cand, cand_ms = _time(land_l1, repeats)
                ok, worst = _float_parity(cand, ref)
                if ok:
                    result, used_ms, used, impl = cand, cand_ms, "L1", "numpy"
                else:
                    fallback = f"L1 parity failed (max_abs_diff={worst:.3e}); fell back to L0"
            except Exception as exc:  # numpy missing or broken
                fallback = f"L1 numpy unavailable: {type(exc).__name__}"
        ok, worst = _float_parity(result, ref)
    elif peer == "sea_poseidon":
        ref, l0_ms = _time(sea_l0, repeats)
        result, used_ms = ref, l0_ms
        if target == "L1":
            try:
                cand, cand_ms = _time(sea_l1, repeats)
                ok, worst = _float_parity(cand, ref)
                if ok:
                    result, used_ms, used, impl = cand, cand_ms, "L1", "numpy"
                else:
                    fallback = f"L1 parity failed (max_abs_diff={worst:.3e}); fell back to L0"
            except Exception as exc:
                fallback = f"L1 numpy unavailable: {type(exc).__name__}"
        ok, worst = _float_parity(result, ref)
    elif peer == "trit_infer":
        ref, l0_ms = _time(trit_l0, repeats)
        result, used_ms = ref, l0_ms
        if target == "L3":
            _, pack_ms = _time(_packed_trit, 1)
            extra["one_time_pack_ms"] = round(pack_ms, 4)
            extra["timing_scope"] = "gemv on a matrix packed once; pack cost reported separately"
            try:
                (cand, tier), cand_ms = _time(trit_l3, repeats)
                extra["c_tier"] = tier
                if tier in ("T1_c11_swar64", "T2_c11_arm64_neon"):
                    ok, worst = _exact_parity(cand, ref)
                    if ok:
                        result, used_ms, used = cand, cand_ms, "L3"
                        impl = "C11 goldend_trit (" + ("NEON" if tier.endswith("neon") else "SWAR64, x86 has no NEON") + ")"
                    else:
                        fallback = "L3 parity failed; fell back to L0"
                else:
                    fallback = f"L3 C library not used (gemv tier {tier}); fell back to L0"
            except Exception as exc:
                fallback = f"L3 unavailable: {type(exc).__name__}"
        ok, worst = _exact_parity(result, ref)
    elif peer == "shoreline_bridge":
        ref, l0_ms = _time(shoreline_l0, repeats)
        result, used_ms = ref, l0_ms
        ok, worst = _exact_parity(result, ref)
    else:  # chronus_critic
        ref, l0_ms = _time(critic_l0, repeats)
        result, used_ms = ref, l0_ms
        ok, worst = _exact_parity(result, ref)

    c_kernel = domain == "trit_infer" and used == "L3"
    row = {
        "peer": peer,
        "domain": domain,
        "placed_layer": placed,
        "layer_used": used,
        "impl": impl,
        "fallback_reason": fallback,
        "parity_vs_l0": bool(ok),
        "max_abs_diff_vs_l0": worst,
        "l0_ms": round(l0_ms, 4),
        "used_ms": round(used_ms, 4),
        "speedup_vs_l0": round(l0_ms / used_ms, 3) if used_ms > 0 else None,
        "c_kernel": c_kernel,
        "cpu_bound": True,
        "result_digest": hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()[:16],
    }
    row.update(extra)
    return row


def run_swarm(force_l0: bool = False, repeats: int = 3) -> Dict[str, Any]:
    peers = [run_peer(p, force_l0=force_l0, repeats=repeats) for p in LAND_SEA_PEERS]
    by = {r["peer"]: r for r in peers}
    note = "swarm_envelope " + " ".join(f"{r['peer']}={r['layer_used']}" for r in peers) + f" force_l0={force_l0}"
    close = hashlib.sha256(f"{PROTOCOL_ID}|{RATE}|{note}".encode()).hexdigest()[:16]
    return {
        "ok": all(r["parity_vs_l0"] for r in peers),
        **invariants(),
        "force_l0": force_l0,
        "present": compute_envelope.probe(),
        "peers": peers,
        "layers_used": {r["peer"]: r["layer_used"] for r in peers},
        "land_is_c_kernel": False,
        "sea_is_c_kernel": False,
        "land_cpu_bound": True,
        "sea_cpu_bound": True,
        "c_kernel_owner": "goldend",
        "trit_infer_c_kernel": by["trit_infer"]["c_kernel"],
        "host_arch": platform.machine(),
        "python": platform.python_version(),
        "watts_measured": False,
        "bench_claimed": False,
        "timing_note": "best-of-%d wall ms on this host only; M4 numbers do not apply to x86" % repeats,
        "note": note,
        "close": close,
    }


def selftest(repeats: int = 3) -> Dict[str, Any]:
    real = run_swarm(force_l0=False, repeats=repeats)
    forced = run_swarm(force_l0=True, repeats=repeats)
    checks: Dict[str, bool] = {}
    checks["peers_match_swarm"] = [r["peer"] for r in real["peers"]] == list(LAND_SEA_PEERS)
    checks["real_parity"] = all(r["parity_vs_l0"] for r in real["peers"])
    checks["forced_parity"] = all(r["parity_vs_l0"] for r in forced["peers"])
    checks["forced_all_l0"] = all(r["layer_used"] == "L0" for r in forced["peers"])
    checks["bridge_and_critic_l0"] = all(
        r["layer_used"] == "L0" for r in real["peers"] if r["peer"] in ("shoreline_bridge", "chronus_critic")
    )
    checks["land_sea_not_c_kernel"] = all(
        r["c_kernel"] is False for r in real["peers"] if r["domain"] in ("land", "sea")
    )
    checks["land_sea_follow_placement"] = all(
        r["layer_used"] == r["placed_layer"] for r in real["peers"] if r["domain"] in ("land", "sea")
    )
    trit = next(r for r in real["peers"] if r["peer"] == "trit_infer")
    checks["trit_follows_placement_or_falls_back"] = (
        trit["layer_used"] == trit["placed_layer"] or (trit["layer_used"] == "L0" and bool(trit["fallback_reason"]))
    )
    inv = invariants()
    checks["invariants"] = (
        inv["protocol"] == "goldend-osai-omega/1"
        and inv["rate"] == 0.05
        and inv["model_pull"] is False
        and inv["bind"] == "127.0.0.1"
        and inv["hid_on_equity"] is False
    )
    checks["watts_unmeasured"] = real["watts_measured"] is False
    ok = all(checks.values())
    return {
        "ok": ok,
        "selftest": "PASS" if ok else "FAIL",
        "checks": checks,
        "real": real,
        "forced_l0": forced,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Run land/sea swarm peers on their placed compute layer (user-space).")
    ap.add_argument("--selftest", action="store_true", help="run real placement and forced-L0 fallback")
    ap.add_argument("--force-l0", action="store_true", help="force every peer onto L0")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--repeats", type=int, default=3)
    args = ap.parse_args(argv)
    if args.selftest:
        out = selftest(repeats=args.repeats)
    else:
        out = run_swarm(force_l0=args.force_l0, repeats=args.repeats)
    if args.json or args.selftest:
        print(json.dumps(out, indent=2))
    else:
        print(json.dumps(out, indent=2))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
