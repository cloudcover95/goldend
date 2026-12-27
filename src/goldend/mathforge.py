# SPDX-License-Identifier: MIT
"""MathForge: sceneforge cloned as a math-inference core.

SceneForge maps imported GIS -> StoneField 96 -> junior_absmean trits
-> JuniorDrive LOD scaling -> mesh parity -> legal gate. MathForge is
the same architecture with the domain swapped: analytic math fields
f(x,y) over the StoneField 12x8 domain -> identical filter/scaling/
mesh/legal machinery (imported from sceneforge, parity by construction)
-> deterministic JuniorLLM training records + held-out trit inference.

Purpose: training data for the in-house JuniorLLM. Each record is a
supervised example: context = function family + coefficients + visible
trit cells (deterministic mask), target = full 96-trit field + I2_S
hex, rendered as JSONL with a trainable text field. Split train/val is
hash-deterministic, receipt-chained, no leakage of val into train by
construction (disjoint coefficient seeds). Synthetic analytic data,
labelled synthetic; not a claim about real-world math corpora.

Inference: any local callable(context)->floats|trits (model-agnostic,
model_pull=false) predicts the field; scored exact trit accuracy,
hamming, and the integer scorer 11*dot-9*ham (dim96 gate scaled).
Baselines labelled: zero-field, persistence (visible mean trit),
analytic oracle (upper bound, not a model).
"""
from __future__ import annotations
import hashlib, json, math
from .core import PROTOCOL, RATE, BIND, FLAGS, junior_absmean, pack_i2s_hex, gaia_receipt
from . import sceneforge as sf

GRID_W, GRID_H = sf.GRID_W, sf.GRID_H
CELLS = GRID_W * GRID_H
FAMILIES = ("fourier", "poly", "gaussian", "decay", "rational")
MATH_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                 "flags": dict(FLAGS), "surface": "mathforge-math-inference",
                 "clone_of": "sceneforge", "training_data": "juniorllm-jsonl",
                 "synthetic": True, "fetch": False, "model_pull": False}


def _coeffs(family, seed):
    """Deterministic coefficients from hash seed; ranges keep fields
    bounded/smooth enough for the slope legal gate."""
    h = hashlib.sha256(f"mathforge:{family}:{seed}".encode()).digest()
    u = [int.from_bytes(h[i*4:(i+1)*4], "big") / 2**32 for i in range(6)]
    if family == "fourier":
        return {"a": 0.5 + u[0], "fx": 0.5 + 1.5*u[1], "fy": 0.5 + 1.5*u[2],
                "px": 6.283*u[3], "py": 6.283*u[4], "b": u[5] - 0.5}
    if family == "poly":
        return {"c0": u[0]-0.5, "cx": u[1]-0.5, "cy": u[2]-0.5,
                "cxx": (u[3]-0.5)*0.6, "cyy": (u[4]-0.5)*0.6,
                "cxy": (u[5]-0.5)*0.6}
    if family == "gaussian":
        return {"a": 0.8 + u[0], "mx": u[1]*2-1, "my": u[2]*2-1,
                "sx": 0.35 + 0.5*u[3], "sy": 0.35 + 0.5*u[4], "b": u[5]*0.4-0.2}
    if family == "decay":
        return {"a": 0.8 + u[0], "kx": 0.4 + u[1], "ky": 0.4 + u[2],
                "px": u[3]-0.5, "py": u[4]-0.5, "b": u[5]-0.5}
    if family == "rational":
        return {"a": 0.6 + u[0], "mx": u[1]*1.6-0.8, "my": u[2]*1.6-0.8,
                "k": 0.25 + 0.5*u[3], "cx": (u[4]-0.5)*0.4, "b": u[5]*0.4-0.2}
    raise ValueError(f"unknown math family {family!r}")


def evaluate(family, coeffs, x, y):
    c = coeffs
    if family == "fourier":
        return c["a"]*math.sin(c["fx"]*x + c["px"])*math.cos(c["fy"]*y + c["py"]) + c["b"]
    if family == "poly":
        return (c["c0"] + c["cx"]*x + c["cy"]*y + c["cxx"]*x*x
                + c["cyy"]*y*y + c["cxy"]*x*y)
    if family == "gaussian":
        return c["a"]*math.exp(-((x-c["mx"])**2/(2*c["sx"]**2)
                                 + (y-c["my"])**2/(2*c["sy"]**2))) + c["b"]
    if family == "decay":
        return c["a"]*math.exp(-c["kx"]*abs(x-c["px"]) - c["ky"]*abs(y-c["py"])) + c["b"]
    if family == "rational":
        return c["a"]/((x-c["mx"])**2 + (y-c["my"])**2 + c["k"]) + c["cx"]*x + c["b"]
    raise ValueError(f"unknown math family {family!r}")


