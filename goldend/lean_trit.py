# SPDX-License-Identifier: MIT
"""lean255 - lean trit stack invariant, codified.

No float, no SVD, no bool-dim-sum on canonical trit
scoring / packing / routing / MCP / seal paths.
RoPE isolation locked:
  bare "rope"  = rope_harness120 (MCE 7-strand braid)
  rotary embed = rope_rotary121 only, the sole float
                 surface on the model path, behind a
                 (cos,sin) table-provider seam.
Chronos canonical; Chronus superseded alias, read-compat
only, never new ids. JuniorGuard fail-closed unknown ->
deny. Arrays substrate: 6 planes x dim64, mask scorer
11*dot-9*ham_L1, gate-320, margin0 tie photon-held.
Integer milli in, float/bool refused at the boundary;
booleans only in sealed records. JUNIOR_SVD=0 hard;
SVD quarantined behind explicit JUNIOR_SVD=1 opt-in,
zero default-path imports. Goldend slot28 consumed,
never forked; registry 28/22; rate 0.05 loopback/stdio;
flags false sealed incl. train; weights absent.
MIT, stdlib, pure, no I/O.
"""
from __future__ import annotations
import ast, hashlib, json

SCHEMA = "lean-trit/1"; JUNIOR_SVD = 0; GATE = -320
DIM = 64; PLANES = ("os", "vault", "notes", "media", "cad", "stock")
FLAGS = {"mint": False, "socket": False, "fetch": False,
         "model_pull": False, "ue5_launch": False,
         "ml_kem": False, "parquet": False, "train": False,
         "bind_0000": "reject", "docker_sock": "reject"}
RENAMES = {"Fable": "JuniorGuard",
           "AstraReason": "JuniorBitNetFieldReason",
           "Themis": "Chronos", "Chronus": "Chronos"}

# --- rope_harness120: 7 strands, bare MCE refused ---
STRANDS = ("mce.rails", "mce.contract", "mce.mcp", "mce.gate",
           "mce.node", "mce.osai", "portal.core")
WRITER = "portal.core"  # sole writer; strictest strand wins

def resolve_mce(name):
    if type(name) is not str or name in ("MCE", "mce", ""):
        return {"ok": False, "decision": "held",
                "error": "ambiguous: name a strand",
                "strands": list(STRANDS)}
    if name not in STRANDS:
        return {"ok": False, "decision": "held",
                "error": "unknown strand: deny (JuniorGuard)",
                "strands": list(STRANDS)}
    return {"ok": True, "strand": name, "write": name == WRITER}

def classify_rope(name):
    """Bare rope is the harness. Rotary is never bare."""
    if name == "rope":
        return {"ok": True, "system": "rope_harness120"}
    if name == "rope_rotary121":
        return {"ok": True, "system": "rope_rotary121",
                "float_surface": "isolated"}
    if "rotary" in str(name) or "rope" in str(name):
        return {"ok": False, "decision": "held",
                "error": "rotary lives only in rope_rotary121"}
    return {"ok": False, "decision": "held", "error": "unknown: deny"}

# --- rope_rotary121 table seam (integer milli table) ---
# Provider interface: provider(dim, max_pos) -> rows of
# (cos_milli, sin_milli) per (pos, pair). Float provider
# lives in rope_rotary121; a fixed-point table drops in
# here with zero caller changes. Q/K only, base 10000.
def apply_table(vec_milli, pos, table):
    _ints(vec_milli); row = table[pos]; out = list(vec_milli)
    for j, (c, s) in enumerate(row):
        _ints((c, s)); i = 2 * j; x, y = vec_milli[i], vec_milli[i + 1]
        out[i] = (x * c - y * s) // 1000
        out[i + 1] = (x * s + y * c) // 1000
    return out

def _ints(vals):
    for v in vals:
        if type(v) is not int:
            raise ValueError("int milli only; float/bool refused")

# --- junior_absmean, exact integer form ---
def cap_index(n):
    # int((n-1)*0.95) == ((n-1)*95)//100, verified n<200000
    return ((n - 1) * 95) // 100

