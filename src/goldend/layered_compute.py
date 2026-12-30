# SPDX-License-Identifier: MIT
"""Layered compute integration (pack86, changelog70-84 wrap).

One workflow over the codified surfaces, no new math:
 L0 kernel filter   Land Touring / SeaCraft physics filters (sea is a
                    main kernel filter; compute placement != registry
                    governance, slot=None probe-only, pack84)
 L1 envelope        placed compute L0/L1/L1-optional, probe-only
 L2 trit-pack       aggregate layout base243/BITCOS by zero fraction
                    (hysteresis 0.375-0.40), gaia I2_S internal,
                    labelled MS export, exact roundtrip
 L3 inference       native dim64 identity + soft all-row meteor
                    weights + horizon abstention (filter rule refined
                    pack83: symmetric transform only under lossy
                    input; never select/fold per-row by scoring key)
Objective everywhere: key = 11*dot - 9*ham, gate >= -320 at dim64.
Trit/integer only, no SVD. Rejected-not-repaired. Receipt-chained.
"""
from __future__ import annotations
import math
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt, junior_absmean
from .trit_filter import layout_stream, pure_distance
from .across_matrix import horizon_radius, meteor_row

LAYERS = {
 "L0_kernel_filter": {"land": "JuniorLand Touring kinematics/terrain",
   "sea": "SeaCraft hydro buoyancy/drag/current/waterline",
   "registry_slot": None, "pin": "probe-only"},
 "L1_envelope": {"land": ["L0", "L1"], "sea": ["L0", "L1-optional"],
   "trit_inference": "L3", "probe_only": True},
 "L2_trit_pack": {"formats": ["base243", "bitcos", "i2s_gaia", "i2s_ms_labelled"],
   "crossover_z": 0.40, "hysteresis": [0.375, 0.40]},
 "L3_inference": {"native": "identity", "weights": "soft_all_row_meteor",
   "abstain": "horizon_gate", "per_row_key_selection": False},
}

def _check_trits(v, name="vector"):
    v = list(v)
    if any(t not in (-1, 0, 1) for t in v):
        raise ValueError(f"{name}: non-trit rejected, not repaired")
    return v

def soft_centroid(rows, weights=None):
    """All-row soft-weighted centroid trit vector. No budget
    selection by weight (pack83: selection falsified, soft confirmed)."""
    rows = [_check_trits(r) for r in rows]
    if not rows: raise ValueError("empty rows rejected")
    dim = len(rows[0])
    if any(len(r) != dim for r in rows): raise ValueError("dim mismatch rejected")
    w = [1.0]*len(rows) if weights is None else [float(x) for x in weights]
    if len(w) != len(rows) or any(not math.isfinite(x) or x < 0 for x in w):
        raise ValueError("weights rejected, not repaired")
    sums = [0.0]*dim
    for k, r in enumerate(rows):
        for j, t in enumerate(r): sums[j] += w[k]*t
    return [(1 if x > 0 else -1 if x < 0 else 0) for x in sums]

def meteor_weights(centroid, rows, gate_key=-320, seed="layered"):
    """Soft meteor curriculum weights vs own centroid (pack79)."""
    c = _check_trits(centroid, "centroid")
    D_h = horizon_radius(sum(1 for t in c if t), gate_key)
    out = []
    for i, r in enumerate(rows):
        d = pure_distance(c, _check_trits(r))
        out.append(meteor_row(d["D"], D_h, mass=d["eq"],
                              seed=f"{seed}:{i}")["weight"])
    return out

def native_route(query, centroids, gate_key=-320):
    """L3: identity native routing, horizon abstention.
    centroids: dict name->trits. Returns route or abstain (None)."""
    q = _check_trits(query, "query")
    keys = {n: pure_distance(_check_trits(c, n), q)["key"]
            for n, c in centroids.items()}
    if not keys: raise ValueError("empty centroids rejected")
    best = max(keys, key=keys.get)
    inside = keys[best] >= gate_key
    return {"route": best if inside else None, "abstain": not inside,
            "best_key": keys[best], "gate_key": gate_key, "keys": keys}

def trit_pack_layer(rows, prev=None):
    """L2: aggregate trit-pack layout over rows, exact roundtrip
    asserted inside layout_stream; gaia/MS hex of first row labelled."""
    flat = []
    for r in rows: flat.extend(_check_trits(r))
    if not flat: raise ValueError("empty pack rejected")
    lay = layout_stream(flat, prev)
    first = junior_absmean([float(t) for t in _check_trits(rows[0])])
    return {**lay, "rows": len(rows),
            "first_row_gaia_i2s_hex": first["i2s_hex"],
            "first_row_ms_i2s_hex_labelled": first["i2s_hex_ms"]}

def layered_workflow(rows_by_domain, query, gate_key=-320,
                     prev="0000000000000000"):
    """Full L0-L3 wrap: soft meteor centroids (L3 training surface),
    trit-pack layout (L2), native route + horizon abstain (L3),
    envelope/identity doctrine (L0/L1), Flagstaff receipt."""
    cents, weights = {}, {}
    for name, rows in rows_by_domain.items():
        base = soft_centroid(rows)
        weights[name] = meteor_weights(base, rows, gate_key, seed=name)
        cents[name] = soft_centroid(rows, weights[name])
    all_rows = [r for rows in rows_by_domain.values() for r in rows]
    pack = trit_pack_layer(all_rows)
    route = native_route(query, cents, gate_key)
    note = (f"layered L0-L3 domains={len(cents)} rows={len(all_rows)} "
            f"pack={pack['format']} route={route['route']} "
            f"abstain={route['abstain']}")
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "layers": LAYERS,
            "centroids": cents, "pack": pack, "route": route,
            "receipt": gaia_receipt(note, prev=prev)}

def inference(prev="0000000000000000"):
    rows = {"land": [[1, 0, -1, 1]*16, [1, 1, 0, -1]*16],
            "sea": [[-1, 0, 1, -1]*16, [0, -1, 1, 1]*16]}
    out = layered_workflow(rows, [1, 0, -1, 1]*16, prev=prev)
    return {"protocol": PROTOCOL, "rate": RATE, "flags": dict(FLAGS),
            "route": out["route"]["route"], "abstain": out["route"]["abstain"],
            "pack_format": out["pack"]["format"],
            "receipt": out["receipt"]}
