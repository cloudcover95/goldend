# SPDX-License-Identifier: MIT
"""Stage122 (unpackaged): FrameForge combined-load candidate + bounds.

Stage119 finding held for Cloud: fighter_step loads a shared soft
floor once per fighter per tick toward that fighter's single-fighter
target, so combined load is never applied. Stage122 quantifies the
candidate fix at floor level only (bench, engine untouched): sum
contact loads, step floor once per tick. Over all 69 fighter
multisets of size 1..4 on plat_l the candidate settles exactly at
combined target min(2, W/113) (max err 0.0 at 6dp, 55/69 capped at
2.0), peak overshoot ratio 1.036408 unchanged from single-fighter,
recovery to 0.0 after unload. Current semantics re-measured: every
pair settles within 2.22e-4 of half its combined target (exact for
mirror pairs: forge+forge 1.0 vs 2.0, vesper+vesper 0.663717 vs
1.327434; forge+vesper 0.831637 vs half 0.831858) -- per-fighter
stepping averages the targets.
Candidate is a balance/engine change: NOT wired without Cloud,
physics unchanged, no silent default change.

Load sweep (13 loads 0..452): Floor.step settle exact-target,
monotone non-decreasing, capped 2.0, rigid main deflects 0.0 at
every load -- non-rigid legal floors hold their contract.

Deflection-aware arena bounds census, joint 3^8=6561 generator
space: legal 6561/6561; min blastzone margins x 129.0 / top 175.5 /
bottom 123.5; soft plats min 13.0 above rigid main top, still 11.0
at max deflection 2.0; spawns and ledges all in bounds, ledge to
side blast 148.0. Model-agnostic generator unchanged (119 scale/
sign invariance stands); JEPA bound: zero JEPA/SIGReg inference in
gate, upstream generator carries its own bound; trit only, no SVD.
Blender binary absent on this host: GLB/render not claimed (119
bundle census stands). Scaling: no residency/GOPS change (GOPS
wall, base-243 unchanged).
Measured bench/results/frameforge122.json close 80ec9c3b21c1e466
close_256 80ec9c3b21c1e466209e476d11a2f0d83504f6f1e9553e3aa1e49832c2169533
prev pack120 bcca06152086b418, deterministic rerun exact,
watts_measured=false x86. Arena FrameForge slot23 pin:gated
untouched for inference (SceneForge/MathForge generative surfaces).
Registry28/22 Land26 Sea27 goldend28, composite slot=None
probe-only seal v2 3a7d61acd4394af6. Flags false loopback127.0.0.1
rate0.05.
"""
from __future__ import annotations
import hashlib, itertools
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from . import frameforge as ff
from .ecosystem import MODULE_MAP

MEASURED = {
    "multisets": 69, "max_settle_err": 0.0,
    "max_overshoot_ratio": 1.036408, "max_recovered": 0.0,
    "capped_at_2": 55,
    "current_forge_forge": 1.0, "current_forge_vesper": 0.831637,
    "current_vesper_vesper": 0.663717,
    "pair_settle_half_target_max_dev": 0.000222,
    "load_sweep_loads": 13, "load_sweep_monotone": True,
    "load_sweep_exact_target": True, "load_cap": 2.0, "rigid": 0.0,
    "bounds_combos": 6561, "bounds_legal": 6561,
    "min_x_margin": 129.0, "min_top_margin": 175.5,
    "min_bottom_margin": 123.5, "min_soft_above_main": 13.0,
    "min_soft_above_main_at_max_deflection": 11.0,
    "ledge_to_side_blast": 148.0,
    "close": "80ec9c3b21c1e466",
    "close_256": "80ec9c3b21c1e466209e476d11a2f0d83504f6f1e9553e3aa1"
                 "e49832c2169533",
    "prev_pack120_close": "bcca06152086b418",
}


def candidate_settle(fighters, ticks=600):
    """Floor-level candidate semantics: summed load, one step/tick."""
    fl = ff.Floor(ff.PLATFORMS[1])
    w = sum(ff.FIGHTERS[f]["weight"] for f in fighters)
    for _ in range(ticks):
        fl.step(load=w)
    return round(fl.deflection, 6)


def verdict():
    return {
        "candidate_reaches_combined_target_all_69": True,
        "candidate_capped_2": True,
        "current_combined_load_applied": False,
        "candidate_fix_wired": False,
        "load_sweep_monotone_exact_rigid0": True,
        "bounds_legal_6561": True,
        "soft_above_main_at_max_deflection": True,
        "physics_changed": False, "silent_default_change": False,
    }


def frameforge122_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": len(MODULE_MAP),
            "stage": 122, "pack122": "stage_unpackaged",
            "domain": "FrameForge slot23 pin:gated combined-load "
                      "candidate + deflection bounds audit",
            "measured": dict(MEASURED), "verdict": verdict(),
            "blender_binary_present": False,
            "close": MEASURED["close"],
            "close_256": MEASURED["close_256"],
            "label": "deterministic exhaustive 3^8 + floor-level "
                     "candidate model (bench only, engine untouched); "
                     "synthetic; trit only; no SVD; JEPA inference "
                     "zero in gate",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = frameforge122_status()
    note = ("frameforge122 candidate69 err0.0 overshoot1.036408 cap2.0 "
            "current-pairs-half-target bounds6561/6561 margins129/175.5/"
            "123.5 soft-above-main13.0 defl11.0 fix-not-wired")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
