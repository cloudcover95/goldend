# SPDX-License-Identifier: MIT
"""FrameForge / FrameForge2D arena internalized as Goldend protocol data.

Parity sources (exact formulas, verified in tests/test_frameforge.py):
- FrameForge data/stages/_legal_profile.json: blastzones L-232 R232 T212
  B-128; main platform x0 y0 w168 h9 solid+grabbable ledges; plat_l/r
  x-/+54 y27 w34 h3 solid=false; rules walk_offs/walls/hazards false.
  All 4 stages (hearth/alpine/bloomreach/emberfall) share this geometry.
- FrameForge2D engine/: jump_arc_2d.solve_arc (g=2h/t^2, v0=2h/t),
  dash_curve_2d.DashCurve, hitstop_2d.hitstop_frames,
  knockback_decay_2d.simulate (decay**0.05/frame, wall bounce 0.8),
  swept_aabb_2d.sweep, camera_2d clamp/follow.
- FrameForge blender_ext/headless_emit.py fighter colors; data/fighters
  forge attributes (weight113 gravity0.13 jump_v2.4 ...).

Non-rigid legal floors: soft platforms (solid=false) are one-way compliant
floors -- land only falling from above, pass up through, drop-through on
down trit; surface deflects as damped spring under load and recovers.
Rigid main floor deflects 0. Legal = blastzones contain all platforms,
no walls/hazards/walk-offs, ledges grabbable, soft floors non-rigid.

Blender generation is local/in-house for end users: blender_script()
emits a deterministic bpy script (blender --background --python s.py --
out.glb); emit_obj() is the stdlib fallback needing no Blender install.
No ue5_launch, no fetch, loopback only; receipt is a hash seal, not mint.
"""
from __future__ import annotations
import hashlib, json, math
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt

BLASTZONES = {"left": -232.0, "right": 232.0, "top": 212.0, "bottom": -128.0}
PLATFORMS = (
    {"id": "main", "x": 0.0, "y": 0.0, "w": 168.0, "h": 9.0,
     "solid": True, "grabbable_ledges": True},
    {"id": "plat_l", "x": -54.0, "y": 27.0, "w": 34.0, "h": 3.0, "solid": False},
    {"id": "plat_r", "x": 54.0, "y": 27.0, "w": 34.0, "h": 3.0, "solid": False},
)
RULES = {"walk_offs": False, "walls": False, "hazards": False}
STAGES = ("hearth", "alpine", "bloomreach", "emberfall")
FIGHTER_COLORS = {"vesper": (0.77, 0.78, 0.81, 1), "quill": (0.42, 0.56, 0.44, 1),
                  "relay": (0.48, 0.36, 1.0, 1), "forge": (0.37, 0.78, 0.85, 1)}
FORGE = {"weight": 113, "gravity": 0.13, "terminal_velocity": 1.7,
         "fast_fall_speed": 2.2, "walk_speed": 0.85, "dash_speed": 1.5,
         "air_speed": 0.7, "jump_v": 2.4, "short_hop_v": 1.2,
         "double_jump_v": 2.2, "jumps": 2}
FRAMEFORGE_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                       "flags": dict(FLAGS), "blastzones": dict(BLASTZONES),
                       "rules": dict(RULES), "stages": list(STAGES),
                       "ue5_launch": False, "blender": "headless-local"}


def arena(stage="hearth"):
    if stage not in STAGES:
        raise ValueError(f"unknown stage {stage}")
    return {"id": stage, "blastzones": dict(BLASTZONES),
            "platforms": [dict(p) for p in PLATFORMS], "rules": dict(RULES)}


def in_bounds(x, y, bz=BLASTZONES):
    """Inside blastzones = alive; crossing any edge is a KO."""
    return bz["left"] < x < bz["right"] and bz["bottom"] < y < bz["top"]


def ko_edge(x, y, bz=BLASTZONES):
    if x <= bz["left"]: return "left"
    if x >= bz["right"]: return "right"
    if y >= bz["top"]: return "top"
    if y <= bz["bottom"]: return "bottom"
    return None


