# SPDX-License-Identifier: MIT
"""JuniorDrive internalized: trit kinematic core, FSD config branches,
model router profiles. Parity: core/trit_kinematic.py (Winsor-P95 gamma
= mean min(|v|,cap), thresh 0.5*gamma, gaia codes LSB-first),
core/fsd_config.py, core/router.py. Sim only, no vehicle/socket.
Model-agnostic generator, legal-gated by collision horizon."""
from __future__ import annotations
import math
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output

PROFILES = {
    "T4_ship": {"precision": "ternary-1.58", "max": "ticket"},
    "T0_m6": {"precision": "ternary-1.58", "max": "kernel+local-gguf"},
    "T1_spark": {"precision": "fine-tune-latch", "max": "not-70B-pretrain"},
}
BRANCHES = {"A": (0.90, 1.5), "B": (0.95, 1.0), "C": (0.85, 2.5)}
DRIVE_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                  "flags": dict(FLAGS), "slot": 17, "plane": "cad",
                  "sim_only": True,
                  "generator": "callable(context)->floats|trits, model_pull=false"}

def route(hardware="T4_ship"):
    return PROFILES.get(hardware, PROFILES["T4_ship"])

class DriveConfig:
    def __init__(self, branch="C"):
        self.branch = branch
        self.reset_to_defaults()
    def reset_to_defaults(self):
        self.q_threshold, self.z_safe = BRANCHES.get(self.branch, BRANCHES["C"])
    def update(self, params):
        self.q_threshold = float(params.get("q", self.q_threshold))
        self.z_safe = float(params.get("z_safe", self.z_safe))

def winsor_p95_i2s(values):
    vals = [float(v) for v in values]
    pad = (4 - (len(vals) % 4)) % 4
    if pad: vals.extend([0.0] * pad)
    n = len(vals)
    if n == 0: return {"gamma": 0.0, "i2s_hex": "", "active": 0, "total": 0}
    abs_sorted = sorted(abs(v) for v in vals)
    cap = abs_sorted[int((n - 1) * 0.95)]
    gamma = sum(min(abs(v), cap) for v in vals) / float(n)
    packed = bytearray(n // 4); active = 0
    if gamma >= 1e-9:
        thresh = 0.5 * gamma
        for b in range(n // 4):
            acc = 0
            for k in range(4):
                x = max(-cap, min(cap, vals[(b << 2) + k]))
                code = 1 if x > thresh else (2 if x < -thresh else 0)
                if code: active += 1
                acc |= code << (k << 1)
            packed[b] = acc
    return {"gamma": round(gamma, 6), "i2s_hex": bytes(packed).hex(),
            "active": active, "total": n}

def structural_score(pack):
    if pack["total"] == 0: return 0.0
    return round(pack["active"] / pack["total"], 4)

def kinematic_fold(velocity):
    if len(velocity) < 5: return 0.0
    mean = sum(velocity) / len(velocity)
    var = sum((v - mean) ** 2 for v in velocity) / len(velocity)
    return round(math.sqrt(var) / (abs(mean) + 1e-9), 4)

def collision_horizon(z_score, current_speed, q_threshold=0.85, target_speed=5.0):
    delta = max(current_speed - target_speed, 0.0)
    a_hat = (delta / max(target_speed, 1e-9)) + 0.1
    q_mark = 1.0 - math.exp(-(abs(z_score) * a_hat))
    return {"q_mark": round(q_mark, 4), "horizon_breach": q_mark >= q_threshold}

def ingest_scan(scan, velocity, q_threshold=0.85):
    pack = winsor_p95_i2s(scan)
    mean_v = sum(velocity) / max(len(velocity), 1)
    var = sum((v - mean_v) ** 2 for v in velocity) / max(len(velocity), 1)
    z = mean_v / (math.sqrt(var) + 1e-9)
    horizon = collision_horizon(z, mean_v, q_threshold)
    return {"i2s_hex": pack["i2s_hex"], "gamma": pack["gamma"],
            "structural_score": structural_score(pack),
            "mesh_fold": kinematic_fold(velocity),
            "q_mark": horizon["q_mark"],
            "horizon_breach": horizon["horizon_breach"],
            "protocol": PROTOCOL, "backend": "juniorcloud_trit"}

def inference(scan=None, velocity=None, branch="C", prev="0" * 16):
    scan = scan or [0.0, 1.0, -1.0, 0.5, -0.5, 2.0, -2.0, 0.25]
    velocity = velocity or [5.0, 5.2, 4.8, 5.1, 4.9, 5.0]
    cfg = DriveConfig(branch)
    r = ingest_scan(scan, velocity, cfg.q_threshold)
    trits = [0 if r["horizon_breach"] else 1, 1, 0, -1]
    pack = pack_i2s_hex(trits)
    note = f"drive q={r['q_mark']} breach={r['horizon_breach']} branch={branch} sim=true"
    return {**r, "config": {"q_threshold": cfg.q_threshold, "z_safe": cfg.z_safe},
            "route": route(), "i2s_hex": pack,
            "receipt": gaia_receipt(note, prev, pack)}

def generate_drive(generator, scan=None, velocity=None, prev="0" * 16):
    """Any local generator -> 4 trits (accelerate, steer, brake, hold);
    legal gate: accelerate +1 requires no horizon breach."""
    if not callable(generator): raise ValueError("generator must be a local callable")
    r = inference(scan, velocity, prev=prev)
    q = quantize_generator_output(
        generator({"q_mark": r["q_mark"], "breach": r["horizon_breach"],
                   "protocol": DRIVE_PROTOCOL}), n=4)
    t = q["trits"]
    legal = not (t[0] == 1 and r["horizon_breach"])
    note = f"drive generate trits={t} legal={legal} sim=true model_pull=false"
    return {"accepted": legal, "trits": t, "i2s_hex": q["i2s_hex"],
            "receipt": gaia_receipt(note, prev, q["i2s_hex"])}
