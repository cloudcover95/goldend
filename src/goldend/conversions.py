# SPDX-License-Identifier: MIT
"""JuniorHome production conversion + interconnectivity fabric (pack98).

One canonical mesh/data/trit conversion surface for every production
file class in JuniorHome, plus a whole-tree inventory that classifies
every file (production / test / docs / seal-sprawl / binary-opaque),
maps its format to a conversion route (or an explicit gated/opaque
label -- never a silent gap), and extracts Python internal import
edges so interconnectivity is measured, not asserted.

CAD/Blender: canonical vertices/faces -> OBJ / STL(ascii+binary) /
PLY / glTF(JSON, embedded buffer) / GLB(binary, stdlib struct) /
DXF(3DFACE) / OpenSCAD polyhedron / G-code dry-run / deterministic
bpy script, with parsers back for OBJ/STL/PLY/glTF/GLB. GLB emitted
here is a real stdlib-written binary container, parse-verified in
tests; that is NOT a Blender render claim (no Blender binary on this
host, glb_render_claim=False, watts_measured=False). The Blender
add-on (blender_ext/juniorcloud_omega) stays the GUI/headless plugin
surface; this module is the stdlib host side it interconnects with.

Reference video supplied by Cloud 2026-12-27
(https://youtu.be/trWLt1C14vE) could not be read: public fetch
returned HTTP 429, not retried. Its content is therefore UNREAD and
nothing here is attributed to it; CAD/Blender design follows the
in-tree blender_ext / SceneForge / Omega surfaces.

Invariants: goldend-osai-omega/1, rate 0.05, loopback only, flags
false, no SVD, no parquet, 01_Legal/02_Assets refused, rejected-not-
repaired on non-finite / out-of-range input, close_256 chain rule.
"""
from __future__ import annotations
import ast, base64, csv, hashlib, io, json, math, pathlib, re, struct
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

REFERENCE_VIDEO = {"url": "https://youtu.be/trWLt1C14vE",
                   "read": False, "status": "public_fetch_http_429_not_retried",
                   "attributed_claims": []}
FORBIDDEN_PARTS = {"01_Legal", "02_Assets"}

# format -> (kind, routes, status) ; status: exact|lossy_labelled|gated|opaque
FORMAT_REGISTRY = {
 "py":    ("code",   ["ast_import_graph", "compileall", "json_manifest"], "exact"),
 "c":     ("code",   ["c11_compile_optional", "json_manifest"], "exact"),
 "h":     ("code",   ["c11_compile_optional", "json_manifest"], "exact"),
 "rs":    ("code",   ["json_manifest"], "gated_no_rust_toolchain_claim"),
 "swift": ("code",   ["json_manifest"], "gated_no_swift_toolchain_claim"),
 "js":    ("code",   ["json_manifest"], "exact"),
 "tsx":   ("code",   ["json_manifest"], "exact"),
 "lua":   ("code",   ["json_manifest"], "exact"),
 "sh":    ("code",   ["json_manifest"], "exact"),
 "zsh":   ("code",   ["json_manifest"], "exact"),
 "html":  ("ui",     ["zero_cdn_scan", "json_manifest"], "exact"),
 "css":   ("ui",     ["json_manifest"], "exact"),
 "svg":   ("ui",     ["json_manifest"], "exact"),
 "md":    ("docs",   ["json_manifest", "trit_embed"], "exact"),
 "txt":   ("docs",   ["json_manifest", "trit_embed"], "exact"),
 "json":  ("data",   ["jsonl", "toml", "csv_records", "trit_embed"], "exact"),
 "jsonl": ("data",   ["json", "csv_records", "trit_embed"], "exact"),
 "toml":  ("data",   ["json", "jsonl"], "exact"),
 "yml":   ("data",   ["json_manifest"], "gated_no_yaml_parser_stdlib"),
 "yaml":  ("data",   ["json_manifest"], "gated_no_yaml_parser_stdlib"),
 "csv":   ("data",   ["json_records", "jsonl"], "exact"),
 "scad":  ("cad",    ["openscad_polyhedron", "obj_via_mesh", "json_manifest"],
           "gated_no_openscad_binary_claim"),
 "obj":   ("cad",    ["stl", "ply", "gltf", "glb", "dxf", "scad", "gcode_dry",
                      "bpy_script"], "exact"),
 "stl":   ("cad",    ["obj", "ply", "gltf", "glb", "dxf", "scad"], "exact"),
 "ply":   ("cad",    ["obj", "stl", "gltf", "glb"], "exact"),
 "gltf":  ("cad",    ["obj", "stl", "ply", "glb"], "exact"),
 "glb":   ("cad",    ["obj", "stl", "ply", "gltf"], "exact"),
 "dxf":   ("cad",    ["json_manifest"], "lossy_labelled_3dface_only"),
 "gcode": ("cad",    ["json_manifest"], "dry_run_only_never_machine"),
 "trit":  ("trit",   ["i2s_gaia", "i2s_ms", "base243", "bitcos", "csr_ternary"],
           "exact"),
 "so":    ("binary", ["sha256_manifest"], "opaque_never_text_routed"),
 "gguf":  ("binary", ["sha256_manifest"], "opaque_probe_only_no_download"),
 "bin":   ("binary", ["sha256_manifest"], "opaque_never_text_routed"),
 "desktop": ("config", ["json_manifest"], "exact"),
 "rules": ("config", ["json_manifest"], "exact"),
 "tas":   ("config", ["json_manifest"], "exact"),
 "gitignore": ("config", ["json_manifest"], "exact"),
 "":      ("config", ["json_manifest"], "exact"),
}
MESH_FORMATS = ("obj", "stl", "stl_binary", "ply", "gltf", "glb",
                "dxf", "scad", "gcode_dry", "bpy_script")
