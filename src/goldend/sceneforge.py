# SPDX-License-Identifier: MIT
"""Generative FrameForge end-user scenes (NOT the core game).

FrameForge the game (arena/fighters/blastzones) lives in frameforge.py.
This module is the generative surface for end users: imported GIS API
data -> StoneField 96-cell trit filter -> scaled heightfield mesh ->
headless Blender script + stdlib OBJ fallback, same geometry both ways.

Pipeline, all local/deterministic, flags false, loopback doctrine:
1. import_gis_geojson(): GeoJSON FeatureCollection/Feature/geometry as
   exported by a GIS API (dict or JSON text). No fetch: the end user
   imports a file they already have. Point/LineString/Polygon vertices
   carry properties.elevation|height|ele (metres, default 0).
2. stonefield_sample(): vertices binned into the StoneField 12x8=96
   grid over the data bbox; cell value = mean elevation, empty cells
   labelled coverage, never invented data.
3. filter parity: core junior_absmean (Winsor-P95, thr=0.5*scale) and
   JuniorDrive winsor_p95_i2s (gamma=mean min(|v|,cap), thr=0.5*gamma)
   are the same filter; on 96 cells their gaia I2_S hex must match
   bit-exact. filter_parity() proves it, scene gate requires it.
4. JuniorDrive scaling: LOD trit -1/0/+1 -> mesh grid 6x4 / 12x8 /
   24x16 (deterministic bilinear resample of the 12x8 field), Drive
   branch A/B/C q_threshold/z_safe + collision_horizon slope gate +
   structural_score. Scaling changes resolution only, never the
   underlying trit filter or bbox.
5. mesh parity: one canonical vertex/face list; emit_obj() and
   blender_script() embed that exact list, mesh_sha256 over canonical
   JSON; mesh_parity() re-parses the OBJ and checks the bpy script
   carries the same hash/counts. Blender binary absent here, so GLB
   is never claimed: script is compile-checked, OBJ is verified.
6. generate_scene(): any LOCAL generator callable(context)->floats|
   trits (model-agnostic, model_pull=false) modulates cell heights by
   trit*step; legal gate (slope/coverage/horizon/parity) accepts or
   rejects, never silently repairs.
"""
from __future__ import annotations
import hashlib, json, math
from pathlib import Path
from .core import PROTOCOL, RATE, BIND, FLAGS, junior_absmean, pack_i2s_hex, gaia_receipt
from .drive import BRANCHES, DriveConfig, winsor_p95_i2s, structural_score, collision_horizon
from .frameforge import quantize_generator_output
try:
    from .stonefield import CELLS as STONEFIELD_CELLS
except ImportError:
    STONEFIELD_CELLS = 96

GRID_W, GRID_H = 12, 8                     # StoneField 96 = 12x8
assert GRID_W * GRID_H == STONEFIELD_CELLS
LOD_GRIDS = {-1: (6, 4), 0: (12, 8), 1: (24, 16)}
MAX_FEATURES, MAX_VERTICES = 4096, 65536
RESTRICTED = ("01_Legal", "02_Assets")
SCENE_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                  "flags": dict(FLAGS), "surface": "frameforge-generative-scene",
                  "core_game": False, "gis_import": "geojson-local-file",
                  "fetch": False, "blender": "headless-local-script",
                  "glb_claim": False, "ue5_launch": False}


def _finite(v, what):
    f = float(v)
    if not math.isfinite(f):
        raise ValueError(f"{what} not finite: {v!r}")
    return f


def _vertices(geom):
    t, c = geom.get("type"), geom.get("coordinates")
    if t == "Point":
        return [c]
    if t in ("LineString", "MultiPoint"):
        return list(c)
    if t == "Polygon":
        return [p for ring in c for p in ring]
    if t == "MultiLineString":
        return [p for line in c for p in line]
    if t == "MultiPolygon":
        return [p for poly in c for ring in poly for p in ring]
    raise ValueError(f"unsupported GIS geometry {t!r}")