def import_math_spec(spec):
    """Math spec dict/JSON {family, seed} or {family, coeffs} -> field.
    Clone of sceneforge.import_gis_geojson: validated, no fetch."""
    if isinstance(spec, (str, bytes)):
        spec = json.loads(spec)
    if not isinstance(spec, dict) or spec.get("family") not in FAMILIES:
        raise ValueError(f"math spec family must be one of {FAMILIES}")
    family = spec["family"]
    coeffs = spec.get("coeffs") or _coeffs(family, int(spec.get("seed", 0)))
    coeffs = {k: float(v) for k, v in coeffs.items()}
    if not all(math.isfinite(v) for v in coeffs.values()):
        raise ValueError("coeffs not finite")
    cells = []
    for gy in range(GRID_H):
        for gx in range(GRID_W):
            x = gx/(GRID_W-1)*2-1; y = gy/(GRID_H-1)*2-1
            v = evaluate(family, coeffs, x, y)
            if not math.isfinite(v):
                raise ValueError("field not finite")
            cells.append(round(v, 6))
    return {"family": family, "coeffs": coeffs, "cells": cells,
            "grid": [GRID_W, GRID_H], "coverage": 1.0,
            "source": "analytic-math-spec", "fetch": False,
            "synthetic": True}


def build_math(spec, lod_trit=0, branch="C", prev="0"*16):
    """Clone of sceneforge.build_scene over an analytic field: same
    filter parity, Drive scaling, mesh parity, legal gate."""
    m = import_math_spec(spec)
    parity = sf.filter_parity(m["cells"])
    scaling = sf.drive_scaling(m["cells"], lod_trit, branch)
    mesh = sf.build_mesh(scaling)
    mparity = sf.mesh_parity(mesh)
    sample = {"coverage": 1.0}
    legal = sf.legal_gate(sample, parity, scaling, mparity,
                          max_slope=2.0, min_coverage=0.25)
    pack = pack_i2s_hex(parity["trits"])
    note = (f"mathforge field family={m['family']} lod={lod_trit} "
            f"filter_parity={parity['parity_exact']} "
            f"mesh_parity={mparity['parity_exact']} legal={legal['legal']}")
    return {"accepted": legal["legal"], "legal": legal,
            "family": m["family"], "coeffs": m["coeffs"],
            "cells": m["cells"], "trits": parity["trits"],
            "filter": {k: parity[k] for k in
                       ("parity_exact", "core_i2s_hex", "drive_i2s_hex",
                        "active", "structural_score")},
            "scaling": {k: scaling[k] for k in
                        ("lod_trit", "grid", "branch", "mean_slope",
                         "max_slope", "mesh_vertices", "mesh_faces")},
            "mesh": mesh, "mesh_parity": mparity, "i2s_hex": pack,
            "receipt": gaia_receipt(note, prev, pack),
            "protocol": MATH_PROTOCOL}


def _mask(seed, visible_frac=0.5):
    """Deterministic visible-cell mask (context) per record."""
    h = hashlib.sha256(f"mathforge-mask:{seed}".encode()).digest()
    bits = int.from_bytes(h, "big")
    return [bool((bits >> (i % 256)) & 1) if visible_frac == 0.5
            else (int.from_bytes(hashlib.sha256(
                f"{seed}:{i}".encode()).digest()[:4], "big") / 2**32
                < visible_frac) for i in range(CELLS)]


def training_record(family, seed, split="train", visible_frac=0.5,
                    prev="0"*16):
    """One JuniorLLM supervised record: context -> target trit field."""
    built = build_math({"family": family, "seed": seed}, prev=prev)
    mask = _mask(f"{family}:{seed}", visible_frac)
    context = [t if vis else 2 for t, vis in zip(built["trits"], mask)]
    # 2 = masked sentinel in context only; target stays pure trits
    coeff_s = " ".join(f"{k}={v:.4f}" for k, v in sorted(built["coeffs"].items()))
    ctx_s = "".join({-1: "-", 0: "0", 1: "+", 2: "?"}[t] for t in context)
    tgt_s = "".join({-1: "-", 0: "0", 1: "+"}[t] for t in built["trits"])
    text = (f"mathforge family={family} {coeff_s} grid={GRID_W}x{GRID_H} "
            f"context={ctx_s} target={tgt_s} i2s={built['i2s_hex']}")
    return {"kind": "mathforge_training", "split": split, "family": family,
            "seed": seed, "coeffs": built["coeffs"], "grid": [GRID_W, GRID_H],
            "context_trits": context, "target_trits": built["trits"],
            "i2s_hex": built["i2s_hex"], "active": built["filter"]["active"],
            "legal": built["legal"]["legal"], "synthetic": True,
            "text": text, "receipt_close": built["receipt"]["close"],
            "protocol": PROTOCOL, "rate": RATE, "flags": dict(FLAGS)}