class Floor:
    """Legal floor: rigid main (deflection 0) or non-rigid soft platform.

    Soft floor surface y_top(x) = y + h/2 - deflection; deflection is a
    damped spring (k=18, c=6, same constants as koirig sea buoyancy)
    driven by fighter weight load, recovering to 0 unloaded.
    One-way: collide only when falling (vy<0) from above and not
    drop-through (down trit -1). Rigid floor collides from any side.
    """
    K, C = 18.0, 6.0

    def __init__(self, plat):
        self.p = dict(plat)
        self.rigid = bool(plat.get("solid"))
        self.deflection = 0.0
        self.dv = 0.0

    @property
    def top(self):
        return self.p["y"] + self.p["h"] / 2.0 - self.deflection

    def spans(self, x):
        return abs(x - self.p["x"]) <= self.p["w"] / 2.0

    def step(self, load=0.0, dt=1 / 60):
        if self.rigid:
            self.deflection = 0.0
            return 0.0
        target = min(2.0, load / 113.0)  # forge weight -> 1.0 unit sag
        self.dv += (-self.K * (self.deflection - target)
                    - self.C * self.dv) * dt
        self.deflection += self.dv * dt
        return self.deflection

    def lands(self, x, y_prev, y_new, vy, down_trit=0):
        """True if a fighter feet segment y_prev->y_new lands on this floor."""
        if not self.spans(x):
            return False
        # tolerance 2.0: grounded fighter rides deflecting surface down/up
        if self.rigid:
            return vy <= 0 and y_prev >= self.top - 2.0 and y_new <= self.top + 0.5
        if down_trit == -1 or vy >= 0:  # drop-through / rising: pass
            return False
        return y_prev >= self.top - 2.0 and y_new <= self.top + 0.5


def legal_check(a=None):
    a = a or arena()
    bz, plats, rules = a["blastzones"], a["platforms"], a["rules"]
    checks = {
        "blastzones_symmetric_x": bz["left"] == -bz["right"],
        "platforms_inside_blastzones": all(
            bz["left"] < p["x"] - p["w"] / 2 and p["x"] + p["w"] / 2 < bz["right"]
            and bz["bottom"] < p["y"] - p["h"] / 2
            and p["y"] + p["h"] / 2 < bz["top"] for p in plats),
        "one_rigid_main": sum(1 for p in plats if p.get("solid")) == 1,
        "soft_floors_non_rigid": all(not p.get("solid") for p in plats
                                     if p["id"] != "main"),
        "ledges_grabbable": any(p.get("grabbable_ledges") for p in plats),
        "no_walls_hazards_walkoffs": not any(rules.values()),
    }
    return {"legal": all(checks.values()), "checks": checks}


# --- fighter physics: exact FrameForge2D engine formulas ---
def solve_arc(apex_height, apex_frames):
    if apex_height <= 0 or apex_frames <= 0:
        raise ValueError("apex_height and apex_frames must be positive")
    return {"gravity": 2.0 * apex_height / apex_frames ** 2,
            "velocity": 2.0 * apex_height / apex_frames,
            "apex_height": apex_height, "apex_frames": apex_frames}


def dash_speed(burst, run, decay, frame):
    if not 0.0 < decay < 1.0 or burst < run or run < 0 or frame < 0:
        raise ValueError("need 0<decay<1, burst>=run>=0, frame>=0")
    return run + (burst - run) * decay ** frame


def hitstop_frames(damage, base=2, per_damage=0.35, max_frames=20):
    if damage < 0 or base < 0 or max_frames < 0 or per_damage < 0:
        raise ValueError("parameters must be non-negative")
    return max(0, min(base + int(damage * per_damage), max_frames))


def knockback(vx, vy, decay=0.51, gravity=0.0, wall_x=None, bounce=0.8,
              min_speed=0.05, max_frames=600):
    """Exact knockback_decay_2d.simulate; arena wall_x defaults blastzone."""
    if not 0.0 <= decay <= 1.0:
        raise ValueError("decay must be in [0,1]")
    x = y = 0.0
    pts = [(x, y)]
    for _ in range(max_frames):
        x += vx; y += vy
        if wall_x is not None and ((vx > 0 and x >= wall_x)
                                   or (vx < 0 and x <= -wall_x)):
            x = max(min(x, wall_x), -wall_x)
            vx = -vx * bounce
        pts.append((x, y))
        if math.hypot(vx, vy) < min_speed:
            break
        vx *= decay ** 0.05
        vy = vy * decay ** 0.05 - gravity
    return pts


def sweep(a, b, vel):
    """Exact swept_aabb_2d.sweep: (t,nx,ny) first contact or None."""
    ax, ay, aw, ah = a; bx, by, bw, bh = b; vx, vy = vel
    inf = float("inf")
    x_in, x_out = (bx - (ax + aw), (bx + bw) - ax) if vx > 0 else \
        ((bx + bw) - ax, bx - (ax + aw))
    y_in, y_out = (by - (ay + ah), (by + bh) - ay) if vy > 0 else \
        ((by + bh) - ay, by - (ay + ah))
    tx_in, tx_out = ((-inf, inf) if (ax < bx + bw and ax + aw > bx)
                     else (inf, -inf)) if vx == 0 else (x_in / vx, x_out / vx)
    ty_in, ty_out = ((-inf, inf) if (ay < by + bh and ay + ah > by)
                     else (inf, -inf)) if vy == 0 else (y_in / vy, y_out / vy)
    t_in, t_out = max(tx_in, ty_in), min(tx_out, ty_out)
    if t_in > t_out or t_in > 1.0 or t_out < 0.0 or (tx_in < 0 and ty_in < 0):
        return None
    if tx_in > ty_in:
        return (max(t_in, 0.0), -1.0 if vx > 0 else 1.0, 0.0)
    return (max(t_in, 0.0), 0.0, -1.0 if vy > 0 else 1.0)