def import_gis_geojson(doc):
    """Imported GIS API data (GeoJSON dict or JSON text) -> vertex list.

    Returns [{lon, lat, elevation_m, name}] + bbox + counts. Rejects
    non-GeoJSON, out-of-range lon/lat, non-finite values, oversize.
    No network: fetch flag stays false by construction."""
    if isinstance(doc, (str, bytes)):
        doc = json.loads(doc)
    if not isinstance(doc, dict):
        raise ValueError("GIS import must be a GeoJSON object")
    feats = doc.get("features") if doc.get("type") == "FeatureCollection" \
        else [doc] if doc.get("type") in ("Feature",) else \
        [{"type": "Feature", "geometry": doc, "properties": {}}]
    if not feats or len(feats) > MAX_FEATURES:
        raise ValueError(f"feature count {len(feats or [])} outside 1..{MAX_FEATURES}")
    verts = []
    for f in feats:
        geom = f.get("geometry") or {}
        props = f.get("properties") or {}
        elev = next((props[k] for k in ("elevation", "height", "ele")
                     if k in props), 0.0)
        elev = _finite(elev, "elevation")
        for p in _vertices(geom):
            if len(p) < 2:
                raise ValueError(f"bad coordinate {p!r}")
            lon, lat = _finite(p[0], "lon"), _finite(p[1], "lat")
            if not -180.0 <= lon <= 180.0 or not -90.0 <= lat <= 90.0:
                raise ValueError(f"lon/lat out of range {(lon, lat)}")
            z = _finite(p[2], "z") if len(p) > 2 and p[2] is not None else elev
            verts.append({"lon": lon, "lat": lat, "elevation_m": z,
                          "name": str(props.get("name", ""))[:64]})
            if len(verts) > MAX_VERTICES:
                raise ValueError(f"vertex count exceeds {MAX_VERTICES}")
    lons = [v["lon"] for v in verts]; lats = [v["lat"] for v in verts]
    return {"vertices": verts, "features": len(feats),
            "bbox": {"lon_min": min(lons), "lon_max": max(lons),
                     "lat_min": min(lats), "lat_max": max(lats)},
            "source": "imported-geojson", "fetch": False}


def load_gis_file(path):
    """End-user local GIS file import; restricted trees never traversed."""
    p = Path(path)
    if any(part in RESTRICTED for part in p.parts):
        raise PermissionError(f"restricted tree refused: {path}")
    return import_gis_geojson(p.read_text(encoding="utf-8"))


def stonefield_sample(gis):
    """Bin GIS vertices into StoneField 12x8; mean elevation per cell."""
    bb = gis["bbox"]
    span_lon = max(bb["lon_max"] - bb["lon_min"], 1e-12)
    span_lat = max(bb["lat_max"] - bb["lat_min"], 1e-12)
    sums, counts = [0.0] * STONEFIELD_CELLS, [0] * STONEFIELD_CELLS
    for v in gis["vertices"]:
        cx = min(GRID_W - 1, int((v["lon"] - bb["lon_min"]) / span_lon * GRID_W))
        cy = min(GRID_H - 1, int((v["lat"] - bb["lat_min"]) / span_lat * GRID_H))
        i = cy * GRID_W + cx
        sums[i] += v["elevation_m"]; counts[i] += 1
    cells = [sums[i] / counts[i] if counts[i] else 0.0
             for i in range(STONEFIELD_CELLS)]
    covered = sum(1 for c in counts if c)
    return {"cells": cells, "counts": counts, "covered_cells": covered,
            "coverage": covered / STONEFIELD_CELLS,
            "grid": [GRID_W, GRID_H], "bbox": bb}


def filter_parity(cells):
    """junior_absmean vs JuniorDrive winsor_p95_i2s: same filter, exact.
    Input is mean-centred elevation anomaly (raw elevation ~220m would
    saturate every trit +1); mesh field keeps absolute elevation."""
    mean = sum(cells) / len(cells)
    anomaly = [c - mean for c in cells]
    core = junior_absmean(anomaly)
    drive = winsor_p95_i2s(anomaly)
    return {"parity_exact": core["i2s_hex"] == drive["i2s_hex"],
            "core_i2s_hex": core["i2s_hex"], "drive_i2s_hex": drive["i2s_hex"],
            "core_scale": core["scale"], "drive_gamma": drive["gamma"],
            "trits": core["trits"], "active": core["active"],
            "structural_score": structural_score(drive)}


