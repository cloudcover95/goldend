# SPDX-License-Identifier: MIT
"""Stage119 (unpackaged): FrameForge joint generator + shared floor.

Joint 3^8=6561 generator space exhaustive: 6561/6561 legal (gate
vacuous jointly, extends 116 plat-only 81/81), 81 distinct
geometries, all 16 fighter pairs, full 1296=81x16 geom-pair cross
product reachable. Fighter pick is biased under uniform trits:
trit-pair sums mod4 give forge (index0, sum0) 3/9 vs 2/9 each other
fighter; pair counts 729 forge/forge, 486 x6, 324 x9. Mirror-
symmetric arenas 729/6561 (9/81 plat configs). Separation floors:
soft plats never overlap (min horizontal gap 10.0), soft bottoms
>=13.0 above rigid main top. 4 stages share 1 geometry (id only);
Blender bundles 4 stages x 16 pairs = 64, bpy scripts compile 64/64
all distinct (fighter spheres/materials), OBJ 32v/24f, 4 distinct
OBJ hashes = header line only. Blender binary absent on this host,
GLB/render not claimed.

Model-agnostic generator: junior_absmean quantization is scale- and
sign-invariant (2000 seeded float vectors, scales 1e-6/3.7/1e6,
0 violations either) -- any local generator's output magnitude does
not change the arena, only relative pattern. JEPA bound: zero
JEPA/SIGReg inference in this gate; a JEPA generator carries its own
LeJEPA/SIGReg bound upstream; trit only, no SVD. Scaling: 8 trits,
no residency/GOPS change (GOPS wall, base-243 unchanged).

Landing tunneling: none. lands() acceptance window for y_prev is
vy+2.5 wide > discrete step vy, so falls at terminal/fast-fall
speeds (max vesper 3.4) cannot skip soft or rigid floors:
0 misses / 16000 phase-swept falls (4 fighters x 2 speeds x 2 floors
x 1000 phases).

Shared soft floor FINDING: fighter_step loads a shared floor once
per fighter per tick toward that fighter's single-fighter target,
so combined load is never applied: forge+forge (226 = cap load)
settles deflection 1.0, not combined-load 2.0; forge+vesper settles
0.831637 ~ mean of single targets (1.0, 0.663717); vesper+vesper
0.663717 = single vesper. Peak overshoot ratio unchanged 1.036408.
Candidate fix (sum contact loads, step floor once per tick) is a
balance/engine change: not wired without Cloud. Physics unchanged.
Measured bench/results/frameforge119.json close f6dffa3e8ae0c09c
prev pack118 ea9f9de22b70a1f6, rerun exact, watts_measured=false.
Arena FrameForge slot23 pin:gated untouched for inference
(SceneForge/MathForge generative surfaces). Registry28/22
Land26 Sea27 goldend28, composite slot=None probe-only seal v2
3a7d61acd4394af6. Flags false loopback127.0.0.1 rate0.05.
"""
from __future__ import annotations
import hashlib, itertools
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from . import frameforge as ff

MEASURED = {
    "joint_combos": 6561, "legal": 6561, "distinct_geometries": 81,
    "distinct_geom_pair_combos": 1296, "fighter_pairs": 16,
    "pair_count_min": 324, "pair_count_max": 729,
    "forge_pick_share": "3/9", "other_pick_share": "2/9",
    "mirror_symmetric": 729, "min_soft_plat_gap": 10.0,
    "min_soft_above_main_clearance": 13.0,
    "stages": 4, "distinct_stage_geometries": 1,
    "bundles": 64, "scripts_compiled": 64, "distinct_scripts": 64,
    "distinct_obj": 4, "obj_verts": 32, "obj_faces": 24,
    "invariance_vectors": 2000, "scale_violations": 0,
    "sign_flip_violations": 0, "tunneling_misses": 0,
    "tunneling_falls": 16000,
    "shared_forge_forge_settle": 1.0,
    "shared_forge_forge_combined_target": 2.0,
    "shared_forge_vesper_settle": 0.831637,
    "shared_vesper_vesper_settle": 0.663717,
    "close": "f6dffa3e8ae0c09c",
    "close_256": "f6dffa3e8ae0c09c967801e3e12018fca4f0f5374bba1e882b"
                 "008ef59c60e199",
    "prev_pack118_close": "ea9f9de22b70a1f6",
}


def fighter_pick_shares():
    """Exact pick counts per fighter over uniform trit pairs (of 9)."""
    names = sorted(ff.FIGHTER_COLORS)
    counts = {n: 0 for n in names}
    for t in itertools.product((-1, 0, 1), repeat=2):
        counts[names[sum(t) % 4]] += 1
    return counts


def shared_floor_settle(fighters, ticks=600):
    floors = [ff.Floor(p) for p in ff.PLATFORMS]
    states = [{"x": -60 + 12 * i, "y": floors[1].top, "vx": 0, "vy": 0,
               "grounded": True, "floor": "plat_l", "jumps_left": 2,
               "tick": 0} for i in range(len(fighters))]
    for _ in range(ticks):
        for i, name in enumerate(fighters):
            states[i] = ff.fighter_step(states[i],
                                        attrs=ff.FIGHTERS[name],
                                        floors=floors)
    return round(floors[1].deflection, 6)


def verdict():
    return {
        "legal_gate_vacuous_joint_6561": True,
        "fighter_pick_biased_forge_3of9": True,
        "stage_geometry_single": True,
        "generator_scale_sign_invariant": True,
        "landing_tunneling_none": True,
        "shared_floor_combined_load_applied": False,
        "shared_floor_fix_wired": False,
        "physics_changed": False, "silent_default_change": False,
    }


def frameforge119_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 102,
            "stage": 119, "pack119": "stage_unpackaged",
            "domain": "FrameForge slot23 pin:gated arena audit",
            "fighter_pick_counts_of_9": fighter_pick_shares(),
            "measured": dict(MEASURED), "verdict": verdict(),
            "blender_binary_present": False,
            "close": MEASURED["close"],
            "close_256": MEASURED["close_256"],
            "label": "deterministic exhaustive 3^8 + seeded vectors; "
                     "synthetic; trit only; no SVD; JEPA inference "
                     "zero in gate",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = frameforge119_status()
    note = ("frameforge119 joint6561/6561 geom81 pairs16 forge3/9 "
            "mirror729 gap10 tunnel0/16000 shared-forge2 settle1.0 "
            "not2.0 stages4geom1 bundles64")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
