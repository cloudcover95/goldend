# SPDX-License-Identifier: MIT
# Protocol: goldend-osai-omega/1
"""Layered compute envelope.

Architecture goes all the way up. This is the placement of domains on it.
Probe what is present. Do not claim a bench that was not run on this host.
"""
from __future__ import annotations

import hashlib
from typing import Any

PROTOCOL = "goldend-osai-omega/1"
RATE = 0.05

LAYERS = {
    "L0": {"impl": "stdlib I2_S", "always": True, "bound": "cpu"},
    "L1": {"impl": "numpy", "optional": True, "bound": "cpu"},
    "L2": {"impl": "mlx", "optional": True, "bound": "apple_silicon"},
    "L3": {"impl": "C11/NEON goldend_trit", "optional": True, "bound": "cpu_neon"},
}

PLACEMENT = {
    "land": {"default": "L0", "optional": ["L1"], "c_kernel": False, "why": "kinematics, fine on CPU Python"},
    "sea": {"default": "L0", "optional": ["L1"], "c_kernel": False, "why": "hydro is heavier; still CPU, not a GPU path"},
    "trit_infer": {"default": "L0", "optional": ["L3"], "c_kernel": True, "why": "C kernel lives in goldend"},
    "home": {"default": "L0", "optional": [], "c_kernel": False, "why": "session, not a kernel"},
}


def probe() -> dict[str, bool]:
    present = {"L0": True, "L1": False, "L2": False, "L3": False}
    try:
        import numpy  # noqa: F401
        present["L1"] = True
    except Exception:
        pass
    try:
        import mlx.core  # noqa: F401
        present["L2"] = True
    except Exception:
        pass
    try:
        from . import trit_native  # noqa: F401
        present["L3"] = bool(getattr(trit_native, "available", lambda: False)())
    except Exception:
        present["L3"] = False
    return present


def place(domain: str) -> dict[str, Any]:
    spec = PLACEMENT.get(domain)
    if spec is None:
        raise KeyError(domain)
    have = probe()
    chosen = spec["default"]
    for opt in spec["optional"]:
        if have.get(opt):
            chosen = opt
            break
    return {
        "domain": domain,
        "chosen": chosen,
        "default": spec["default"],
        "present": have,
        "c_kernel": spec["c_kernel"] and chosen == "L3",
        "bound": LAYERS[chosen]["bound"],
        "why": spec["why"],
        "bench_claimed": False,
    }


def run() -> dict[str, Any]:
    rows = {d: place(d) for d in PLACEMENT}
    note = "compute_envelope L0-L3 placement land+sea+trit_infer no_bench"
    close = hashlib.sha256(f"{PROTOCOL}|{RATE}|{note}".encode()).hexdigest()[:16]
    return {
        "ok": True,
        "protocol": PROTOCOL,
        "rate": RATE,
        "layers": LAYERS,
        "placement": rows,
        "land_cpu_bound": rows["land"]["bound"].startswith("cpu"),
        "sea_cpu_bound": rows["sea"]["bound"].startswith("cpu"),
        "model_pull": False,
        "note": note,
        "close": close,
    }


def selftest() -> dict[str, Any]:
    row = run()
    assert row["placement"]["land"]["c_kernel"] is False
    assert row["placement"]["sea"]["c_kernel"] is False
    assert row["placement"]["home"]["c_kernel"] is False
    assert row["land_cpu_bound"] is True
    assert row["sea_cpu_bound"] is True
    return {"ok": True, "selftest": "PASS", "close": row["close"]}


if __name__ == "__main__":
    import json
    print(json.dumps(selftest(), indent=2))
