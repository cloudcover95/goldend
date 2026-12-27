# SPDX-License-Identifier: MIT
"""JuniorCoach internalized: Karvonen zones, readiness, ACWR, monotony,
taper, sweat rate. Parity: backend/hr_zones.py, mvp/readiness.py,
mvp/training_load.py, training_monotony.py, taper_planner.py,
mvp/sweat_rate.py (exact formulas). Model-agnostic generator proposes
session trits, legal-gated by readiness/ACWR; never repaired."""
from __future__ import annotations
import math
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output

ZONES = [("Z1 recovery", .50, .60), ("Z2 endurance", .60, .70),
         ("Z3 tempo", .70, .80), ("Z4 threshold", .80, .90), ("Z5 max", .90, 1.0)]
COACH_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                  "flags": dict(FLAGS), "slot": 4, "plane": "vault",
                  "generator": "callable(context)->floats|trits, model_pull=false"}

def estimate_max_hr(age):
    if age <= 0: raise ValueError("age must be positive")
    return 208.0 - 0.7 * age

def karvonen(max_hr, rest_hr, intensity):
    if not 0.0 <= intensity <= 1.0: raise ValueError("intensity must be within [0, 1]")
    if rest_hr <= 0 or max_hr <= rest_hr: raise ValueError("need 0 < rest_hr < max_hr")
    return rest_hr + intensity * (max_hr - rest_hr)

def zone_table(max_hr, rest_hr):
    return {n: (round(karvonen(max_hr, rest_hr, lo)), round(karvonen(max_hr, rest_hr, hi)))
            for n, lo, hi in ZONES}

def zone_for(hr, max_hr, rest_hr):
    frac = (hr - rest_hr) / (max_hr - rest_hr)
    if frac < ZONES[0][1]: return "below Z1"
    for n, lo, hi in ZONES:
        if lo <= frac < hi: return n
    return ZONES[-1][0]

def readiness_score(sleep_hours, resting_hr, baseline_hr, wellness,
                    weights=(0.4, 0.35, 0.25)):
    if sleep_hours < 0: raise ValueError("hours must be non-negative")
    if resting_hr <= 0 or baseline_hr <= 0: raise ValueError("heart rates must be positive")
    if not 1.0 <= wellness <= 5.0: raise ValueError("rating must be between 1 and 5")
    s = max(0.0, min(100.0, sleep_hours / 8.0 * 100.0))
    d = resting_hr - baseline_hr
    r = max(0.0, min(100.0, 100.0 - 5.0 * d if d >= 0 else 100.0 + 2.5 * (-d)))
    w = (wellness - 1.0) / 4.0 * 100.0
    tw = sum(weights)
    if tw <= 0: raise ValueError("weights must sum to a positive value")
    return (weights[0] * s + weights[1] * r + weights[2] * w) / tw

def readiness_label(score):
    return "rest" if score < 40 else "easy" if score < 60 else "train" if score < 80 else "push"

def session_load(rpe, minutes):
    if not 0 <= rpe <= 10: raise ValueError("rpe must be between 0 and 10")
    if minutes < 0: raise ValueError("minutes must be non-negative")
    return float(rpe) * float(minutes)

def acwr(daily_loads, acute=7, chronic=28):
    if acute <= 0 or chronic <= 0 or acute > chronic:
        raise ValueError("need 0 < acute <= chronic")
    loads = [float(x) for x in daily_loads]
    cm = sum(loads[-chronic:]) / len(loads[-chronic:]) if loads else 0.0
    if cm == 0: return 0.0
    am = sum(loads[-acute:]) / len(loads[-acute:])
    return am / cm

def acwr_zone(ratio):
    return "under" if ratio < 0.8 else "sweet" if ratio <= 1.3 else "caution" if ratio <= 1.5 else "danger"

def monotony(daily_loads):
    xs = [float(x) for x in daily_loads]
    if not xs: raise ValueError("daily_loads must not be empty")
    if any(x < 0 for x in xs): raise ValueError("loads must be non-negative")
    m = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs))
    return (0.0 if m == 0 else float("inf")) if sd == 0 else m / sd

def strain(daily_loads):
    total = sum(daily_loads)
    return 0.0 if total == 0 else total * monotony(daily_loads)

def taper_plan(base_load, days, reduction=0.4, tau_frac=0.5):
    if base_load < 0: raise ValueError("base_load must be >= 0")
    if days < 1: raise ValueError("days must be >= 1")
    if not 0.0 <= reduction < 1.0: raise ValueError("reduction must be in [0, 1)")
    if tau_frac <= 0: raise ValueError("tau_frac must be > 0")
    if days == 1: return [base_load * (1.0 - reduction)]
    tau = tau_frac * days
    end = 1.0 - math.exp(-(days - 1) / tau)
    return [base_load * (1.0 - reduction * ((1.0 - math.exp(-d / tau)) / end if end else 0.0))
            for d in range(days)]

def sweat_rate_l_per_h(pre_kg, post_kg, intake_l, duration_h, urine_l=0.0):
    if duration_h <= 0: raise ValueError("duration_h must be positive")
    if pre_kg <= 0 or post_kg <= 0: raise ValueError("weights must be positive")
    if intake_l < 0 or urine_l < 0: raise ValueError("fluid volumes cannot be negative")
    return max((pre_kg - post_kg) + intake_l - urine_l, 0.0) / duration_h

def inference(sleep_hours=8.0, resting_hr=50.0, baseline_hr=50.0, wellness=5.0,
              daily_loads=None, max_hr=200.0, rest_hr=60.0, prev="0" * 16):
    loads = list(daily_loads) if daily_loads is not None else [100.0] * 28
    score = readiness_score(sleep_hours, resting_hr, baseline_hr, wellness)
    ratio = acwr(loads)
    trits = [1 if score >= 60 else -1 if score < 40 else 0,
             1 if acwr_zone(ratio) == "sweet" else -1 if ratio > 1.5 else 0,
             1, 0]
    pack = pack_i2s_hex(trits)
    note = f"coach readiness={score:.2f} label={readiness_label(score)} acwr={ratio:.4f} zone={acwr_zone(ratio)}"
    return {"readiness": score, "label": readiness_label(score), "acwr": ratio,
            "acwr_zone": acwr_zone(ratio), "zones": zone_table(max_hr, rest_hr),
            "monotony": monotony(loads[-7:]), "i2s_hex": pack,
            "receipt": gaia_receipt(note, prev, pack)}

def generate_session(generator, readiness=100.0, ratio=1.0, prev="0" * 16):
    """Any local generator -> 4 trits (intensity, duration, zone, taper);
    legal gate: push (+1 intensity) requires readiness>=60 and acwr<=1.3."""
    if not callable(generator): raise ValueError("generator must be a local callable")
    q = quantize_generator_output(
        generator({"readiness": readiness, "acwr": ratio, "protocol": COACH_PROTOCOL}), n=4)
    t = q["trits"]
    legal = not (t[0] == 1 and (readiness < 60 or ratio > 1.3))
    note = f"coach generate trits={t} legal={legal} readiness={readiness} model_pull=false"
    return {"accepted": legal, "trits": t, "i2s_hex": q["i2s_hex"],
            "receipt": gaia_receipt(note, prev, q["i2s_hex"])}
