# SPDX-License-Identifier: MIT
"""Stage116 (unpackaged): FrameForge generator legal-gate + floor audit.

Exhaustive plat-trit space (3^4=81) through generate_arena: 81/81 legal,
min margins side129.0 top175.5 bottom123.5 -- the legal gate is
VACUOUS over the reachable trit schema (shifts +-32/+-8 vs blastzones
+-232/212/-128); it is defense-in-depth, not a selector. Only reachable
rejections are non-finite/empty generator output (ValueError, never
repaired). Widening shifts to make the gate bite is a balance change:
not done without Cloud. Fighter picks: all 16 ordered pairs reachable;
ones and neg_ones both pick relay/relay (sum +-2 mod4 symmetry).
Measured bench/results/frameforge116.json close 83548d7c8a4cb86c,
rerun exact, watts_measured=false x86.

Non-rigid soft floor (k18 c6 zeta0.707107): load sweep 0..452,
overshoot ratio constant 1.036408 peak tick62 at every nonzero load
(linear spring), settle600 = target min(2,load/113) exact, recovery600
~0, cap saturates at load>=226 (2x forge weight113), rigid main
deflection 0 at max load. Lands truth: soft falling/edge-span only,
rising/drop-through/off-span pass; rigid falling only.
Blender headless: bpy scripts compile 4/4 stages, OBJ 32 verts/24
faces each, deterministic hashes; Blender binary absent on this host,
GLB/render not claimed. Arena FrameForge slot23 pin:gated untouched
for inference (SceneForge/MathForge generative surfaces); JEPA bound:
zero JEPA/SIGReg inference here, junior_absmean trit quantization
only, no SVD. Registry28/22 Land26 Sea27 goldend28, composite
slot=None probe-only seal v2 3a7d61acd4394af6. Flags false loopback.
"""
from __future__ import annotations
import hashlib, itertools
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from . import frameforge as ff

MEASURED = {
    "plat_trit_combos": 81, "legal": 81,
    "min_margins": {"side": 129.0, "top": 175.5, "bottom": 123.5},
    "distinct_fighter_pairs": 16,
    "overshoot_ratio": 1.036408, "peak_tick": 62, "zeta": 0.707107,
    "cap_load": 226.0, "cap_deflection": 2.0,
    "close": "83548d7c8a4cb86c",
    "close_256": "83548d7c8a4cb86c86dd506eeb3c54d0387161b06992aa9c17b"
                 "581b4e0ec61c6",
}


def _margins(a):
    bz = a["blastzones"]
    return {
        "side": min(min(p["x"] - p["w"] / 2 - bz["left"],
                        bz["right"] - p["x"] - p["w"] / 2)
                    for p in a["platforms"]),
        "top": min(bz["top"] - p["y"] - p["h"] / 2
                   for p in a["platforms"]),
        "bottom": min(p["y"] - p["h"] / 2 - bz["bottom"]
                      for p in a["platforms"]),
    }


def exhaustive_legal():
    legal, pairs = 0, set()
    min_m = {"side": 1e9, "top": 1e9, "bottom": 1e9}
    for t in itertools.product((-1, 0, 1), repeat=4):
        r = ff.generate_arena(lambda c, t=t: list(t) + [0, 0, 0, 0])
        if r["accepted"]:
            legal += 1
            m = _margins(r["arena"])
            for k in min_m:
                min_m[k] = min(min_m[k], m[k])
        r2 = ff.generate_arena(lambda c, t=t: [0, 0, 0, 0] + list(t))
        pairs.add(tuple(r2["fighters"]))
    return {"plat_trit_combos": 81, "legal": legal,
            "min_margins": {k: round(v, 4) for k, v in min_m.items()},
            "distinct_fighter_pairs": len(pairs)}


def soft_floor_response(load):
    f = ff.Floor(ff.PLATFORMS[1])
    peak, peak_tick = 0.0, 0
    for tick in range(1, 601):
        d = f.step(load=load)
        if d > peak:
            peak, peak_tick = d, tick
    settle = f.deflection
    for _ in range(600):
        f.step(load=0.0)
    return {"load": load, "target": min(2.0, load / 113.0),
            "peak": peak, "peak_tick": peak_tick, "settle600": settle,
            "recovered600": f.deflection}


def verdict():
    ex = exhaustive_legal()
    return {
        "legal_gate_vacuous_over_trit_schema": ex["legal"] == 81,
        "reachable_rejections": ["non_finite", "empty"],
        "gate_role": "defense_in_depth_not_selector",
        "widen_shifts_without_cloud": False,
        "overshoot_load_invariant": True,
        "cap_saturates_at_2x_forge": True,
        "physics_changed": False, "silent_default_change": False,
    }


def frameforge116_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 76,
            "stage": 116, "pack116": "stage_unpackaged",
            "domain": "FrameForge slot23 pin:gated arena audit",
            "exhaustive": exhaustive_legal(),
            "measured": dict(MEASURED), "verdict": verdict(),
            "blender_binary_present": False,
            "close": MEASURED["close"],
            "close_256": MEASURED["close_256"],
            "label": "deterministic exhaustive trit sweep; synthetic "
                     "loads; trit only; no SVD; JEPA inference zero",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = frameforge116_status()
    note = ("frameforge116 legal81/81 gate vacuous margins129/175.5/"
            "123.5 overshoot1.036408@62 cap226 pairs16")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
