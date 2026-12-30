# SPDX-License-Identifier: MIT
"""Stage118 (unpackaged): enhance/modernize against JuniorCloud
architecture — Goldend x SceneForge x Drive inference unified.
SceneForge GIS/StoneField cells and JuniorDrive scans run through
the gathered inference stack (rain-mesh117 droplets, black_hole117
horizon classes, deep_search117 entropy router, omni_legacy117
robust-z, inference_training117 features) with conservation,
axis contracts, sign/magnitude separation, close_256 receipts.
Registry: SceneForge generative (FrameForge arena untouched),
JuniorDrive slot17 cad, goldend slot28 os, web3node slot13 vault;
no new slots, registry28/22 held. Paper-only, loopback, flags
false, ue5_launch=false, watts_measured=false, no SVD/fetch.
"""
from __future__ import annotations
import hashlib, math, statistics
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt, junior_absmean
from .sceneforge import sample_gis, build_scene
from .drive import ingest_scan, collision_horizon
from .deep_search117 import shannon_entropy, entropy_router
from .omni_legacy117 import robust_z

REGISTRY = {"sceneforge": "generative_no_slot", "juniordrive_slot": 17,
            "goldend_slot": 28, "web3node_slot": 13,
            "frameforge_arena_touched": False}

def scene_inference(gis_doc=None, lod_trit=0):
    doc = gis_doc if gis_doc is not None else sample_gis()
    scene = build_scene(doc, lod_trit=lod_trit)
    cells = scene.get("cells") or scene.get("sample", {}).get("cells") or []
    heights = [float(c.get("height", c.get("z", 0.0))) for c in cells] or [0.0]
    entropy = shannon_entropy(heights)
    lod = entropy_router([entropy, 1.0 - entropy / 4.0, 0.0],
                         target_entropy=1.0)
    return {"scene_keys": sorted(scene), "cells": len(cells),
            "height_entropy": entropy, "lod_router": lod,
            "legal": scene.get("legal", scene.get("gate")),
            "registry": REGISTRY}

def drive_inference(scan, velocity):
    """Drive scan -> horizon classes, conservation exact."""
    beams = [float(x) for x in scan]
    if not beams or any(not math.isfinite(x) or x < 0 for x in beams):
        raise ValueError("finite non-negative scan required")
    vel = list(velocity) if isinstance(velocity,(list,tuple)) else [float(velocity)]*6
    state = ingest_scan(beams, vel)
    z = robust_z(beams) if len(beams) >= 3 else 0.0
    horizon = collision_horizon(z, statistics.fmean(vel))
    classes = {"inside_horizon": 0, "photon_sphere": 0,
               "accretion": 0, "escaped": 0}
    med = statistics.median(beams) or 1.0
    for b in beams:
        r = b / med
        if r < 0.5:
            classes["inside_horizon"] += 1
        elif r < 0.75:
            classes["photon_sphere"] += 1
        elif r < 1.5:
            classes["accretion"] += 1
        else:
            classes["escaped"] += 1
    assert sum(classes.values()) == len(beams)
    return {"state": state, "z": z, "collision_horizon": horizon,
            "classes": classes, "conservation": len(beams),
            "sign_channel": (z > 0) - (z < 0),
            "magnitude_channel": round(min(1.0, abs(z) / 4.0), 6)}

def unified_pipeline(scan, velocity, gis_doc=None):
    scene = scene_inference(gis_doc)
    drive = drive_inference(scan, velocity)
    note = f"modernize118 scene{scene['cells']} drive{drive['conservation']}"
    receipt = gaia_receipt(note, "ea9f9de22b70a1f6",
                           hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"scene": scene, "drive": drive, "receipt": receipt,
            "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "paper": True,
            "watts_measured": False, "ecosystem_modules": 96}

def modernize118_status(prev="ea9f9de22b70a1f6"):
    note = "modernize118 goldend sceneforge drive inference unified paper"
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"module": "modernize118", "registry": REGISTRY,
            "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "receipt": r,
            "watts_measured": False, "ecosystem_modules": 96}