PRODUCTION_TOPS = {"kernel", "ports", "src", "brain", "junioros", "web3node",
                   "cad", "blender_ext", "ui", "config", "catalog", "native",
                   "rails", "surfaces", "app", "SwiftApp", "BitNet-Intel",
                   "trit_mcp", "deployment", "ardour_ext", "examples",
                   "archive", "vaults"}
INTERNAL_ROOTS = {"kernel", "ports", "brain", "junioros", "web3node", "src",
                  "catalog", "cad", "blender_ext", "goldend"}

def _refuse_forbidden(path) -> None:
    parts = set(pathlib.PurePosixPath(str(path).replace("\\", "/")).parts)
    if parts & FORBIDDEN_PARTS:
        raise ValueError(f"forbidden path refused: {path}")

def classify_path(rel: str) -> dict:
    """Every JuniorHome file gets exactly one tier; no silent gaps."""
    _refuse_forbidden(rel)
    p = pathlib.PurePosixPath(rel)
    name, top = p.name, (p.parts[0] if len(p.parts) > 1 else "")
    ext = name.rsplit(".", 1)[-1].lower() if "." in name[1:] else ""
    if name in (".gitignore",): ext = "gitignore"
    fmt = FORMAT_REGISTRY.get(ext)
    if fmt is None:
        fmt = ("binary", ["sha256_manifest"], "opaque_unknown_ext")
    if "advance" in name or "_seal" in name:
        tier = "seal_sprawl_passive"
    elif name.startswith("test_") or "/tests/" in f"/{rel}":
        tier = "test"
    elif top in ("docs", "packs") or ext in ("md", "txt") and top not in PRODUCTION_TOPS:
        tier = "docs"
    elif top == "scripts":
        tier = "production" if ("_prod" in name or not name.startswith("advance")) \
            else "seal_sprawl_passive"
    elif top in PRODUCTION_TOPS or (not top and ext in ("py", "toml", "md")):
        tier = "production"
    else:
        tier = "support"
    return {"path": rel, "top": top or ".", "ext": ext, "kind": fmt[0],
            "routes": list(fmt[1]), "route_status": fmt[2], "tier": tier}

def _py_imports(text: str):
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return [], True
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names: mods.add(a.name)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            mods.add(node.module)
    return sorted(m for m in mods if m.split(".")[0] in INTERNAL_ROOTS), False

