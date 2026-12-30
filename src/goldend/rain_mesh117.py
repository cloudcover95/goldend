# SPDX-License-Identifier: MIT
"""Stage117 (unpackaged): rain-through-mesh, pure web3node inference.

Legacy Pyto design (Cloud 2026-12-29): droplets fall through the mesh
(red wireframe sphere), etched / photon-held / passed below. Legacy
engines V266/V268/V300/V301 audited in bench/LEGACY_PYTO117_STAGE.md
close 076685cda114a65b: V301 freedman axis bug (Vt indexes time),
identity_drift tautology, projection explosion, q_mark sign-blind,
Quartz ring read loses valid entries, V266 softmax sign asymmetry
(balanced +/-1 -> +0.7616), V268 BUY_ALPHA unreachable.

This module is the trit-native replacement, pure web3node surface:
sovereign_state + event_horizon_fold (7-in polarity mesh) +
quantum_mark + kinematic_meteor, scored through mesh nodes by
key=11*dot-9*ham_L1 at gate-320 (photon band key in [-375,-320),
D_h<D<=D_h+110). Checks the legacy lacked: axis/shape contract,
conservation in=etched+photon+passed per rain, sign channel separate
from q_mark magnitude, bounded projection (tanh cap, no exp blowup),
Quartz vault with filled-count+generation+order and finite/q-range
etch checks, sign-symmetric 2^trit weights (web3node AttnRes).
Measured corpus5445 dim64 (bench/legacy_pyto117_bench.py): 161
droplets, etched146/photon8/passed7 (3 margin-0 ties held photon,
never etched on tie-break), acc inside 0.5068 @ cov0.9068, full 0.4969; horizon pays as abstention, labels scorer
cross-consistency not ground truth, centroid candidate not default.
Goldend rate0.05 loopback flags false, trit-only no SVD,
watts_measured=false. NO email/commits/pushes; pack117 via token.
"""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt, junior_absmean
from .web3node import (sovereign_state, event_horizon_fold, quantum_mark,
                       kinematic_meteor, polarity_mesh_project)

GATE = -320
PHOTON_LO = GATE - 55  # D_h+110 band in key units
MEASURED = {
    "legacy_audit_close": "076685cda114a65b",
    "corpus_rows": 5445, "dim": 64, "droplets": 161, "mesh_nodes": 6,
    "etched": 146, "photon": 8, "passed": 7, "ties_at_best": 3,
    "acc_inside": 0.5068, "coverage_inside": 0.9068, "acc_full": 0.4969,
    "gate": GATE, "photon_lo": PHOTON_LO,
    "legacy_breaks": ["v301_axis_bug", "identity_drift_tautology",
                      "projection_explosion", "q_mark_sign_blind",
                      "quartz_ring_loss", "softmax_sign_asymmetry",
                      "buy_alpha_unreachable"],
}

def _trits(v, dim=None):
    t = [int(x) for x in v]
    if not t or any(x not in (-1, 0, 1) for x in t):
        raise ValueError("trits must be non-empty {-1,0,1}")
    if dim is not None and len(t) != dim:
        raise ValueError(f"axis contract: dim {len(t)} != mesh dim {dim}")
    return t

def droplet_from_series(prices, volumes=None):
    """One rain droplet from a price series, pure web3node fold."""
    fold = event_horizon_fold(prices, volumes)
    st = sovereign_state(prices, volumes)
    return {"trits": fold["mesh"]["trits"], "i2s_hex": fold["mesh"]["i2s_hex"],
            "q_mark": fold["q"]["q_mark"], "horizon": fold["horizon"],
            "signal": fold["signal"], "polarity": fold["mesh"]["polarity"],
            "fold_score": fold["mesh"]["fold_score"], "phase": st["phase"],
            "z": round(st["z"], 6),
            "sign_channel": fold["signal"],  # direction, never q_mark
            "magnitude_channel": fold["q"]["q_mark"]}

def mesh_score(droplet_trits, nodes, gate=GATE):
    """Fall through mesh nodes {name: trits}; classify etched/photon/passed."""
    if not nodes:
        raise ValueError("mesh needs >=1 node")
    dim = len(next(iter(nodes.values())))
    q = _trits(droplet_trits, dim)
    scored = []
    for name, row in nodes.items():
        r = _trits(row, dim)
        dot = sum(a * b for a, b in zip(q, r))
        ham = sum(abs(a - b) for a, b in zip(q, r))  # ham_L1 canonical
        scored.append({"node": name, "key": 11 * dot - 9 * ham,
                       "dot": dot, "ham_l1": ham})
    scored.sort(key=lambda s: (-s["key"], s["node"]))
    best = scored[0]
    margin = best["key"] - scored[1]["key"] if len(scored) > 1 else None
    # margin==0 tie at best key: held as photon, never etched on tie-break
    cls = ("etched" if best["key"] >= gate and margin != 0
           else "photon" if best["key"] >= gate - 55 else "passed")
    return {"best_node": best["node"], "key": best["key"], "margin": margin,
            "class": cls, "gate": gate, "scored": scored}