def fighter_step(state, move_trit=0, jump_trit=0, down_trit=0, attrs=FORGE,
                 floors=None):
    """One 60Hz tick: gravity/terminal, air drift, floor landing, KO check.
    Trit inputs only. Returns new state dict (input not mutated)."""
    for t in (move_trit, jump_trit, down_trit):
        if t not in (-1, 0, 1):
            raise ValueError("trit inputs only")
    floors = floors if floors is not None else [Floor(p) for p in PLATFORMS]
    s = dict(state)
    # Non-rigid load is contact-only: the floor the fighter was grounded
    # on (and did not jump from) or lands on this tick. A fighter merely
    # sharing the platform column -- above, below, or already KO'd past
    # the blastzone -- must not deflect it (pre-fix: 0.999 sag from
    # y=-50 under plat_l).
    contact_floor = s.get("floor") if s.get("grounded") \
        and jump_trit != 1 else None
    vy = s["vy"] - attrs["gravity"]
    fall_cap = attrs["fast_fall_speed"] if down_trit == -1 \
        else attrs["terminal_velocity"]
    s["vy"] = max(-fall_cap, vy)
    if jump_trit == 1 and s.get("jumps_left", attrs["jumps"]) > 0:
        s["vy"] = attrs["jump_v"] if s.get("grounded") else attrs["double_jump_v"]
        s["jumps_left"] = s.get("jumps_left", attrs["jumps"]) - 1
        s["grounded"] = False
    s["vx"] = move_trit * (attrs["walk_speed"] if s.get("grounded")
                           else attrs["air_speed"])
    x_prev, y_prev = s["x"], s["y"]
    s["x"] += s["vx"]; s["y"] += s["vy"]
    s["grounded"] = False
    for f in floors:
        will_land = f.lands(s["x"], y_prev, s["y"], s["vy"], down_trit)
        loaded = will_land or (f.p["id"] == contact_floor
                               and f.spans(s["x"]))
        f.step(load=attrs["weight"] if loaded else 0.0)
        if will_land:
            s["y"] = f.top; s["vy"] = 0.0; s["grounded"] = True
            s["jumps_left"] = attrs["jumps"]; s["floor"] = f.p["id"]
            break
    s["ko"] = ko_edge(s["x"], s["y"])
    s["tick"] = s.get("tick", 0) + 1
    return s


# --- local generation: Blender headless script + stdlib OBJ fallback ---
def blender_script(stage="hearth", fighters=("forge", "quill")):
    """Deterministic bpy script; run: blender --background --python
    frameforge_arena.py -- out.glb  (end-user in-house, no network)."""
    a = arena(stage)
    lines = ['# SPDX-License-Identifier: MIT',
             f'# FrameForge arena {stage} goldend-osai-omega/1 headless',
             'import bpy, sys',
             'argv = sys.argv',
             'out = argv[argv.index("--") + 1] if "--" in argv else "arena.glb"',
             'bpy.ops.wm.read_factory_settings(use_empty=True)']
    for p in a["platforms"]:
        kind = "rigid" if p.get("solid") else "soft_nonrigid"
        lines += [f'bpy.ops.mesh.primitive_cube_add(location=({p["x"]}, 0, {p["y"]}))',
                  'o = bpy.context.object',
                  f'o.name = "Ff_{p["id"]}_{kind}"',
                  f'o.dimensions = ({p["w"]}, 12, {p["h"]})']
    bz = a["blastzones"]
    lines += [f'bpy.ops.mesh.primitive_cube_add(location='
              f'({(bz["left"]+bz["right"])/2}, 0, {(bz["top"]+bz["bottom"])/2}))',
              'o = bpy.context.object; o.name = "Ff_blastzones"',
              f'o.dimensions = ({bz["right"]-bz["left"]}, 12, '
              f'{bz["top"]-bz["bottom"]})',
              'o.display_type = "WIRE"']
    for i, name in enumerate(fighters):
        if name not in FIGHTER_COLORS:
            raise ValueError(f"unknown fighter {name}")
        c = FIGHTER_COLORS[name]
        lines += [f'bpy.ops.mesh.primitive_uv_sphere_add(radius=4.5, '
                  f'location=({-30 + 60 * i}, 0, 12))',
                  'o = bpy.context.object',
                  f'o.name = "Ff_{name.title()}"',
                  f'm = bpy.data.materials.new(name="M_Ff{name.title()}")',
                  'm.use_nodes = True',
                  'b = m.node_tree.nodes.get("Principled BSDF")',
                  f'if b: b.inputs["Base Color"].default_value = {c}',
                  'o.data.materials.append(m)']
    lines += ['bpy.ops.export_scene.gltf(filepath=out, export_format="GLB")',
              'print("wrote", out)']
    return "\n".join(lines) + "\n"