def inventory(root) -> dict:
    """Whole-tree conversion/interconnect audit. Reads names + Python
    AST imports only; binary files are hashed by size/ext, never
    text-routed; 01_Legal/02_Assets refused if present."""
    root = pathlib.Path(root)
    if not root.is_dir():
        raise ValueError(f"inventory root missing: {root}")
    files, edges, syntax_errors = [], [], []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or ".git" in p.parts or "__pycache__" in p.parts:
            continue
        rel = p.relative_to(root).as_posix()
        c = classify_path(rel)
        c["bytes"] = p.stat().st_size
        files.append(c)
        if c["ext"] == "py" and c["tier"] in ("production", "test"):
            mods, bad = _py_imports(p.read_text(errors="ignore"))
            if bad: syntax_errors.append(rel)
            for m in mods:
                edges.append({"from": rel, "to_module": m})
    tiers, kinds, tops, exts = {}, {}, {}, {}
    for f in files:
        for d, k in ((tiers, f["tier"]), (kinds, f["kind"]),
                     (tops, f["top"]), (exts, f["ext"] or "(none)")):
            d[k] = d.get(k, 0) + 1
    prod = [f for f in files if f["tier"] == "production"]
    unrouted = [f["path"] for f in prod if not f["routes"]]
    gated = sorted({f["ext"] for f in prod
                    if f["route_status"].startswith("gated")})
    opaque = sorted({f["ext"] for f in prod
                     if f["route_status"].startswith("opaque")})
    canon = json.dumps({"files": len(files), "tiers": tiers, "exts": exts,
                        "edges": len(edges)}, sort_keys=True)
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "root_name": root.name,
            "files_total": len(files), "tiers": tiers, "kinds": kinds,
            "tops": tops, "exts": exts,
            "production_files": len(prod),
            "production_bytes": sum(f["bytes"] for f in prod),
            "production_unrouted": unrouted,
            "production_gated_exts": gated,
            "production_opaque_exts": opaque,
            "import_edges": len(edges),
            "import_edge_sample": edges[:20],
            "syntax_errors": syntax_errors,
            "cad_files": [f["path"] for f in files if f["kind"] == "cad"],
            "reference_video": dict(REFERENCE_VIDEO),
            "inventory_sha256": hashlib.sha256(canon.encode()).hexdigest(),
            "watts_measured": False}

# --- canonical mesh ---
def check_mesh(mesh) -> dict:
    verts, faces = mesh.get("vertices"), mesh.get("faces")
    if not verts or not faces:
        raise ValueError("mesh needs vertices+faces, rejected not repaired")
    v = []
    for row in verts:
        if len(row) != 3 or any(not math.isfinite(float(x)) for x in row):
            raise ValueError("non-finite vertex rejected, not repaired")
        v.append([float(x) for x in row])
    f = []
    for row in faces:
        if len(row) not in (3, 4) or any(
                not isinstance(i, int) or isinstance(i, bool)
                or i < 0 or i >= len(v) for i in row):
            raise ValueError("face index rejected, not repaired")
        f.append([int(i) for i in row])
    canon = json.dumps({"vertices": v, "faces": f}, sort_keys=True)
    return {"vertices": v, "faces": f, "name": str(mesh.get("name", "junior_mesh")),
            "mesh_sha256": hashlib.sha256(canon.encode()).hexdigest()}

def triangles(mesh):
    m = check_mesh(mesh); out = []
    for f in m["faces"]:
        out.append(f[:3])
        if len(f) == 4: out.append([f[0], f[2], f[3]])
    return out

def _normal(a, b, c):
    u = [b[i] - a[i] for i in range(3)]; w = [c[i] - a[i] for i in range(3)]
    n = [u[1]*w[2]-u[2]*w[1], u[2]*w[0]-u[0]*w[2], u[0]*w[1]-u[1]*w[0]]
    ln = math.sqrt(sum(x*x for x in n))
    return [x/ln for x in n] if ln > 0 else [0.0, 0.0, 0.0]

def emit_obj(mesh) -> str:
    m = check_mesh(mesh)
    lines = [f"# juniorcloud conversions {PROTOCOL}",
             f"# mesh_sha256 {m['mesh_sha256']}", f"o {m['name']}"]
    lines += [f"v {x!r} {y!r} {z!r}" for x, y, z in m["vertices"]]
    lines += ["f " + " ".join(str(i+1) for i in f) for f in m["faces"]]
    return "\n".join(lines) + "\n"

