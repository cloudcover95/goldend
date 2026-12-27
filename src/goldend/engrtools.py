# SPDX-License-Identifier: MIT
"""JuniorEngrTools internalized: bolt preload/fatigue, structural,
fixed-free FEA. Parity: calculators/bolt_analysis.py preload_calc/
fatigue_check, calculators/structural.py, fea/basic_fea.py beam_fea/
basic_3d_stress. Dropped: blackbox/long-horizon nondeterministic terms
(labelled not_wired, never fabricated), pyarrow/parquet defaults.
Model-agnostic generator, legal-gated by fatigue safety factor."""
from __future__ import annotations
import math
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output

ENGR_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                 "flags": dict(FLAGS), "slot": 8, "plane": "cad",
                 "generator": "callable(context)->floats|trits, model_pull=false"}

def preload_calc(diameter, proof_strength, safety_factor=2.0):
    area = math.pi * (diameter / 2) ** 2
    return {"preload_N": (proof_strength * area) / safety_factor,
            "stress_MPa": proof_strength / safety_factor}

def fatigue_check(alternating_stress, mean_stress, endurance_limit):
    return {"safety_factor": endurance_limit / (alternating_stress + mean_stress)}

def beam_max_stress(moment, section_modulus):
    return moment / section_modulus

def moment_of_inertia_rect(b, h):
    return b * h ** 3 / 12

def fits_and_tolerances(nominal, grade="H7/g6"):
    return {"hole_upper": nominal + 0.015, "shaft_lower": nominal - 0.005}

def suggest_standard(application, constraints=None):
    if "pressure" in application.lower():
        return ["API 650", "ASME BPVC Section VIII"]
    return ["ISO 2768", "Relevant ASTM spec"]

def beam_fea(length, loads, supports, material_props):
    """Single axial element, node0 fixed: u1 = loads[1]*L/(E*A)."""
    if length == 0: raise ValueError("length must be nonzero")
    ea = material_props[0] * material_props[1]
    if ea == 0: raise ValueError("E*A must be nonzero")
    return {"displacements": [0.0, loads[1] * length / ea]}

def basic_3d_stress(geometry, loads, material):
    stress = beam_max_stress(sum(loads), 100)
    return {"max_stress": stress, "safety_factor": material[1] / stress}

def full_analysis(diameter, load, material_props):
    """Deterministic subset only; smart/plan terms not_wired."""
    return {"preload": preload_calc(diameter, material_props[1]),
            "fatigue": fatigue_check(load * 0.3, load * 0.7, material_props[2]),
            "smart_optimization": {"status": "not_wired"},
            "long_horizon_plan": {"status": "not_wired"}}

def inference(diameter=12.0, proof=276.0, prev="0" * 16):
    pre = preload_calc(diameter, proof)
    fat = fatigue_check(1500.0, 3500.0, 310.0)  # safety 310/5000=0.062
    fea = beam_fea(1000.0, [0.0, 1000.0], "fixed-free", [200000.0, 100.0])
    trits = [1 if fat["safety_factor"] >= 1.0 else -1, 1, 0, 1]
    pack = pack_i2s_hex(trits)
    note = f"engr preload={pre['preload_N']:.2f}N stress={pre['stress_MPa']}MPa u1={fea['displacements'][1]}"
    return {"preload": pre, "fatigue": fat, "fea": fea,
            "inertia_rect_10x20": moment_of_inertia_rect(10, 20),
            "i2s_hex": pack, "receipt": gaia_receipt(note, prev, pack)}

def generate_design(generator, alternating=10.0, mean=20.0, endurance=310.0,
                    prev="0" * 16):
    """Any local generator -> 4 trits (load_up, resize, material, hold);
    legal gate: load_up +1 requires fatigue safety_factor >= 1."""
    if not callable(generator): raise ValueError("generator must be a local callable")
    sf = fatigue_check(alternating, mean, endurance)["safety_factor"]
    q = quantize_generator_output(
        generator({"safety_factor": sf, "protocol": ENGR_PROTOCOL}), n=4)
    t = q["trits"]
    legal = not (t[0] == 1 and sf < 1.0)
    note = f"engr generate trits={t} legal={legal} sf={sf:.4f} model_pull=false"
    return {"accepted": legal, "trits": t, "i2s_hex": q["i2s_hex"],
            "receipt": gaia_receipt(note, prev, q["i2s_hex"])}