def emit_obj(stage="hearth"):
    """Stdlib OBJ of platforms+blastzone box; no Blender required."""
    a = arena(stage)
    verts, faces, out = [], [], [f"# FrameForge {stage} goldend-osai-omega/1"]
    boxes = [(p["id"], p["x"], p["y"], p["w"], p["h"]) for p in a["platforms"]]
    bz = a["blastzones"]
    boxes.append(("blastzones", (bz["left"] + bz["right"]) / 2,
                  (bz["top"] + bz["bottom"]) / 2,
                  bz["right"] - bz["left"], bz["top"] - bz["bottom"]))
    for name, cx, cy, w, h in boxes:
        base = len(verts)
        for dx, dy, dz in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                           (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)):
            verts.append((cx + dx * w / 2, dz * 6.0, cy + dy * h / 2))
        out.append(f"o {name}")
        for f in ((0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)):
            faces.append(tuple(base + i + 1 for i in f))
    out += [f"v {x} {y} {z}" for x, y, z in verts]
    out += ["f " + " ".join(map(str, f)) for f in faces]
    return "\n".join(out) + "\n"


def inference(stage="hearth", ticks=120, prev="0000000000000000"):
    """Deterministic fighter drop onto soft floor + receipt seal."""
    floors = [Floor(p) for p in PLATFORMS]
    s = {"x": -54.0, "y": 60.0, "vx": 0.0, "vy": 0.0, "grounded": False,
         "jumps_left": FORGE["jumps"], "tick": 0}
    landed = None
    for _ in range(ticks):
        s = fighter_step(s, floors=floors)
        if s["grounded"] and landed is None:
            landed = s["tick"]
    legal = legal_check(arena(stage))
    trits = [1 if legal["legal"] else -1, 1 if landed else -1,
             0 if s["ko"] is None else -1, 1]
    pack = pack_i2s_hex(trits)
    note = (f"frameforge {stage} legal={legal['legal']} landed_tick={landed} "
            f"floor={s.get('floor')} ko={s['ko']}")
    return {"stage": stage, "legal": legal, "landed_tick": landed,
            "final": {k: s[k] for k in ("x", "y", "vy", "grounded", "ko")},
            "soft_deflection": round(floors[1].deflection, 6),
            "i2s_hex": pack, "receipt": gaia_receipt(note, prev, pack),
            "blender_script_sha256": hashlib.sha256(
                blender_script(stage).encode()).hexdigest(),
            "obj_sha256": hashlib.sha256(emit_obj(stage).encode()).hexdigest()}


# --- model-agnostic generative interface (engine ambiguous by design) ---
# Any LOCAL generator plugs in: a plain callable, no vendor/model/SDK lock,
# no download (model_pull False), no network. Contract: generator(context)
# -> iterable of floats or trits; output is quantized junior_absmean to
# trits and only ever interpreted through the trit schema below, then
# legal-gated. A generator that proposes an illegal arena is rejected,
# never silently repaired. Deterministic generators -> deterministic arena.
from .core import junior_absmean as _absmean

GENERATOR_SCHEMA = {
    "interface": "callable(context: dict) -> Iterable[float|trit]",
    "quantizer": "junior_absmean winsor-p95 thr=0.5*scale",
    "trit_meaning": {"plat_dx": "32*trit", "plat_dy": "8*trit",
                     "fighter_pick": "index by trit sum mod 4"},
    "model_pull": False, "vendor_lock": False, "network": False,
    "legal_gate": "legal_check must pass or proposal rejected",
}


def quantize_generator_output(values, n=8):
    """Floats or trits from any generator -> exactly n trits + pack hex.

    Non-finite output is an illegal proposal: rejected, never repaired
    (pre-fix NaN/inf silently quantized to all-zero trits and the arena
    was accepted). JEPA bound: this gate computes zero JEPA/SIGReg
    inference -- junior_absmean trit quantization only; a JEPA generator
    plugged in here carries its own LeJEPA/SIGReg bound upstream, and
    no SVD is used. Scaling: no residency/GOPS change (8 trits)."""
    vals = [float(v) for v in values]
    if not vals:
        raise ValueError("generator returned no values")
    if not all(math.isfinite(v) for v in vals):
        raise ValueError("generator returned non-finite values")
    if all(v in (-1.0, 0.0, 1.0) for v in vals):
        trits = [int(v) for v in vals]
    else:
        trits = _absmean(vals)["trits"]
    trits = (trits + [0] * n)[:n]
    return {"trits": trits, "i2s_hex": pack_i2s_hex(trits)}