def parse_obj(text: str) -> dict:
    verts, faces = [], []
    for line in text.splitlines():
        t = line.split()
        if not t: continue
        if t[0] == "v": verts.append([float(x) for x in t[1:4]])
        elif t[0] == "f":
            faces.append([int(x.split("/")[0]) - 1 for x in t[1:]])
    return check_mesh({"vertices": verts, "faces": faces})

def emit_stl(mesh, binary=False):
    m = check_mesh(mesh); tris = triangles(m)
    if binary:
        out = bytearray(b"juniorcloud conversions binary STL".ljust(80, b"\0"))
        out += struct.pack("<I", len(tris))
        for f in tris:
            a, b, c = (m["vertices"][i] for i in f)
            out += struct.pack("<12fH", *_normal(a, b, c), *a, *b, *c, 0)
        return bytes(out)
    lines = [f"solid {m['name']}"]
    for f in tris:
        a, b, c = (m["vertices"][i] for i in f)
        n = _normal(a, b, c)
        lines.append(f" facet normal {n[0]!r} {n[1]!r} {n[2]!r}")
        lines.append("  outer loop")
        lines += [f"   vertex {x!r} {y!r} {z!r}" for x, y, z in (a, b, c)]
        lines += ["  endloop", " endfacet"]
    lines.append(f"endsolid {m['name']}")
    return "\n".join(lines) + "\n"

def parse_stl(data) -> dict:
    if isinstance(data, (bytes, bytearray)) and len(data) >= 84:
        n = struct.unpack("<I", data[80:84])[0]
        if len(data) == 84 + 50 * n:
            verts, faces, idx = [], [], {}
            for k in range(n):
                vals = struct.unpack("<12fH", data[84+50*k:84+50*(k+1)])
                face = []
                for j in range(3):
                    v = tuple(vals[3+3*j:6+3*j])
                    if v not in idx:
                        idx[v] = len(verts); verts.append(list(v))
                    face.append(idx[v])
                faces.append(face)
            return check_mesh({"vertices": verts, "faces": faces})
        data = data.decode("utf-8", "replace")
    verts, faces, idx, cur = [], [], {}, []
    for line in str(data).splitlines():
        t = line.split()
        if len(t) == 4 and t[0] == "vertex":
            v = tuple(float(x) for x in t[1:4])
            if v not in idx:
                idx[v] = len(verts); verts.append(list(v))
            cur.append(idx[v])
            if len(cur) == 3:
                faces.append(cur); cur = []
    return check_mesh({"vertices": verts, "faces": faces})

def emit_ply(mesh) -> str:
    m = check_mesh(mesh)
    lines = ["ply", "format ascii 1.0", f"comment mesh_sha256 {m['mesh_sha256']}",
             f"element vertex {len(m['vertices'])}",
             "property float x", "property float y", "property float z",
             f"element face {len(m['faces'])}",
             "property list uchar int vertex_indices", "end_header"]
    lines += [f"{x!r} {y!r} {z!r}" for x, y, z in m["vertices"]]
    lines += [f"{len(f)} " + " ".join(map(str, f)) for f in m["faces"]]
    return "\n".join(lines) + "\n"

def parse_ply(text: str) -> dict:
    lines = text.splitlines(); nv = nf = None; i = 0
    while i < len(lines) and lines[i].strip() != "end_header":
        t = lines[i].split()
        if t[:2] == ["element", "vertex"]: nv = int(t[2])
        if t[:2] == ["element", "face"]: nf = int(t[2])
        i += 1
    if nv is None or nf is None: raise ValueError("ply header rejected")
    body = [ln for ln in lines[i+1:] if ln.strip()]
    verts = [[float(x) for x in body[k].split()[:3]] for k in range(nv)]
    faces = [[int(x) for x in body[nv+k].split()[1:]] for k in range(nf)]
    return check_mesh({"vertices": verts, "faces": faces})