def training_dataset(n_per_family=64, seed0=0, val_every=8):
    """Deterministic dataset: disjoint seeds train/val, receipt chain.
    Returns records + JSONL text + manifest (hashes, splits, families)."""
    records, prev = [], "0"*16
    for family in FAMILIES:
        for i in range(n_per_family):
            seed = seed0 + i
            split = "val" if i % val_every == val_every - 1 else "train"
            rec = training_record(family, seed, split, prev=prev)
            prev = rec["receipt_close"]
            records.append(rec)
    jsonl = "\n".join(json.dumps(r, sort_keys=True, separators=(",", ":"))
                      for r in records) + "\n"
    manifest = {"records": len(records),
                "train": sum(r["split"] == "train" for r in records),
                "val": sum(r["split"] == "val" for r in records),
                "families": {f: sum(r["family"] == f for r in records)
                             for f in FAMILIES},
                "legal": sum(r["legal"] for r in records),
                "chars": len(jsonl),
                "tokens_est_chars4": len(jsonl)//4,
                "jsonl_sha256": hashlib.sha256(jsonl.encode()).hexdigest(),
                "chain_tip": prev, "synthetic": True,
                "target": "juniorllm-training-jsonl"}
    return {"records": records, "jsonl": jsonl, "manifest": manifest}


def score_prediction(pred_trits, target_trits):
    if len(pred_trits) != CELLS or len(target_trits) != CELLS:
        raise ValueError(f"need {CELLS} trits")
    pred = [max(-1, min(1, int(t))) for t in pred_trits]
    exact = sum(p == t for p, t in zip(pred, target_trits))
    ham = sum(p != t for p, t in zip(pred, target_trits))
    dot = sum(p*t for p, t in zip(pred, target_trits))
    return {"exact": exact, "accuracy": round(exact/CELLS, 6), "ham": ham,
            "dot": dot, "integer_key": 11*dot - 9*ham}


def infer_field(predictor, family, seed):
    """Model-agnostic local predictor scored on held-out target field.
    predictor(context_dict)->floats|trits, quantized junior_absmean."""
    rec = training_record(family, seed, split="val")
    out = predictor({"family": family, "coeffs": rec["coeffs"],
                     "context_trits": rec["context_trits"],
                     "grid": rec["grid"], "protocol": MATH_PROTOCOL})
    vals = [float(v) for v in out]
    if len(vals) != CELLS:
        raise ValueError(f"predictor must return {CELLS} values")
    pred = vals if all(v in (-1.0, 0.0, 1.0) for v in vals) \
        else junior_absmean(vals)["trits"]
    return {"family": family, "seed": seed,
            "score": score_prediction(pred, rec["target_trits"]),
            "target_i2s_hex": rec["i2s_hex"],
            "pred_i2s_hex": pack_i2s_hex([int(t) for t in pred]),
            "model_pull": False, "synthetic": True}


def baselines(family="fourier", seed=7):
    """Labelled baselines on one val field: zero, persistence, oracle."""
    rec = training_record(family, seed, split="val")
    visible = [t for t in rec["context_trits"] if t != 2]
    persist_t = round(sum(visible)/len(visible)) if visible else 0
    return {
        "zero": score_prediction([0]*CELLS, rec["target_trits"]),
        "persistence": score_prediction(
            [t if t != 2 else persist_t for t in rec["context_trits"]],
            rec["target_trits"]),
        "oracle_analytic": score_prediction(rec["target_trits"],
                                            rec["target_trits"]),
        "visible_cells": len(visible)}


def inference(prev="0"*16):
    """Desktop/manifest entry: one field all parity gates + dataset
    manifest (small) + baselines. Deterministic."""
    built = build_math({"family": "fourier", "seed": 7}, prev=prev)
    ds = training_dataset(n_per_family=8)
    return {"accepted": built["accepted"], "clone_of": "sceneforge",
            "family": built["family"],
            "filter_parity": built["filter"]["parity_exact"],
            "mesh_parity": built["mesh_parity"]["parity_exact"],
            "mesh_vertices": built["scaling"]["mesh_vertices"],
            "mesh_faces": built["scaling"]["mesh_faces"],
            "i2s_hex": built["i2s_hex"],
            "dataset": ds["manifest"], "baselines": baselines(),
            "receipt": built["receipt"],
            "flags": dict(FLAGS), "bind": BIND}