def generate_arena(generator, stage="hearth", prev="0000000000000000"):
    """Plug any local generator in; trit output shifts soft platforms and
    picks fighters, legal gate decides. Returns arena or rejection."""
    if not callable(generator):
        raise ValueError("generator must be a local callable")
    ctx = {"stage": stage, "blastzones": dict(BLASTZONES),
           "platforms": [dict(p) for p in PLATFORMS], "schema": GENERATOR_SCHEMA}
    q = quantize_generator_output(generator(ctx), n=8)
    t = q["trits"]
    a = arena(stage)
    a["platforms"][1]["x"] += 32 * t[0]; a["platforms"][1]["y"] += 8 * t[1]
    a["platforms"][2]["x"] += 32 * t[2]; a["platforms"][2]["y"] += 8 * t[3]
    names = sorted(FIGHTER_COLORS)
    fighters = [names[sum(t[4:6]) % 4], names[sum(t[6:8]) % 4]]
    legal = legal_check(a)
    note = (f"frameforge generate {stage} trits={t} legal={legal['legal']} "
            f"fighters={fighters} model_pull=false")
    return {"accepted": legal["legal"], "arena": a if legal["legal"] else None,
            "fighters": fighters, "trits": t, "i2s_hex": q["i2s_hex"],
            "legal": legal, "schema": GENERATOR_SCHEMA,
            "receipt": gaia_receipt(note, prev, q["i2s_hex"])}

# --- slice 2026-12-26: full roster bounds, camera frame, user bundle ---
# Parity: FrameForge data/fighters/*.json attributes (all 4), bounds_audit.py
# ranges weight[50,140] gravity[0.05,0.40]; FrameForge2D camera_2d clamp/
# follow semantics mapped to blastzone world rect. Adroit end-user bundle:
# generation_bundle() returns every file an end user needs to generate
# in-house (bpy script + OBJ + arena JSON) with hashes + receipt; no
# account, no network, blender optional (OBJ fallback), ue5_launch False.
FIGHTERS = {
    "forge": dict(FORGE),
    "quill": {"weight": 87, "gravity": 0.085, "terminal_velocity": 2.2,
              "fast_fall_speed": 2.8, "walk_speed": 1.6, "dash_speed": 1.9,
              "air_speed": 0.9, "jump_v": 2.9, "short_hop_v": 1.5,
              "double_jump_v": 2.7, "jumps": 2},
    "relay": {"weight": 100, "gravity": 0.17, "terminal_velocity": 2.3,
              "fast_fall_speed": 2.9, "walk_speed": 1.2, "dash_speed": 1.8,
              "air_speed": 0.8, "jump_v": 3.1, "short_hop_v": 1.7,
              "double_jump_v": 3.0, "jumps": 2},
    "vesper": {"weight": 75, "gravity": 0.23, "terminal_velocity": 2.8,
               "fast_fall_speed": 3.4, "walk_speed": 1.6, "dash_speed": 2.2,
               "air_speed": 0.83, "jump_v": 3.68, "short_hop_v": 2.1,
               "double_jump_v": 3.68, "jumps": 2},
}
WEIGHT_RANGE, GRAVITY_RANGE = (50, 140), (0.05, 0.40)


def bounds_audit(fighters=None, a=None):
    """bounds_audit.py parity + blastzone containment, quantitative."""
    fighters = FIGHTERS if fighters is None else fighters
    a = a or arena()
    failures = []
    for fid, at in fighters.items():
        if not WEIGHT_RANGE[0] <= at["weight"] <= WEIGHT_RANGE[1]:
            failures.append(f"{fid}: weight {at['weight']} outside {WEIGHT_RANGE}")
        if not GRAVITY_RANGE[0] <= at["gravity"] <= GRAVITY_RANGE[1]:
            failures.append(f"{fid}: gravity {at['gravity']} outside {GRAVITY_RANGE}")
        if at["fast_fall_speed"] <= at["terminal_velocity"]:
            failures.append(f"{fid}: fast_fall <= terminal")
        if at["double_jump_v"] <= 0 or at["jumps"] != 2:
            failures.append(f"{fid}: jump kit broken")
    if any(a["rules"].values()):
        failures.append(f"illegal floor flags {a['rules']}")
    bz = a["blastzones"]
    if bz["right"] <= bz["left"] or bz["top"] <= bz["bottom"]:
        failures.append("blastzone inverted")
    if (bz["left"], bz["right"]) != (-232.0, 232.0):
        failures.append("blast not forge_standard")
    if a["platforms"][0]["w"] != 168.0:
        failures.append("main width lock broken")
    return {"ok": not failures, "failures": failures,
            "fighters": sorted(fighters), "legal": legal_check(a)["legal"]}