def _gltf_doc(mesh):
    m = check_mesh(mesh); tris = triangles(m)
    pos = b"".join(struct.pack("<3f", *v) for v in m["vertices"])
    idx = b"".join(struct.pack("<I", i) for f in tris for i in f)
    blob = pos + idx
    doc = {"asset": {"version": "2.0", "generator": "juniorcloud conversions"},
           "scene": 0, "scenes": [{"nodes": [0]}],
           "nodes": [{"mesh": 0, "name": m["name"]}],
           "meshes": [{"primitives": [{"attributes": {"POSITION": 0},
                                       "indices": 1, "mode": 4}]}],
           "buffers": [{"byteLength": len(blob)}],
           "bufferViews": [
               {"buffer": 0, "byteOffset": 0, "byteLength": len(pos)},
               {"buffer": 0, "byteOffset": len(pos), "byteLength": len(idx)}],
           "accessors": [
               {"bufferView": 0, "componentType": 5126,
                "count": len(m["vertices"]), "type": "VEC3",
                "min": [min(v[i] for v in m["vertices"]) for i in range(3)],
                "max": [max(v[i] for v in m["vertices"]) for i in range(3)]},
               {"bufferView": 1, "componentType": 5125,
                "count": len(tris) * 3, "type": "SCALAR"}],
           "extras": {"mesh_sha256": m["mesh_sha256"], "protocol": PROTOCOL}}
    return doc, blob

def emit_gltf(mesh) -> str:
    doc, blob = _gltf_doc(mesh)
    doc["buffers"][0]["uri"] = ("data:application/octet-stream;base64,"
                                + base64.b64encode(blob).decode())
    return json.dumps(doc, indent=1, sort_keys=True) + "\n"