def quantize_milli(vals):
    """Winsor-P95 junior_absmean on milli ints.
    gamma = sum_capped/(1000n); thresh = gamma/2; strict
    deadband 2*|v|*n > sum_capped, tie -> 0. Canonical
    zero-guard gamma < 1e-12 <=> sum_capped == 0 here
    (milli inputs, n < 1e9). The gamma>=1e-9 divergence
    in trit_mcp_server/trit_kinematic is flagged, not
    silently kept: see LEAN.md drift table."""
    _ints(vals); n = len(vals)
    if n == 0:
        return {"trits": [], "sum_capped": 0, "n": 0, "cap": 0}
    cap = sorted(abs(v) for v in vals)[cap_index(n)]
    capped = [max(-cap, min(cap, v)) for v in vals]
    s = 0
    for v in capped:
        s += abs(v)
    trits = []
    for v in capped:
        if s == 0 or 2 * abs(v) * n <= s:
            trits.append(0)
        else:
            trits.append(1 if v > 0 else -1)
    return {"trits": trits, "sum_capped": s, "n": n, "cap": cap}

def merge_shards(shards):
    """L4 merge: exact (sum_capped, n) under full-set cap.
    Never average shard gammas."""
    s = 0; n = 0
    for sum_capped, cnt in shards:
        _ints((sum_capped, cnt)); s += sum_capped; n += cnt
    return (s, n)

# --- Gaia I2_S packing; MS export at boundary only ---
_CODE = {0: 0, 1: 1, -1: 2}; _TRIT = {0: 0, 1: 1, 2: -1}
_MS = {0: 1, 1: 2, -1: 0}  # [0,+1,-1,0] -> 0x49