def jump_apex(attrs, double=False):
    """Discrete 60Hz apex (fighter_step gravity order: vy-=g then move,
    jump tick sets vy=jump_v after gravity) + closed form v^2/2g.
    Returns (discrete_units, frames_to_apex, closed_form)."""
    v0 = attrs["double_jump_v"] if double else attrs["jump_v"]
    g, y, vy, frames, apex = attrs["gravity"], 0.0, v0, 0, 0.0
    while vy > 0 and frames < 600:
        y += vy; apex = max(apex, y); frames += 1; vy -= g
    return apex, frames, v0 * v0 / (2.0 * g)


def recovery_margin(attrs):
    """Vertical units from main top (y=4.5) to top blastzone minus full
    double-jump apex: headroom before a jump alone can KO off the top.
    Positive for every legal fighter = arena bounds hold."""
    apex, _, _ = jump_apex(attrs)
    dapex, _, _ = jump_apex(attrs, double=True)
    return BLASTZONES["top"] - 4.5 - apex - dapex


def camera_frame(positions, view_w=320.0, view_h=180.0, margin=24.0):
    """Frame all fighters: center on midpoint, clamp viewport inside the
    blastzone world rect (camera_2d._clamp semantics: world smaller than
    view -> center). Returns top-left + center + all_visible."""
    if not positions:
        raise ValueError("positions required")
    xs = [p[0] for p in positions]; ys = [p[1] for p in positions]
    need_w = (max(xs) - min(xs)) + 2 * margin
    need_h = (max(ys) - min(ys)) + 2 * margin
    vw, vh = max(view_w, need_w), max(view_h, need_h)
    cx, cy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
    bz = BLASTZONES
    def clamp(v, lo, hi):
        return (lo + hi) / 2.0 if hi < lo else max(lo, min(hi, v))
    x = clamp(cx - vw / 2.0, bz["left"], bz["right"] - vw)
    y = clamp(cy - vh / 2.0, bz["bottom"], bz["top"] - vh)
    return {"x": x, "y": y, "view_w": vw, "view_h": vh,
            "center": (x + vw / 2.0, y + vh / 2.0),
            "all_visible": all(x <= px <= x + vw and y <= py <= y + vh
                               for px, py in positions)}


def generation_bundle(stage="hearth", fighters=("forge", "quill"),
                      prev="0000000000000000"):
    """Adroit end-user in-house generation: complete local file set.
    Run blender_script.py headless if Blender exists, else use arena.obj.
    Deterministic; receipt sealed; every flag false (svd_removed aside)."""
    for f in fighters:
        if f not in FIGHTERS:
            raise ValueError(f"unknown fighter {f}")
    audit = bounds_audit({f: FIGHTERS[f] for f in fighters}, arena(stage))
    if not audit["ok"]:
        raise ValueError(f"bounds audit failed: {audit['failures']}")
    files = {
        "frameforge_arena.py": blender_script(stage, fighters),
        "arena.obj": emit_obj(stage),
        "arena.json": json.dumps(
            {"arena": arena(stage), "legal": legal_check(arena(stage)),
             "fighters": {f: FIGHTERS[f] for f in fighters},
             "protocol": FRAMEFORGE_PROTOCOL}, indent=1, sort_keys=True) + "\n",
        "README.txt": ("FrameForge local generation (MIT, no account/cloud)\n"
                       "Blender: blender --background --python "
                       "frameforge_arena.py -- arena.glb\n"
                       "No Blender: arena.obj is the same geometry.\n"
                       "Soft platforms are non-rigid one-way legal floors.\n"),
    }
    hashes = {n: hashlib.sha256(c.encode()).hexdigest()
              for n, c in sorted(files.items())}
    trits = [1, 1 if audit["legal"] else -1, 0, 1]
    pack = pack_i2s_hex(trits)
    note = (f"frameforge bundle {stage} fighters={list(fighters)} "
            f"files={len(files)} audit_ok={audit['ok']} blender=headless-local")
    return {"stage": stage, "fighters": list(fighters), "files": files,
            "sha256": hashes, "audit": audit, "i2s_hex": pack,
            "receipt": gaia_receipt(note, prev, pack),
            "flags": dict(FLAGS), "bind": BIND}

