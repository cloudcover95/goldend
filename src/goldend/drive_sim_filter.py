# SPDX-License-Identifier: MIT
"""JuniorDrive zero-SVD trit-pack simulation filter (pack102).

Own implementation from the STARS context Cloud supplied 2026-12-27:
dim64 spatial-kinematic folding (32 sectors + 16 disparity + 16 kinematic/
temporal), prune80 decimation stability, cross-modal FDS, online early-exit
episode pruning, exact energy-bound batch episode scoring, ham novelty
dedupe. No SVD anywhere (JUNIOR_SVD=0 doctrine), no Web3/fin imports
(sterile kinematic boundary), registry28 canonical (Land26/Sea27/goldend28;
draft 25/no-sea text stale). ham is trit-position distance, NOT popcnt(a^b)
(+1 vs -1 differs in 2 bits but 1 position; pack101 correction).
Thresholds are labelled operating picks, quality on real JuniorDrive logs
is unproven here -- bench is synthetic + landsea-sim labelled.
"""
from __future__ import annotations
import hashlib, json, math
from typing import Any, Dict, List, Sequence
from .core import PROTOCOL, RATE, BIND, FLAGS, junior_absmean, pack_i2s_hex

DIM = 64
PRUNE80_HOLDS = 0.72      # operating pick from supplied context, unproven on real logs
FDS_LATE = 0.45           # operating pick, unproven on real logs
STALL_VEL = 0.05
REGISTRY = {"slots": 28, "pin_live": 22, "land": 26, "sea": 27, "goldend": 28}

def _finite(xs: Sequence[float]) -> List[float]:
    out = []
    for x in xs:
        v = float(x)
        if not math.isfinite(v):
            raise ValueError("non_finite_input_rejected_not_repaired")
        out.append(v)
    return out

def sectorize(beams: Sequence[float], sectors: int = 32) -> List[float]:
    """Mean range per angular sector; empty sector = max range (open)."""
    b = _finite(beams)
    if not b:
        raise ValueError("empty_beams")
    hi = max(b) or 1.0
    out = []
    for s in range(sectors):
        lo, hi_i = s * len(b) // sectors, max(s * len(b) // sectors + 1, (s + 1) * len(b) // sectors)
        chunk = b[lo:hi_i]
        out.append(sum(chunk) / len(chunk) if chunk else hi)
    return out

def fold_state(beams: Sequence[float], kinematics: Sequence[float],
               prev_kinematics: Sequence[float] | None = None) -> Dict[str, Any]:
    """64 floats -> junior_absmean trits. Layout 32 sector + 16 disparity
    (adjacent sector diffs, centred) + 8 kinematic + 8 temporal deltas."""
    sec = sectorize(beams, 32)
    centre = sum(sec) / len(sec)
    disparity = [sec[2 * k + 1] - sec[2 * k] for k in range(16)]
    kin = _finite(kinematics)
    kin = (kin + [0.0] * 8)[:8]
    prev = _finite(prev_kinematics) if prev_kinematics is not None else kin
    prev = (prev + [0.0] * 8)[:8]
    vec = [s - centre for s in sec] + disparity + kin + [a - b for a, b in zip(kin, prev)]
    assert len(vec) == DIM
    packed = junior_absmean(vec)
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND, "dim": DIM,
            "vec": vec, "trits": packed["trits"], "i2s_hex": packed["i2s_hex"],
            "i2s_hex_ms": packed["i2s_hex_ms"], "energy": packed["energy"],
            "zero_fraction": packed["trits"].count(0) / DIM,
            "svd_removed": True, "flags": {k: FLAGS[k] for k in
            ("mint", "socket", "fetch", "model_pull", "ue5_launch", "ml_kem")}}

def trit_ham(a: Sequence[int], b: Sequence[int]) -> int:
    if len(a) != len(b):
        raise ValueError("ham_length_mismatch")
    return sum(1 for x, y in zip(a, b) if int(x) != int(y))

def prune80_stability(beams: Sequence[float], kinematics: Sequence[float],
                      phase: int = 0) -> Dict[str, Any]:
    """Retain beams i%5==phase (20%), refold, stability=1-ham_trit/DIM."""
    b = _finite(beams)
    kept = [v for i, v in enumerate(b) if i % 5 == phase % 5]
    if not kept:
        raise ValueError("decimation_empty")
    full = fold_state(b, kinematics)
    dec = fold_state(kept, kinematics)
    ham = trit_ham(full["trits"], dec["trits"])
    s = 1.0 - ham / DIM
    return {"stability": s, "ham": ham, "dim": DIM,
            "verdict": "HOLDS" if s >= PRUNE80_HOLDS else "DRIFT",
            "threshold": PRUNE80_HOLDS, "retained": len(kept), "beams": len(b)}

