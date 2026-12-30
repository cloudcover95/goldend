# SPDX-License-Identifier: MIT
"""JuniorDeck math + inference contained in Goldend.

Parity sources (JuniorHome):
- web3node/trit_wave.py  clip(0.33), pack_wave sin+drift, sha3 ticket
- web3node/deck_port.py  analog_ok(cv,z), gate 6-vote AND
- config/deck_port.toml  analog +-5V CV, 2Vpp audio, 10k ohm, 48kHz; mech 24/18/19.05
- ui/deck.html           80 cells (16 pads + 64 keys) cycle -1->0->+1, dual I2_S,
                         gamma sliders thr/filter/clock/mix, eff thr 0.5*gamma,
                         golden wave seed sin(n*2.399963) thr 0.5, ET calendar
Goldend: goldend-osai-omega/1, rate 0.05, loopback, flags false, gaia I2_S
internal + MS export only. I2_S is a note, not a KEM/address.
"""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, junior_absmean, gaia_receipt

CELLS = 80; PADS = 16; KEYS = 64
CV_V = (-5.0, 5.0); AUDIO_VPP = 2.0; Z_OHM = 10_000.0; SAMPLE_HZ = 48_000
PAD_PITCH_MM = 24.0; PAD_DIA_MM = 18.0; KEY_PITCH_MM = 19.05
PIN_PITCH_MM = 2.54; PIN_ROWS = 2; PIN_COLS = 8
CALENDAR_ET = [("07:05","QuantLock","quant lock window 07:05-09:05 Indianapolis"),
               ("08:00","FSD","drive / field systems"),
               ("12:00","PinSync","registry pin sync, 25 pins"),
               ("13:00","T67","juniorctl T67+ slice"),
               ("16:45","Audit","daily audit; Flagstaff 6-vote")]

def clip(x: float) -> int:
    """trit_wave.clip parity: threshold 0.33."""
    return 1 if x > 0.33 else -1 if x < -0.33 else 0

def pack_wave(n: int = 48, drift: float = 0.15) -> dict:
    """trit_wave.pack_wave parity: sin(2pi i/16)+drift*sin(2pi i/7) -> clip."""
    seq = [clip(math.sin(2*math.pi*i/16) + drift*math.sin(2*math.pi*i/7)) for i in range(n)]
    raw = ",".join(str(t) for t in seq).encode()
    return {"n": n, "trits": seq, "gamma_drift": drift,
            "sha3": hashlib.sha3_256(raw).hexdigest()[:16], "trit_mcu": False}

def analog_ok(cv: float, z_ohm: float, audio_vpp: float = AUDIO_VPP,
              sample_hz: int = SAMPLE_HZ) -> bool:
    """deck_port.analog_ok parity (cv,z) extended with toml audio/clock bounds.
    Defaults pass, so analog_ok(cv,z) == JuniorHome exactly."""
    return (-5.0 <= cv <= 5.0 and 1.0 <= z_ohm <= 100_000.0
            and 0.0 <= audio_vpp <= AUDIO_VPP and sample_hz == SAMPLE_HZ)

def gate(votes) -> bool:
    """deck_port.gate parity: Flagstaff 6-vote AND."""
    return len(votes) == 6 and all(votes)

class Deck:
    """80-cell trit field: 16 pads + 64 keys, deck.html logic."""
    def __init__(self):
        self.cells = [0]*CELLS
        self.gamma = {"threshold": 0.5, "filter": 0.5, "clock": 0.5, "mix": 0.5}
    def cycle(self, i: int) -> int:
        # deck.html: -1 -> 0 -> +1 -> -1
        self.cells[i] = { -1: 0, 0: 1, 1: -1 }[self.cells[i]]
        return self.cells[i]
    def set(self, i: int, t: int): self.cells[i] = max(-1, min(1, int(t)))
    def clear(self): self.cells = [0]*CELLS
    def seed_wave(self):
        # deck.html golden wave: sin(n*2.399963), thr 0.5
        for n in range(CELLS):
            s = math.sin(n*2.399963)
            self.cells[n] = 1 if s > 0.5 else -1 if s < -0.5 else 0
        return self.pack()
    def set_gamma(self, name: str, v: float) -> float:
        if name not in self.gamma: raise ValueError(name)
        self.gamma[name] = max(0.0, min(1.0, float(v)))
        return self.gamma[name]
    @property
    def eff_threshold(self) -> float:
        return 0.5*self.gamma["threshold"]  # deck.html gEff = 0.5*v
    def pack(self) -> dict:
        pos = sum(t == 1 for t in self.cells); neg = sum(t == -1 for t in self.cells)
        return {"cells": CELLS, "bytes": CELLS//4,
                "i2s_hex": pack_i2s_hex(self.cells, "gaia"),
                "i2s_hex_ms": pack_i2s_hex(self.cells, "ms"),
                "pos": pos, "neg": neg, "zero": CELLS-pos-neg,
                "energy": pos+neg, "mean": (pos-neg)/CELLS}

def calendar_next(hhmm: str) -> dict:
    """Next ET slot at/after hhmm (strict HH:MM), wraps to first slot."""
    h, m = hhmm.split(":"); h, m = int(h), int(m)
    if not (0 <= h <= 23 and 0 <= m <= 59): raise ValueError(hhmm)
    now = h*60+m
    for t, name, role in CALENDAR_ET:
        th, tm = map(int, t.split(":"))
        if th*60+tm >= now:
            return {"et": t, "slot": name, "role": role, "quant_lock": name == "QuantLock"}
    t, name, role = CALENDAR_ET[0]
    return {"et": t, "slot": name, "role": role, "quant_lock": False, "next_day": True}

def quant_locked(hhmm: str) -> bool:
    h, m = map(int, hhmm.split(":"))
    return 7*60+5 <= h*60+m < 9*60+5

def infer(deck: Deck, cv: float = 0.0, z_ohm: float = Z_OHM,
          prev: str = "0000000000000000") -> dict:
    """Inference adapter: analog gate -> wave+field trit pack -> junior_absmean
    score -> Goldend receipt. Deterministic, loopback, no model pull."""
    ok = analog_ok(cv, z_ohm)
    wave = pack_wave(drift=deck.gamma["mix"]*0.3)
    field = deck.pack()
    score = junior_absmean([float(t) for t in deck.cells])
    votes = [ok, not analog_ok(99.0, z_ohm), not analog_ok(cv, 0.0),
             len(wave["sha3"]) == 16 and wave["n"] == len(wave["trits"]),
             pack_wave(drift=deck.gamma["mix"]*0.3)["sha3"] == wave["sha3"],
             gate([True]*6) and not gate([True]*5+[False])]
    staff = gate(votes)
    receipt = gaia_receipt(f"juniordeck infer energy={field['energy']} analog_ok={ok}",
                           prev=prev, pack_hex=field["i2s_hex"])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND, "flags": dict(FLAGS),
            "analog_ok": ok, "flagstaff": staff, "votes": votes,
            "wave_sha3": wave["sha3"], "field": field,
            "gamma": dict(deck.gamma), "eff_threshold": deck.eff_threshold,
            "score_energy": score["energy"], "receipt": receipt,
            "live": False, "trit_mcu": False, "ml_kem": False, "ue5_launch": False}