# --- slice 2026-12-26b: moveset bounds, launch KO, sag, disk bundle ---
# Parity: FrameForge data/movesets/*.json (6 common + 1 ult per fighter),
# python/frameforge/math_kb.py knockback/sakurai/launch_velocity (0.03),
# kill_percent.py threshold scan. Trajectory: knockback_decay_2d decay
# 0.51**0.05/frame + defender gravity/tick, from main top (0,4.5); landing
# on rigid main top or non-rigid soft tops (deflection 0 in trajectory;
# sag quantified separately). max_launch is bounds-audited only -- no
# source defines it as a speed cap, so it is not applied as one.
_COMMON = (
    {"id": "jab", "dmg": 4, "kbg": 30, "bkb": 12, "ang": 361},
    {"id": "tilt", "dmg": 9, "kbg": 80, "bkb": 28, "ang": 361},
    {"id": "smash", "dmg": 16, "kbg": 98, "bkb": 42, "ang": 40},
    {"id": "aerial", "dmg": 10, "kbg": 86, "bkb": 24, "ang": 361},
    {"id": "special", "dmg": 8, "kbg": 70, "bkb": 30, "ang": 50},
    {"id": "throw", "dmg": 8, "kbg": 60, "bkb": 50, "ang": 45},
)
MOVESETS = {
    "forge": _COMMON + ({"id": "ult_core_collapse", "dmg": 22, "kbg": 92,
                         "bkb": 58, "ang": 50, "hits": 1, "max_launch": 5.2},),
    "quill": _COMMON + ({"id": "ult_ridge_volley", "dmg": 5, "kbg": 70,
                         "bkb": 28, "ang": 38, "hits": 5, "max_launch": 4.6},),
    "relay": _COMMON + ({"id": "ult_codex_rift", "dmg": 14, "kbg": 78,
                         "bkb": 40, "ang": 70, "hits": 2, "max_launch": 4.8},),
    "vesper": _COMMON + ({"id": "ult_veil_plunge", "dmg": 6, "kbg": 62,
                          "bkb": 36, "ang": 62, "hits": 4, "max_launch": 4.1},),
}
SPAWNS = ((-30.0, 12.0), (30.0, 12.0))          # blender_script fighter spots
LEDGES = ((-84.0, 4.5), (84.0, 4.5))           # main x0 w168 -> edges +-84, top 4.5
LAUNCH_SPEED_SCALE, KB_DECAY = 0.03, 0.51 ** 0.05


def move(fighter, move_id):
    for m in MOVESETS[fighter]:
        if m["id"] == move_id:
            return dict(m)
    raise KeyError(f"{fighter}/{move_id}")


def kb_value(percent, mv, defender_weight):
    """math_kb.knockback(percent+dmg, dmg, weight, kbg, bkb), exact."""
    p, d = percent + mv["dmg"], float(mv["dmg"])
    inner = (p / 10.0) + (p * d / 20.0)
    return ((inner * (200.0 / (defender_weight + 100.0)) * 1.4) + 18.0) \
        * (mv["kbg"] / 100.0) + mv["bkb"]


def sakurai_angle(kb, raw_angle, grounded=True):
    if int(raw_angle) != 361:
        return float(raw_angle)
    return 0.0 if grounded and kb < 32.0 else 44.0


def kill_percent(mv, defender, threshold=150.0, step=0.5):
    """kill_percent.py parity: lowest pre-hit % (step grid) kb>=threshold."""
    if step <= 0:
        raise ValueError("step must be positive")
    pct = 0.0
    while pct <= 999.0:
        if kb_value(pct, mv, FIGHTERS[defender]["weight"]) >= threshold:
            return pct
        pct += step
    return None


def launch_ko(mv, defender, percent, start=(0.0, 4.5), facing=1,
              max_frames=600):
    """Simulate launch; outcome = KO edge, landed floor id, or timeout."""
    at = FIGHTERS[defender]
    kb = kb_value(percent, mv, at["weight"])
    ang = sakurai_angle(kb, mv["ang"], grounded=start[1] <= 4.5)
    speed = kb * LAUNCH_SPEED_SCALE
    vx = speed * math.cos(math.radians(ang)) * facing
    vy = speed * math.sin(math.radians(ang))
    x, y = float(start[0]), float(start[1])
    floors = [Floor(p) for p in PLATFORMS]
    for frame in range(1, max_frames + 1):
        x_prev, y_prev = x, y
        x += vx; y += vy
        edge = ko_edge(x, y)
        if edge:
            return {"outcome": edge, "frame": frame, "x": x, "y": y,
                    "kb": kb, "angle": ang, "speed": speed}
        if vy < 0:
            for f in floors:
                if f.spans(x) and y_prev >= f.top >= y:
                    return {"outcome": f"landed:{f.p['id']}", "frame": frame,
                            "x": x, "y": f.top, "kb": kb, "angle": ang,
                            "speed": speed}
        vx *= KB_DECAY
        vy = vy * KB_DECAY - at["gravity"]
    return {"outcome": "timeout", "frame": max_frames, "x": x, "y": y,
            "kb": kb, "angle": ang, "speed": speed}