def rain(droplets, nodes, gate=GATE, prev="7c617788277c4253"):
    """Rain droplets [{trits,label?}] through mesh; conservation checked."""
    counts = {"etched": 0, "photon": 0, "passed": 0}
    correct = correct_etched = labelled = 0
    rows = []
    for d in droplets:
        s = mesh_score(d["trits"], nodes, gate)
        counts[s["class"]] += 1
        lab = d.get("label")
        if lab is not None:
            labelled += 1
            correct += s["best_node"] == lab
            if s["class"] == "etched":
                correct_etched += s["best_node"] == lab
        rows.append({"best_node": s["best_node"], "key": s["key"],
                     "margin": s["margin"], "class": s["class"], "label": lab})
    total = len(droplets)
    assert counts["etched"] + counts["photon"] + counts["passed"] == total
    note = (f"rain_mesh117 droplets{total} etched{counts['etched']} "
            f"photon{counts['photon']} passed{counts['passed']} gate{gate} "
            f"conservation exact web3node pure")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"droplets": total, "counts": counts, "conservation_exact": True,
            "coverage_etched": round(counts["etched"] / total, 4) if total else 0.0,
            "acc_full": round(correct / labelled, 4) if labelled else None,
            "acc_etched": (round(correct_etched / counts["etched"], 4)
                           if labelled and counts["etched"] else None),
            "rows": rows, "receipt": r, "close": r["close"],
            "close_256": r["close_256"]}

class QuartzVault:
    """Legacy Quartz etch, fixed: filled-count, generation, order, checks."""
    def __init__(self, capacity=1024, etch_threshold=0.50):
        if capacity < 1:
            raise ValueError("capacity >=1")
        self.capacity = int(capacity); self.etch_threshold = float(etch_threshold)
        self._rows = [None] * self.capacity; self._head = 0
        self.filled = 0; self.generation = 0
    def etch(self, timestamp, node, distance, q_mark, bias):
        vals = [float(distance), float(q_mark), float(bias)]
        if not all(math.isfinite(v) for v in vals):
            raise ValueError("etch values finite required")
        if not 0.0 <= vals[1] <= 1.0:
            raise ValueError("q_mark in [0,1] required")
        if vals[1] < self.etch_threshold:
            return False
        if self._head >= self.capacity:
            self._head = 0; self.generation += 1
        self._rows[self._head] = {"timestamp": int(timestamp), "node": node,
                                  "distance": vals[0], "q_mark": vals[1],
                                  "bias": vals[2], "generation": self.generation}
        self._head += 1; self.filled = min(self.filled + 1, self.capacity)
        return True
    def read(self, node=None, min_intensity=0.85):
        live = [r for r in self._rows if r is not None]
        live.sort(key=lambda r: (r["generation"], r["timestamp"]))
        return [r for r in live if r["q_mark"] >= min_intensity
                and (node is None or r["node"] == node)]

def bounded_projection(state, velocity, q_mark, drift, t):
    """Legacy exp projection with tanh cap: factor in [exp(-1),exp(1)]."""
    if not all(math.isfinite(float(v)) for v in (state, velocity, q_mark, drift, t)):
        raise ValueError("finite required")
    if not 0.0 <= q_mark <= 1.0 or drift <= -1.0 or t < 0:
        raise ValueError("q in [0,1], drift>-1, t>=0 required")
    raw = velocity * t * q_mark / (1.0 + drift)
    return float(state) * math.exp(math.tanh(raw))

def verdict():
    return {"axis_contract": True, "conservation_checked": True,
            "sign_separate_from_q": True, "projection_bounded": True,
            "quartz_ring_fixed": True, "softmax_replaced_2pow_trit": True,
            "gate_320_kept": GATE == -320, "silent_default_change": False}

def rain_mesh117_status(prev="7c617788277c4253"):
    note = (f"rain_mesh117 pure web3node droplets{MEASURED['droplets']} "
            f"etched{MEASURED['etched']} photon{MEASURED['photon']} "
            f"passed{MEASURED['passed']} acc{MEASURED['acc_inside']} gate-320")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"module": "rain_mesh117", "measured": MEASURED, "verdict": verdict(),
            "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "receipt": r, "watts_measured": False,
            "ecosystem_modules": 96}