def pack_i2s(trits):
    out = bytearray((len(trits) + 3) // 4)
    for i, t in enumerate(trits):
        if t not in _CODE or type(t) is not int:
            raise ValueError("trit in {-1,0,+1}")
        out[i // 4] |= _CODE[t] << (2 * (i % 4))
    return bytes(out)

def unpack_i2s(data, n):
    trits = []
    for i in range(n):
        code = (data[i // 4] >> (2 * (i % 4))) & 3
        if code == 3:
            raise ValueError("code 3 refused")
        trits.append(_TRIT[code])
    return trits

def translate_packed(data, n):
    """Gaia I2_S -> MS export, boundary only, labelled."""
    trits = unpack_i2s(data, n)
    out = bytearray((n + 3) // 4)
    for i, t in enumerate(trits):
        out[i // 4] |= _MS[t] << (2 * (i % 4))
    return bytes(out)

# --- mask scorer: uint64 pos/neg, popcount, no bool sum ---
def masks(trits):
    pos = 0; neg = 0
    for i, t in enumerate(trits):
        if t == 1:
            pos |= 1 << i
        elif t == -1:
            neg |= 1 << i
        elif t != 0 or type(t) is not int:
            raise ValueError("trit in {-1,0,+1}")
    return (pos, neg)

def score(q, c):
    """11*dot - 9*ham_L1 via popcount. A=agree, O=oppose,
    Z=one-zero only: key = 11A - 29O - 9Z."""
    qp, qn = q; cp, cn = c
    a = ((qp & cp) | (qn & cn)).bit_count()
    o = ((qp & cn) | (qn & cp)).bit_count()
    z = ((qp | qn) ^ (cp | cn)).bit_count()
    return 11 * a - 29 * o - 9 * z

def decide(best, margin, present=True):
    _ints((best, margin))
    if not present:
        return "held"       # absent plane null, never zero
    if best < GATE:
        return "passed"
    if best == GATE or margin == 0:
        return "photon"     # tie photon-held, never etched
    return "etched"

def stars_layout(z_milli):
    """STARS hysteresis, layout/retrieval only.
    z<=0.375 I2_S; z>=0.40 BITCOS; z>0.85 CSR."""
    _ints((z_milli,))
    if z_milli > 850:
        return "CSR"
    if z_milli >= 400:
        return "BITCOS"
    if z_milli <= 375:
        return "I2_S"
    return "hold"  # hysteresis band, keep prior layout

# --- exact integer replacements for float fallbacks ---
def tanimoto_cmp(dot_a, act_a, dot_b, act_b):
    """Compare dot/act ratios by cross-multiplication."""
    _ints((dot_a, act_a, dot_b, act_b))
    lhs = dot_a * act_b; rhs = dot_b * act_a
    return (lhs > rhs) - (lhs < rhs)

def cosine_cmp(dot_a, qa, ca, dot_b, qb, cb):
    """Compare dot/sqrt(q*(c+24)) exactly, no sqrt/float:
    sign first, then squared cross-multiplication.
    Replaces trit_mcp_server math.sqrt cosine fallback."""
    _ints((dot_a, qa, ca, dot_b, qb, cb))
    sa = (dot_a > 0) - (dot_a < 0); sb = (dot_b > 0) - (dot_b < 0)
    if sa != sb:
        return (sa > sb) - (sa < sb)
    if sa == 0:
        return 0
    lhs = dot_a * dot_a * qb * (cb + 24)
    rhs = dot_b * dot_b * qa * (ca + 24)
    cmp_ = (lhs > rhs) - (lhs < rhs)
    return cmp_ if sa > 0 else -cmp_

# --- AST gate: zero leaks outside rope_rotary121 ---
_FLOAT_CALLS = {"float", "sqrt", "exp", "sin", "cos", "tan",
                "log", "pow"}
_SVD_NAMES = {"svd", "linalg", "eigh", "pinv", "svdvals"}

def scan_source(src, filename=""):
    """Static gate over one source text. Allowlist:
    rope_rotary121.py is the only float surface; SVD
    only behind explicit JUNIOR_SVD=1 opt-in guard."""
    tree = ast.parse(src); hits = []
    rotary = filename.endswith("rope_rotary121.py")
    svd_optin = "JUNIOR_SVD" in src and "== 1" in src.replace(" ", "") \
        or 'environ.get("JUNIOR_SVD")' in src
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in node.names]
            mod = getattr(node, "module", "") or ""
            if any(n.split(".")[0] in ("numpy", "scipy")
                   for n in names + [mod]) and not rotary:
                hits.append((node.lineno, "numpy/scipy import"))
            if any(n.split(".")[-1] in _SVD_NAMES
                   for n in names) and not svd_optin:
                hits.append((node.lineno, "svd import unquarantined"))
        if isinstance(node, ast.Call):
            f = node.func
            name = f.id if isinstance(f, ast.Name) else \
                f.attr if isinstance(f, ast.Attribute) else ""
            if name in _FLOAT_CALLS and not rotary:
                hits.append((node.lineno, "float call " + name))
            if name in _SVD_NAMES and not svd_optin:
                hits.append((node.lineno, "svd call unquarantined"))
            if name == "sum" and node.args and isinstance(
                    node.args[0], ast.GeneratorExp):
                elt = node.args[0].elt
                if isinstance(elt, ast.Constant) and elt.value == 1 \
                        and node.args[0].generators[0].ifs:
                    hits.append((node.lineno, "bool-dim-sum"))
                if isinstance(elt, ast.Compare):
                    hits.append((node.lineno, "bool-dim-sum"))
    return sorted(hits)

def receipt(rows, prev=""):
    payload = {"schema": SCHEMA, "junior_svd": JUNIOR_SVD,
               "gate": GATE, "dim": DIM, "planes": list(PLANES),
               "flags": FLAGS, "rows": rows, "prev": prev,
               "honest_label": "trained-dim64-sandbox",
               "weights_absent": True}
    blob = json.dumps(payload, sort_keys=True,
                      separators=(",", ":")).encode()
    payload["close_256"] = hashlib.sha256(blob).hexdigest()
    payload["close"] = payload["close_256"][:16]
    return payload

def bench(n=400):
    etched = photon = passed = held = 0
    for i in range(n):
        vals = [((i * 37 + j * 101) % 2001) - 1000
                for j in range(DIM)]
        q = quantize_milli(vals)
        base = q["trits"]
        tmpl = (base, [-t for t in base], base[32:] + base[:32],
                [0] * DIM)[i % 4]
        key = score(masks(q["trits"]), masks(tmpl))
        d = decide(key, abs(key - GATE) % 97)
        if d == "etched":
            etched += 1
        elif d == "photon":
            photon += 1
        elif d == "passed":
            passed += 1
        else:
            held += 1
    rows = {"n": n, "etched": etched, "photon": photon,
            "passed": passed, "held": held, "denominator": n}
    return receipt(rows)