def arena_ko_percent(mv, defender, start=(0.0, 4.5), facing=1, cap=400):
    """First integer pre-hit % whose launch trajectory KOs from start."""
    for pct in range(cap + 1):
        r = launch_ko(mv, defender, float(pct), start, facing)
        if r["outcome"] in ("left", "right", "top", "bottom"):
            return {"percent": pct, **{k: r[k] for k in
                    ("outcome", "frame", "kb", "angle")}}
    return None


def soft_floor_sag(fighter, settle=600):
    """Non-rigid legal floor under roster load: sag, recovery, rigid=0."""
    w = FIGHTERS[fighter]["weight"]
    soft, rigid = Floor(PLATFORMS[1]), Floor(PLATFORMS[0])
    for _ in range(settle):
        soft.step(load=w)
    sag, top_loaded = soft.deflection, soft.top
    for _ in range(settle):
        soft.step(load=0.0)
    return {"fighter": fighter, "weight": w, "sag": sag,
            "target": min(2.0, w / 113.0), "top_loaded": top_loaded,
            "recovered": soft.deflection, "rigid_deflection":
            rigid.step(load=w)}


def spawn_bounds():
    bz = BLASTZONES
    def margins(pt):
        return {"point": pt, "in_bounds": in_bounds(*pt),
                "to_left": pt[0] - bz["left"], "to_right": bz["right"] - pt[0],
                "to_top": bz["top"] - pt[1], "to_bottom": pt[1] - bz["bottom"]}
    return {"spawns": [margins(p) for p in SPAWNS],
            "ledges": [margins(p) for p in LEDGES],
            "ledge_to_side_blast": bz["right"] - LEDGES[1][0]}


def bounds_report(stage="hearth", fighters=("forge", "quill"),
                  prev="0000000000000000"):
    """Quantitative arena/fighter bounds: legal, audit, sag, spawns,
    smash+ult kill% (kb>=150) and arena KO% vs each selected defender."""
    rows = {}
    for atk in fighters:
        for mid in ("smash", MOVESETS[atk][-1]["id"]):
            mv = move(atk, mid)
            rows[f"{atk}:{mid}"] = {
                d: {"kill_percent_150": kill_percent(mv, d),
                    "arena_ko": arena_ko_percent(mv, d)}
                for d in fighters}
    report = {"stage": stage, "legal": legal_check(arena(stage)),
              "audit": bounds_audit({f: FIGHTERS[f] for f in fighters},
                                    arena(stage)),
              "sag": {f: soft_floor_sag(f) for f in fighters},
              "spawn_bounds": spawn_bounds(), "moves": rows,
              "note": "single-hit launch model; multi-hit ults (hits>1) understated",
              "flags": dict(FLAGS), "bind": BIND}
    pack = pack_i2s_hex([1, 1 if report["legal"]["legal"] else -1, 0, 1])
    report["i2s_hex"] = pack
    report["receipt"] = gaia_receipt(
        f"frameforge bounds {stage} fighters={list(fighters)} "
        f"legal={report['legal']['legal']} audit_ok={report['audit']['ok']}",
        prev, pack)
    return report


def write_generation_bundle(out_dir, stage="hearth",
                            fighters=("forge", "quill"), overwrite=False,
                            prev="0000000000000000"):
    """Adroit end-user in-house generation to disk (local only).
    Writes the generation_bundle file set + bounds_report.json +
    movesets.json. Refuses to clobber existing files unless overwrite.
    Blender headless script included; OBJ fallback needs no Blender."""
    from pathlib import Path
    bundle = generation_bundle(stage, fighters, prev)
    files = dict(bundle["files"])
    _rep = bounds_report(stage, fighters, prev)
    _rep["receipt"] = {k: v for k, v in _rep["receipt"].items()
                       if k != "ts_utc"}  # deterministic file bytes
    files["bounds_report.json"] = json.dumps(
        _rep, indent=1, sort_keys=True, default=str) + "\n"
    files["movesets.json"] = json.dumps(
        {f: list(MOVESETS[f]) for f in fighters}, indent=1,
        sort_keys=True) + "\n"
    out = Path(out_dir)
    existing = [n for n in files if (out / n).exists()]
    if existing and not overwrite:
        raise FileExistsError(f"refusing to overwrite: {sorted(existing)}")
    out.mkdir(parents=True, exist_ok=True)
    for name, content in sorted(files.items()):
        (out / name).write_text(content, encoding="utf-8")
    return {"dir": str(out), "files": sorted(files),
            "sha256": {n: hashlib.sha256(c.encode()).hexdigest()
                       for n, c in sorted(files.items())},
            "receipt": bundle["receipt"], "flags": dict(FLAGS),
            "bind": BIND, "blender": "headless-local-script",
            "fallback": "arena.obj"}