def emit_glb(mesh) -> bytes:
    doc, blob = _gltf_doc(mesh)
    js = json.dumps(doc, sort_keys=True).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    blob += b"\0" * ((4 - len(blob) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(blob)
    return (struct.pack("<III", 0x46546C67, 2, total)
            + struct.pack("<II", len(js), 0x4E4F534A) + js
            + struct.pack("<II", len(blob), 0x004E4942) + blob)

def _mesh_from_gltf(doc, blob):
    acc = doc["accessors"]; views = doc["bufferViews"]
    def view_bytes(a):
        v = views[a["bufferView"]]
        return blob[v.get("byteOffset", 0):
                    v.get("byteOffset", 0) + v["byteLength"]]
    pa, ia = acc[0], acc[1]
    pb, ib = view_bytes(pa), view_bytes(ia)
    verts = [list(struct.unpack_from("<3f", pb, 12*k))
             for k in range(pa["count"])]
    flat = [struct.unpack_from("<I", ib, 4*k)[0] for k in range(ia["count"])]
    faces = [flat[k:k+3] for k in range(0, len(flat), 3)]
    return check_mesh({"vertices": verts, "faces": faces})

def parse_gltf(text: str) -> dict:
    doc = json.loads(text)
    uri = doc["buffers"][0]["uri"]
    if not uri.startswith("data:"):
        raise ValueError("external gltf buffer gated, not fetched")
    return _mesh_from_gltf(doc, base64.b64decode(uri.split(",", 1)[1]))

def parse_glb(data: bytes) -> dict:
    if len(data) < 20 or struct.unpack_from("<I", data, 0)[0] != 0x46546C67:
        raise ValueError("glb magic rejected")
    jlen, jtype = struct.unpack_from("<II", data, 12)
    if jtype != 0x4E4F534A: raise ValueError("glb JSON chunk rejected")
    doc = json.loads(data[20:20+jlen])
    off = 20 + jlen
    blen, btype = struct.unpack_from("<II", data, off)
    if btype != 0x004E4942: raise ValueError("glb BIN chunk rejected")
    return _mesh_from_gltf(doc, data[off+8:off+8+blen])

def emit_dxf(mesh) -> str:
    m = check_mesh(mesh); out = ["0", "SECTION", "2", "ENTITIES"]
    for f in triangles(m):
        out += ["0", "3DFACE", "8", m["name"]]
        for j, vi in enumerate(f + [f[2]]):
            x, y, z = m["vertices"][vi]
            out += [str(10+j), repr(x), str(20+j), repr(y), str(30+j), repr(z)]
    return "\n".join(out + ["0", "ENDSEC", "0", "EOF"]) + "\n"

def emit_scad(mesh) -> str:
    m = check_mesh(mesh)
    return (f"// juniorcloud conversions {PROTOCOL} mesh_sha256 {m['mesh_sha256']}\n"
            f"polyhedron(points={m['vertices']!r}, faces={m['faces']!r}, "
            f"convexity=2);\n")

def emit_gcode_dry(mesh) -> str:
    """Dry-run contour only: comments + travel moves, no extrusion,
    no machine claim. Fabrication stays gated behind DFM + operator."""
    m = check_mesh(mesh)
    lines = [f"; juniorcloud dry-run {PROTOCOL} mesh_sha256 {m['mesh_sha256']}",
             "; NO EXTRUSION - fabrication gated", "G21", "G90"]
    for f in triangles(m):
        for vi in f + [f[0]]:
            x, y, z = m["vertices"][vi]
            lines.append(f"G0 X{x:.4f} Y{y:.4f} Z{z:.4f}")
    lines.append("M2")
    return "\n".join(lines) + "\n"

def blender_script(mesh, name="JuniorConversion") -> str:
    m = check_mesh(mesh)
    return "\n".join([
        f"# juniorcloud conversions bpy {PROTOCOL}",
        f"# mesh_sha256 {m['mesh_sha256']}",
        "import bpy, sys",
        "argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []",
        "out = argv[0] if argv else 'junior_conversion.glb'",
        "bpy.ops.wm.read_factory_settings(use_empty=True)",
        f"verts = {m['vertices']!r}",
        f"faces = {m['faces']!r}",
        f'mesh = bpy.data.meshes.new("{name}Mesh")',
        "mesh.from_pydata(verts, [], faces)", "mesh.update()",
        f'obj = bpy.data.objects.new("{name}", mesh)',
        "bpy.context.collection.objects.link(obj)",
        'bpy.ops.export_scene.gltf(filepath=out, export_format="GLB")',
        ""]) 

_EMIT = {"obj": emit_obj, "stl": lambda m: emit_stl(m, False),
         "stl_binary": lambda m: emit_stl(m, True), "ply": emit_ply,
         "gltf": emit_gltf, "glb": emit_glb, "dxf": emit_dxf,
         "scad": emit_scad, "gcode_dry": emit_gcode_dry,
         "bpy_script": blender_script}
_PARSE = {"obj": parse_obj, "stl": parse_stl, "stl_binary": parse_stl,
          "ply": parse_ply, "gltf": parse_gltf, "glb": parse_glb}

def convert_mesh(data, src: str, dst: str):
    if src not in _PARSE or dst not in _EMIT:
        raise ValueError(f"mesh route gated/unknown: {src}->{dst}")
    return _EMIT[dst](_PARSE[src](data))

def mesh_roundtrip_report(mesh) -> dict:
    m = check_mesh(mesh); out = {}
    for fmt in ("obj", "stl", "stl_binary", "ply", "gltf", "glb"):
        back = _PARSE[fmt](_EMIT[fmt](m))
        # obj/ply preserve vertex order+faces; stl dedupes/reorders
        # vertices (geometry-set exact); gltf/glb are float32
        # (deviation measured, labelled, never claimed exact).
        if fmt in ("obj", "ply"):
            exact = (back["vertices"] == m["vertices"]
                     and back["faces"] == m["faces"])
            tol = 0.0 if exact else float("inf")
            label = "identity_exact"
        elif fmt == "stl_binary":
            # float32 coords: geometry deviation measured vs source set
            src = sorted(tuple(v) for v in m["vertices"])
            dst = sorted(tuple(v) for v in back["vertices"])
            exact = False
            tol = max((abs(a-b) for va, vb in zip(dst, src)
                       for a, b in zip(va, vb)), default=0.0)
            label = "float32_deviation_measured"
        elif fmt == "stl":
            def geom(mm):
                return sorted(tuple(sorted(tuple(mm["vertices"][i])
                                           for i in f))
                              for f in triangles(mm))
            exact = geom(back) == geom(m)
            tol = 0.0 if exact else float("inf")
            label = "geometry_set_exact_vertex_reorder"
        else:
            exact = False
            tol = max((abs(a-b) for va, vb in
                       zip(back["vertices"], m["vertices"])
                       for a, b in zip(va, vb)), default=0.0)
            label = "float32_deviation_measured"
        out[fmt] = {"bytes": len(_EMIT[fmt](m)), "exact": bool(exact),
                    "exact_label": label, "max_vertex_dev": tol,
                    "vertices": len(back["vertices"]),
                    "faces": len(back["faces"])}
    for fmt in ("dxf", "scad", "gcode_dry", "bpy_script"):
        out[fmt] = {"bytes": len(_EMIT[fmt](m)), "exact": None,
                    "label": "emit_only_lossy_or_dry"}
    compile(blender_script(m), "junior_conversion.py", "exec")
    out["bpy_compile_ok"] = True
    out["glb_render_claim"] = False
    out["mesh_sha256"] = m["mesh_sha256"]
    return out

# --- data conversions ---
def convert_data(text: str, src: str, dst: str) -> str:
    if src == dst and src in ("json", "jsonl", "toml", "csv"):
        return text if text.endswith("\n") else text + "\n"
    if src == "json" and dst == "jsonl":
        doc = json.loads(text)
        rows = doc if isinstance(doc, list) else [doc]
        return "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)
    if src == "jsonl" and dst == "json":
        rows = [json.loads(ln) for ln in text.splitlines() if ln.strip()]
        return json.dumps(rows, indent=1, sort_keys=True) + "\n"
    if src == "toml" and dst in ("json", "jsonl"):
        import tomllib
        doc = tomllib.loads(text)
        return convert_data(json.dumps(doc), "json", dst)
    if src == "json" and dst == "toml":
        doc = json.loads(text)
        if not isinstance(doc, dict):
            raise ValueError("toml root must be table, rejected")
        lines = []
        for k in sorted(doc):
            v = doc[k]
            if isinstance(v, bool): lines.append(f"{k} = {str(v).lower()}")
            elif isinstance(v, (int, float)): lines.append(f"{k} = {v!r}")
            elif isinstance(v, str): lines.append(f"{k} = {json.dumps(v)}")
            elif isinstance(v, list) and all(
                    isinstance(x, (int, float, str, bool)) for x in v):
                lines.append(f"{k} = {json.dumps(v)}")
            else:
                raise ValueError(f"toml nested value gated: {k}")
        return "\n".join(lines) + "\n"
    if src == "csv" and dst in ("json", "jsonl"):
        rows = list(csv.DictReader(io.StringIO(text)))
        return convert_data(json.dumps(rows), "json", dst)
    if src in ("json", "jsonl") and dst == "csv":
        rows = json.loads(convert_data(text, src, "json"))
        if not rows or not all(isinstance(r, dict) for r in rows):
            raise ValueError("csv needs record list, rejected")
        keys = sorted({k for r in rows for k in r})
        buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=keys)
        w.writeheader(); w.writerows(rows)
        return buf.getvalue()
    raise ValueError(f"data route gated/unknown: {src}->{dst}")

def conversions_status(prev="0" * 16) -> dict:
    note = ("conversions fabric mesh obj stl ply gltf glb dxf scad "
            "gcode-dry bpy data json jsonl toml csv inventory")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "formats": sorted(FORMAT_REGISTRY),
            "mesh_formats": list(MESH_FORMATS),
            "data_routes": ["json<->jsonl", "toml->json/jsonl",
                            "json->toml(flat)", "csv<->json/jsonl"],
            "trit_routes": ["i2s_gaia", "i2s_ms", "base243", "bitcos",
                            "csr_ternary"],
            "blender": {"plugin": "blender_ext/juniorcloud_omega v0.2.0",
                        "host": "goldend conversions stdlib",
                        "binary_present_claim": False,
                        "glb_render_claim": False},
            "reference_video": dict(REFERENCE_VIDEO),
            "receipt": r, "close": r["close"], "watts_measured": False}

def inference(prev="0" * 16):
    return conversions_status(prev)
