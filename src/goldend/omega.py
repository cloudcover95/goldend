# SPDX-License-Identifier: MIT
"""JuniorOmega internalized (read-only parity, repo untouched pending
approval): omega_freq, hysteresis gate, token bucket, Page-Hinkley,
omega jobs allowlist. Dry-run only: ue5_launch/download false, no
gRPC/socket, no SVD. Model-agnostic generator legal-gated."""
from __future__ import annotations
import math
from dataclasses import dataclass
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output

OMEGA_JOBS = ["dash-viewport", "gaia-spine", "terrain-obj", "agi-capsule"]
OMEGA_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
 "flags": dict(FLAGS), "slot": 7, "plane": "cad", "jobs": OMEGA_JOBS,
 "ue5_launch": False, "download": False,
 "generator": "callable(context)->floats|trits, model_pull=false"}

def omega_from_hz(f):
    f = float(f)
    if f < 0: raise ValueError("frequency_hz must be non-negative")
    return 2.0 * math.pi * f
def period_from_omega(w):
    w = float(w)
    if w <= 0: raise ValueError("omega must be positive")
    return 2.0 * math.pi / w
def hz_from_omega(w):
    w = float(w)
    if w < 0: raise ValueError("omega must be non-negative")
    return w / (2.0 * math.pi)
def omega_from_period(t):
    t = float(t)
    if t <= 0: raise ValueError("period_s must be positive")
    return 2.0 * math.pi / t

class HysteresisGate:
    def __init__(self, low, high, initial=False, min_hold=0):
        if not low < high: raise ValueError("low must be strictly less than high")
        if min_hold < 0: raise ValueError("min_hold must be >= 0")
        self.low, self.high = float(low), float(high)
        self.state, self.min_hold, self._held = bool(initial), int(min_hold), min_hold
    def update(self, x):
        self._held += 1
        if self._held > self.min_hold:
            if not self.state and x >= self.high: self.state, self._held = True, 0
            elif self.state and x <= self.low: self.state, self._held = False, 0
        return self.state
    def run(self, xs): return [self.update(x) for x in xs]
def gate(xs, low, high, initial=False, min_hold=0):
    return HysteresisGate(low, high, initial, min_hold).run(xs)
def edges(states):
    return [i for i in range(1, len(states)) if states[i] != states[i-1]]

@dataclass
class TokenBucket:
    capacity: float; refill_rate: float; tokens: float = -1.0; last_ts: float = 0.0
    def __post_init__(self):
        if self.capacity <= 0 or self.refill_rate < 0:
            raise ValueError("capacity must be > 0 and refill_rate >= 0")
        if self.tokens < 0: self.tokens = float(self.capacity)
    def _refill(self, now):
        if now < self.last_ts: raise ValueError("time went backwards")
        self.tokens = min(self.capacity, self.tokens + (now-self.last_ts)*self.refill_rate)
        self.last_ts = now
    def try_consume(self, now, cost=1.0):
        if cost <= 0: raise ValueError("cost must be > 0")
        self._refill(now)
        if self.tokens >= cost: self.tokens -= cost; return True
        return False
    def wait_time(self, now, cost=1.0):
        self._refill(now)
        if self.tokens >= cost: return 0.0
        if self.refill_rate == 0: return float("inf")
        return (cost-self.tokens)/self.refill_rate

@dataclass
class PageHinkley:
    delta: float = 0.005; threshold: float = 50.0; alpha: float = 1.0
    def __post_init__(self):
        if self.threshold <= 0: raise ValueError("threshold must be positive")
        if not 0 < self.alpha <= 1: raise ValueError("alpha must be in (0, 1]")
        self.reset()
    def reset(self): self.n, self.mean, self.cum, self.cum_min = 0, 0.0, 0.0, 0.0
    def update(self, x):
        self.n += 1; self.mean += (x-self.mean)/self.n
        self.cum = self.alpha*self.cum + (x-self.mean-self.delta)
        self.cum_min = min(self.cum_min, self.cum)
        return (self.cum-self.cum_min) > self.threshold

def omega_job(job, prev="0"*16):
    """Allowlisted dry-run job; anything else rejected, never launched."""
    if job not in OMEGA_JOBS:
        return {"job": job, "accepted": False, "reason": "not_allowlisted",
                "ue5_launch": False, "download": False}
    pack = pack_i2s_hex([1, 0, -1, OMEGA_JOBS.index(job)-1])
    note = f"omega job {job} dry-run ue5=false download=false"
    return {"job": job, "accepted": True, "dry_run": True,
            "ue5_launch": False, "download": False, "i2s_hex": pack,
            "receipt": gaia_receipt(note, prev, pack)}

def inference(signal=(0,0.6,0.4,0.6,1.0,0.6,0.4,0.6,0.1,0.0), hz=1.0,
              job="agi-capsule", generator=None, prev="0"*16):
    states = gate(signal, low=0.2, high=0.9)
    ph = PageHinkley(delta=0.005, threshold=20.0)
    alarm = any(ph.update(1.0) for _ in range(200))
    hit = next((i for i in range(200) if ph.update(5.0)), None)
    accepted, trits = True, [1, 1, 0, -1]
    if generator is not None:
        if not callable(generator): raise ValueError("generator must be local callable")
        q = quantize_generator_output(generator({"protocol": OMEGA_PROTOCOL}), n=4)
        trits = q["trits"]; accepted = trits[3] != 1  # ue5 trit locked
    pack = pack_i2s_hex(trits)
    note = f"omega hz={hz} states={sum(states)} job={job} ue5=false accepted={accepted}"
    return {"omega_rad_s": omega_from_hz(hz), "period_s": period_from_omega(omega_from_hz(hz)),
            "gate_states": states, "gate_edges": edges(states),
            "page_hinkley": {"false_alarm": alarm, "shift_hit": hit},
            "job": omega_job(job, prev), "accepted": accepted, "trits": trits,
            "i2s_hex": pack, "receipt": gaia_receipt(note, prev, pack)}