def _resample(cells, w, h):
    """Deterministic bilinear resample of 12x8 field to w x h."""
    out = []
    for y in range(h):
        fy = y * (GRID_H - 1) / max(h - 1, 1)
        y0, y1 = int(fy), min(int(fy) + 1, GRID_H - 1)
        ty = fy - y0
        for x in range(w):
            fx = x * (GRID_W - 1) / max(w - 1, 1)
            x0, x1 = int(fx), min(int(fx) + 1, GRID_W - 1)
            tx = fx - x0
            top = cells[y0 * GRID_W + x0] * (1 - tx) + cells[y0 * GRID_W + x1] * tx
            bot = cells[y1 * GRID_W + x0] * (1 - tx) + cells[y1 * GRID_W + x1] * tx
            out.append(top * (1 - ty) + bot * ty)
    return out


def drive_scaling(cells, lod_trit=0, branch="C", size_m=120.0):
    """JuniorDrive scaling: LOD grid + branch gate over field slope."""
    if lod_trit not in LOD_GRIDS:
        raise ValueError("lod_trit must be -1, 0 or +1")
    if branch not in BRANCHES:
        raise ValueError(f"unknown JuniorDrive branch {branch}")
    w, h = LOD_GRIDS[lod_trit]
    field = _resample(cells, w, h)
    cfg = DriveConfig(branch)
    dx = size_m / max(w - 1, 1)
    slopes = [abs(field[y * w + x + 1] - field[y * w + x]) / dx
              for y in range(h) for x in range(w - 1)]
    mean_slope = sum(slopes) / len(slopes) if slopes else 0.0
    # slope through the Drive horizon gate (sim only): z normalised by
    # branch z_safe, speed proxy 5*(1+mean_slope) vs target 5
    horizon = collision_horizon(mean_slope / cfg.z_safe,
                                5.0 * (1.0 + mean_slope), cfg.q_threshold)
    return {"lod_trit": lod_trit, "grid": [w, h], "field": field,
            "branch": branch, "q_threshold": cfg.q_threshold,
            "z_safe": cfg.z_safe, "size_m": size_m,
            "mean_slope": round(mean_slope, 6),
            "max_slope": round(max(slopes), 6) if slopes else 0.0,
            "horizon": horizon,
            "mesh_vertices": w * h, "mesh_faces": (w - 1) * (h - 1) * 2,
            "i2s_bytes": (w * h + 3) // 4}


def build_mesh(scaling, height_scale=1.0):
    """Canonical heightfield mesh: vertices (x, elev, z), triangle faces."""
    w, h = scaling["grid"]; size = scaling["size_m"]
    verts = []
    for y in range(h):
        for x in range(w):
            verts.append([round(-size / 2 + size * x / max(w - 1, 1), 6),
                          round(scaling["field"][y * w + x] * height_scale, 6),
                          round(-size / 2 + size * y / max(h - 1, 1), 6)])
    faces = []
    for y in range(h - 1):
        for x in range(w - 1):
            a, b, c, d = y * w + x, y * w + x + 1, (y + 1) * w + x, (y + 1) * w + x + 1
            faces += [[a, c, b], [b, c, d]]
    canon = json.dumps({"vertices": verts, "faces": faces},
                       sort_keys=True, separators=(",", ":"))
    return {"vertices": verts, "faces": faces,
            "mesh_sha256": hashlib.sha256(canon.encode()).hexdigest()}


def emit_obj(mesh, name="frameforge_scene"):
    lines = [f"# FrameForge generative scene {PROTOCOL} end-user GIS mesh",
             f"# mesh_sha256 {mesh['mesh_sha256']}", f"o {name}"]
    lines += [f"v {x} {y} {z}" for x, y, z in mesh["vertices"]]
    lines += ["f " + " ".join(str(i + 1) for i in f) for f in mesh["faces"]]
    return "\n".join(lines) + "\n"


def blender_script(mesh, name="FrameForgeScene"):
    """Deterministic bpy: same canonical vertices/faces as emit_obj.
    Run: blender --background --python frameforge_scene.py -- scene.glb"""
    return "\n".join([
        "# SPDX-License-Identifier: MIT",
        f"# FrameForge generative end-user scene {PROTOCOL} headless",
        f"# mesh_sha256 {mesh['mesh_sha256']}",
        "import bpy, sys",
        'argv = sys.argv',
        'out = argv[argv.index("--") + 1] if "--" in argv else "scene.glb"',
        "bpy.ops.wm.read_factory_settings(use_empty=True)",
        f"verts = {mesh['vertices']!r}",
        f"faces = {mesh['faces']!r}",
        f'mesh = bpy.data.meshes.new("{name}Mesh")',
        "mesh.from_pydata(verts, [], faces)",
        "mesh.update()",
        f'obj = bpy.data.objects.new("{name}", mesh)',
        "bpy.context.collection.objects.link(obj)",
        'bpy.ops.export_scene.gltf(filepath=out, export_format="GLB")',
        'print("wrote", out)',
    ]) + "\n"


def mesh_parity(mesh):
    """OBJ re-parse == canonical mesh; bpy script carries same hash/list."""
    obj = emit_obj(mesh)
    verts = [[float(t) for t in ln.split()[1:4]]
             for ln in obj.splitlines() if ln.startswith("v ")]
    faces = [[int(t) - 1 for t in ln.split()[1:4]]
             for ln in obj.splitlines() if ln.startswith("f ")]
    script = blender_script(mesh)
    compile(script, "frameforge_scene.py", "exec")  # syntax only, no bpy run
    return {"obj_vertices_exact": verts == mesh["vertices"],
            "obj_faces_exact": faces == mesh["faces"],
            "bpy_hash_present": mesh["mesh_sha256"] in script,
            "bpy_vertices_exact": repr(mesh["vertices"]) in script,
            "bpy_faces_exact": repr(mesh["faces"]) in script,
            "bpy_compile_ok": True, "glb_claim": False,
            "parity_exact": verts == mesh["vertices"]
            and faces == mesh["faces"] and mesh["mesh_sha256"] in script}


def legal_gate(sample, parity, scaling, mparity, max_slope=2.0,
               min_coverage=0.25):
    checks = {
        "filter_parity_exact": parity["parity_exact"],
        "mesh_parity_exact": mparity["parity_exact"],
        "coverage": sample["coverage"] >= min_coverage,
        "slope": scaling["max_slope"] <= max_slope,
        "drive_horizon_clear": not scaling["horizon"]["horizon_breach"],
        "flags_false": not any(FLAGS[k] for k in
                               ("mint", "socket", "fetch", "model_pull",
                                "ue5_launch", "ml_kem")),
    }
    return {"legal": all(checks.values()), "checks": checks}


def build_scene(gis_doc, lod_trit=0, branch="C", prev="0" * 16,
                height_scale=1.0):
    """GIS import -> StoneField -> filter parity -> Drive scaling -> mesh."""
    gis = gis_doc if isinstance(gis_doc, dict) and "vertices" in gis_doc \
        else import_gis_geojson(gis_doc)
    sample = stonefield_sample(gis)
    parity = filter_parity(sample["cells"])
    scaling = drive_scaling(sample["cells"], lod_trit, branch)
    mesh = build_mesh(scaling, height_scale)
    mparity = mesh_parity(mesh)
    legal = legal_gate(sample, parity, scaling, mparity)
    pack = pack_i2s_hex(parity["trits"])
    note = (f"frameforge scene gis_features={gis['features']} "
            f"coverage={sample['coverage']:.3f} lod={lod_trit} "
            f"filter_parity={parity['parity_exact']} "
            f"mesh_parity={mparity['parity_exact']} legal={legal['legal']}")
    return {"accepted": legal["legal"], "legal": legal,
            "gis": {"features": gis["features"], "vertices": len(gis["vertices"]),
                    "bbox": gis["bbox"], "source": gis["source"]},
            "stonefield": {"grid": sample["grid"],
                           "covered_cells": sample["covered_cells"],
                           "coverage": sample["coverage"]},
            "filter": {k: parity[k] for k in
                       ("parity_exact", "core_i2s_hex", "drive_i2s_hex",
                        "active", "structural_score")},
            "scaling": {k: scaling[k] for k in
                        ("lod_trit", "grid", "branch", "q_threshold", "z_safe",
                         "mean_slope", "max_slope", "horizon",
                         "mesh_vertices", "mesh_faces", "i2s_bytes")},
            "mesh": mesh, "mesh_parity": mparity, "i2s_hex": pack,
            "receipt": gaia_receipt(note, prev, pack),
            "protocol": SCENE_PROTOCOL}


def generate_scene(generator, gis_doc, lod_trit=0, branch="C",
                   step_m=2.0, prev="0" * 16):
    """Model-agnostic local generator modulates StoneField cells by
    trit*step_m; legal gate decides, rejection is never repaired."""
    if not callable(generator):
        raise ValueError("generator must be a local callable")
    gis = gis_doc if isinstance(gis_doc, dict) and "vertices" in gis_doc \
        else import_gis_geojson(gis_doc)
    sample = stonefield_sample(gis)
    q = quantize_generator_output(
        generator({"bbox": gis["bbox"], "cells": list(sample["cells"]),
                   "grid": [GRID_W, GRID_H], "protocol": SCENE_PROTOCOL}),
        n=STONEFIELD_CELLS)
    cells = [c + t * step_m for c, t in zip(sample["cells"], q["trits"])]
    parity = filter_parity(cells)
    scaling = drive_scaling(cells, lod_trit, branch)
    mesh = build_mesh(scaling)
    mparity = mesh_parity(mesh)
    legal = legal_gate(sample, parity, scaling, mparity)
    note = (f"frameforge generate scene legal={legal['legal']} "
            f"active={parity['active']} model_pull=false core_game=false")
    return {"accepted": legal["legal"], "legal": legal, "trits": q["trits"],
            "i2s_hex": q["i2s_hex"], "filter_parity": parity["parity_exact"],
            "gis": {"features": gis["features"], "vertices": len(gis["vertices"]),
                    "bbox": gis["bbox"], "source": gis["source"]},
            "stonefield": {"grid": sample["grid"],
                           "covered_cells": sample["covered_cells"],
                           "coverage": sample["coverage"]},
            "filter": {k: parity[k] for k in
                       ("parity_exact", "core_i2s_hex", "drive_i2s_hex",
                        "active", "structural_score")},
            "scaling": {k: scaling[k] for k in
                        ("lod_trit", "grid", "branch", "q_threshold", "z_safe",
                         "mean_slope", "max_slope", "horizon",
                         "mesh_vertices", "mesh_faces", "i2s_bytes")},
            "mesh": mesh if legal["legal"] else None,
            "mesh_parity": mparity,
            "receipt": gaia_receipt(note, prev, q["i2s_hex"])}


def scene_bundle(gis_doc, lod_trit=0, branch="C", prev="0" * 16,
                 generator=None, step_m=2.0):
    """Adroit end-user file set: bpy script + OBJ + scene JSON + README.
    generator=None: imported GIS mesh as-is. generator="agi": JuniorAGI
    composition injection. Any other local callable: injected model.
    Illegal generated scenes raise; never silently repaired."""
    if generator is None:
        scene = build_scene(gis_doc, lod_trit, branch, prev)
        model = {"source": "none-imported-gis", "model_pull": False,
                 "legal_gated": True}
    else:
        scene = inject_agi_model(gis_doc,
                                 None if generator == "agi" else generator,
                                 lod_trit=lod_trit, branch=branch,
                                 step_m=step_m, prev=prev)
        model = scene["model"]
    if not scene["accepted"]:
        raise ValueError(f"scene legal gate failed: {scene['legal']['checks']}")
    files = {
        "frameforge_scene.py": blender_script(scene["mesh"]),
        "scene.obj": emit_obj(scene["mesh"]),
        "scene.json": json.dumps(
            {**{k: scene[k] for k in ("gis", "stonefield", "filter",
                                      "scaling", "mesh_parity", "legal")},
             "protocol": SCENE_PROTOCOL, "model": model,
             "mesh_sha256": scene["mesh"]["mesh_sha256"],
             "i2s_hex": scene["i2s_hex"]},
            indent=1, sort_keys=True) + "\n",
        "README.txt": ("FrameForge generative scene (MIT, no account/cloud)\n"
                       "Not the core game: end-user scene from imported GIS data.\n"
                       "Blender: blender --background --python "
                       "frameforge_scene.py -- scene.glb\n"
                       "No Blender: scene.obj is the same mesh "
                       "(mesh_sha256 parity).\n"),
    }
    return {"files": files,
            "sha256": {n: hashlib.sha256(c.encode()).hexdigest()
                       for n, c in sorted(files.items())},
            "scene": {k: scene[k] for k in
                      ("accepted", "legal", "filter", "scaling",
                       "mesh_parity", "i2s_hex")},
            "model": model,
            "receipt": scene["receipt"], "flags": dict(FLAGS), "bind": BIND}


def sample_gis():
    """Deterministic SYNTHETIC GIS fixture (labelled, not real GIS data):
    96 point features on a lon/lat lattice, analytic elevation."""
    feats = []
    for gy in range(GRID_H):
        for gx in range(GRID_W):
            lon, lat = -86.60 + gx * 0.01, 39.10 + gy * 0.01
            elev = round(220.0 + 18.0 * math.sin(gx * 0.7) * math.cos(gy * 0.9)
                         + gx * 1.5 - gy, 3)
            feats.append({"type": "Feature",
                          "geometry": {"type": "Point",
                                       "coordinates": [lon, lat]},
                          "properties": {"elevation": elev,
                                         "name": f"synthetic-{gx}-{gy}"}})
    return {"type": "FeatureCollection", "features": feats,
            "synthetic_fixture": True}


def inference(prev="0" * 16):
    """Desktop/manifest entry: synthetic GIS scene, all parity gates."""
    scene = build_scene(sample_gis(), lod_trit=0, branch="C", prev=prev)
    return {"accepted": scene["accepted"], "core_game": False,
            "gis_features": scene["gis"]["features"],
            "coverage": scene["stonefield"]["coverage"],
            "filter_parity": scene["filter"]["parity_exact"],
            "mesh_parity": scene["mesh_parity"]["parity_exact"],
            "mesh_vertices": scene["scaling"]["mesh_vertices"],
            "mesh_faces": scene["scaling"]["mesh_faces"],
            "mesh_sha256": scene["mesh"]["mesh_sha256"],
            "i2s_hex": scene["i2s_hex"], "receipt": scene["receipt"],
            "flags": dict(FLAGS), "bind": BIND}

# --- AGI local model injection (full-stack, model-agnostic, legal-gated) ---
# Injection point for the trained in-house local model: formation-6
# STE+JEPA proxy (426,624 params, ppl 42.66, const lambda=0.75, seal
# c31bb1dec2e27aa0) is the trained artifact; it is NOT the 4B target.
# Any local model plugs in as callable(context)->floats|trits through
# inject_agi_model(); the default generator is JuniorAGI composition
# (AGI_SDK route -> Omega -> Stock maths -> blackbox -> web3node),
# hash-seeded from its stage closes. That default is a deterministic
# composition surface, not a neural-inference claim. Output only ever
# enters the scene through junior_absmean trits + legal gate; illegal
# proposals are rejected, never repaired. model_pull=false, no network.
TRAINED_IN_HOUSE = {"params": 426624, "is_4b": False, "val_ppl": 42.66,
                    "formation": 6, "rounds": 12, "lambda_const": 0.75,
                    "seal": "c31bb1dec2e27aa0",
                    "label": "STE+JEPA trained proxy, own corpus, x86 measured"}


def agi_scene_generator(task="frameforge generative scene"):
    """Default local AGI generator: JuniorAGI stage closes seed 96 floats."""
    from . import junioragi
    agi = junioragi.inference(task=task)
    seed = "".join(agi["stage_closes"])

    def generator(context):
        cells = context.get("cells") or [0.0] * STONEFIELD_CELLS
        out = []
        for i in range(STONEFIELD_CELLS):
            h = hashlib.sha256(f"{seed}:{i}:{cells[i]:.6f}".encode()).digest()
            out.append((int.from_bytes(h[:4], "big") / 2**32) * 2.0 - 1.0)
        return out

    generator.agi = {"stages": agi["stages"], "stage_closes": agi["stage_closes"],
                     "accepted": agi["accepted"], "task": task}
    return generator


def inject_agi_model(gis_doc, generator=None, task="frameforge generative scene",
                     lod_trit=0, branch="C", step_m=2.0, prev="0" * 16):
    """Inject a local model into the generative scene, legal-gated.

    generator=None -> JuniorAGI composition default. Any other local
    callable (trained in-house checkpoint wrapper, GGUF probe, script)
    is equally accepted: model-agnostic, vendor_lock=false."""
    source = "junioragi-composition-local" if generator is None \
        else "injected-local-callable"
    gen = agi_scene_generator(task) if generator is None else generator
    if not callable(gen):
        raise ValueError("injected model must be a local callable")
    out = generate_scene(gen, gis_doc, lod_trit=lod_trit, branch=branch,
                         step_m=step_m, prev=prev)
    out["model"] = {"source": source, "model_agnostic": True,
                    "vendor_lock": False, "model_pull": False,
                    "network": False, "legal_gated": True,
                    "trained_in_house": dict(TRAINED_IN_HOUSE),
                    "agi": getattr(gen, "agi", None)}
    return out