def fds(lidar_trits: Sequence[int], radar_trits: Sequence[int]) -> Dict[str, Any]:
    """Feature disagreement score in [0,1]; >=FDS_LATE -> late fusion."""
    if len(lidar_trits) != DIM or len(radar_trits) != DIM:
        raise ValueError("fds_dim64_required")
    score = trit_ham(lidar_trits, radar_trits) / DIM
    late = score >= FDS_LATE
    return {"fds": score, "fusion": "LATE_LEVEL" if late else "MID_LEVEL",
            "speed_scale": 0.78 if late else 1.0, "threshold": FDS_LATE}

class EpisodeFilter:
    """Online early-exit: sustained stall / collision horizon / manifold
    collapse. Stateful counters; reset per episode."""
    def __init__(self, stall_k: int = 30, drift_k: int = 10):
        self.stall_k, self.drift_k = stall_k, drift_k
        self._stall = self._drift = 0
        self._prev_trits: List[int] | None = None
        self.steps = 0
    def step(self, *, vel: float, clearance: float, q_mark: float,
             stability: float, trits: Sequence[int]) -> Dict[str, Any]:
        self.steps += 1
        self._stall = self._stall + 1 if abs(float(vel)) < STALL_VEL else 0
        jepa_ham = (trit_ham(self._prev_trits, trits) / DIM
                    if self._prev_trits is not None else 0.0)
        self._prev_trits = list(trits)
        collapsed = stability < PRUNE80_HOLDS and jepa_ham > 0.25
        self._drift = self._drift + 1 if collapsed else 0
        reason = None
        if self._stall >= self.stall_k:
            reason = "STALL_LOOP"
        elif clearance <= 0.0 or (q_mark >= 0.85 and clearance < 0.5):
            reason = "COLLISION_HORIZON"
        elif self._drift >= self.drift_k:
            reason = "MANIFOLD_COLLAPSE"
        return {"terminate": reason is not None, "reason": reason,
                "steps": self.steps, "stall_run": self._stall,
                "drift_run": self._drift, "jepa_ham_frac": jepa_ham}

def episode_signature(trits: Sequence[int]) -> Dict[str, Any]:
    t = [max(-1, min(1, int(x))) for x in trits]
    return {"trits": t, "i2s_hex": pack_i2s_hex(t, "gaia"),
            "energy": sum(abs(x) for x in t), "dim": len(t),
            "zero_fraction": t.count(0) / max(1, len(t))}

def batch_episode_topk(golden: Sequence[int], episodes: Sequence[Sequence[int]],
                       min_dot: int, top_k: int) -> Dict[str, Any]:
    """Exact zero-FN energy bound min(Eq,Er)<min_dot prune, then dot.
    Tie-break higher dot, lower index (matches C11 pack101 kernel)."""
    g = episode_signature(golden)
    hits, evaluated, pruned = [], 0, 0
    for i, ep in enumerate(episodes):
        e = episode_signature(ep)
        if min(g["energy"], e["energy"]) < min_dot:
            pruned += 1
            continue
        evaluated += 1
        dot = sum(a * b for a, b in zip(g["trits"], e["trits"]))
        if dot >= min_dot:
            hits.append({"index": i, "dot": dot,
                         "ham": trit_ham(g["trits"], e["trits"])})
    hits.sort(key=lambda h: (-h["dot"], h["index"]))
    return {"hits": hits[:top_k], "evaluated": evaluated, "pruned": pruned,
            "rows": len(episodes), "zero_false_negative": True}

def novelty_dedupe(episodes: Sequence[Sequence[int]], min_ham: int = 8) -> Dict[str, Any]:
    kept: List[int] = []
    for i, ep in enumerate(episodes):
        if all(trit_ham(ep, episodes[j]) >= min_ham for j in kept):
            kept.append(i)
    return {"kept": kept, "dropped": len(episodes) - len(kept),
            "min_ham": min_ham}

def archive_layout(zero_fraction: float) -> str:
    """Cold archive layout by sparsity (hysteresis band labelled)."""
    if zero_fraction > 0.85:
        return "csr"
    if zero_fraction >= 0.40:
        return "bitcos"
    if zero_fraction <= 0.375:
        return "base243"
    return "hysteresis_keep_previous"

def status() -> Dict[str, Any]:
    body = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND, "dim": DIM,
            "registry": REGISTRY, "svd_removed": True,
            "thresholds": {"prune80_holds": PRUNE80_HOLDS, "fds_late": FDS_LATE,
                           "stall_vel": STALL_VEL},
            "flags": {k: FLAGS[k] for k in
                      ("mint", "socket", "fetch", "model_pull", "ue5_launch", "ml_kem")},
            "watts_measured": False}
    body["close_256"] = hashlib.sha256(
        json.dumps(body, sort_keys=True).encode()).hexdigest()
    body["close"] = body["close_256"][:16]
    return body
