# SPDX-License-Identifier: MIT
"""STARS: Stellation Ternary Architecture & Runtime Suite (pack97).

Couples goldend stellation kernels (stell-06/08/09 TOP3, golden
rectangles) with a star-topology Land x Sea compute mesh under
goldend-osai-omega/1, rate 0.05, loopback, flags false, no SVD.

Corrections vs the Gemini STARS draft (reviewed before run):
- Registry is 28 slots/22 pin:live (Cloud B 2026-12-27):
  JuniorLand26/JuniorSea27/goldend28. Draft's 25/no-sea text is
  stale. JuniorLandSea composite stays slot=None probe-only.
- 82.8 GOPS NEON, 1.28x BITCOS MV, ~3.1ns/note are external/
  notebook claims, unmeasured on this x86 host; labelled, never
  asserted. Triton/MLX kernels gated_not_wired here.
- Phases renumbered: this is pack97 (draft packs93-97 already
  shipped other slices).
Filter rule holds: fixed symmetric transform, soft weights,
horizon abstention; never per-row select/fold by scoring key.
floatmat variant is offline teacher only, never T0 hot path.
Ternary/parity never on secret material (security.py pack94).
"""
from __future__ import annotations
import hashlib, math
from .core import (PROTOCOL, RATE, BIND, FLAGS, junior_absmean,
                   pack_trits, unpack_trits, gaia_receipt)
from .jepa import bitcos_pack, bitcos_unpack, choose_format
from .scaling import pack_trits5, unpack_trits5
from .stellation import (PHI, TOP3_TRIAD, STELLATIONS,
                         linear_golden_wave, route_stellation,
                         signal_wave, embed, dot_ham, int_score)
from .trit_filter import key_upper_bound, route_key_planes

REGISTRY = {"slots": 28, "pin_live": 22,
            "promotion": {"26": "JuniorLand", "27": "JuniorSea",
                          "28": "goldend"},
            "juniorlandsea_composite": "slot=None pin:probe-only",
            "sea": "main kernel filter AND slot27"}
LAYERS = {
 "L0_kernel_confinement": "sandbox seccomp wait4 rlimits; thermal shed labelled unmeasured",
 "L1_ipc_transport": "127.0.0.1/AF_UNIX/AF_VSOCK/USB fleet_bundle close_256",
 "L2_trit_pack_native": "i2s/base243/bitcos/csr router; C11 optional accelerator parity-exact",
 "L3_stellation_inference": "4 star variants; TOP3 stell-06/08/09; horizon abstain",
 "L4_swarm_filtering": "6 planes registry28; filter rule symmetric/soft/abstain",
 "L5_signing_receipts": "close_256 chain; HMAC operator custody; Ed25519/ML-DSA gated"}
SPOKES = [
 {"name": "junioros-linux", "transport": "af_vsock_cid3", "role": "sea"},
 {"name": "rpi5", "transport": "usb_bundle", "role": "sea"},
 {"name": "orange-pi", "transport": "usb_bundle", "role": "sea"},
 {"name": "jetson-orin", "transport": "usb_bundle", "role": "sea"},
 {"name": "canvas-wasm", "transport": "offline_bundle", "role": "sea"},
 {"name": "juniordeck-pico", "transport": "usb_hid", "role": "sea"}]
VARIANTS = ("star-base-linear", "star-var-colinear",
            "star-var-exponent", "star-var-floatmat")

def _check_trits(trits):
    out = []
    for t in trits:
        if t not in (-1, 0, 1) or isinstance(t, bool):
            raise ValueError("non-trit rejected, not repaired")
        out.append(int(t))
    return out

def _check_wave(wave):
    w = [float(v) for v in wave]
    if not w or any(not math.isfinite(v) for v in w):
        raise ValueError("non-finite/empty wave rejected, not repaired")
    return w

# --- adaptive trit-pack router: i2s / base243 / bitcos / csr ---
def csr_pack(trits):
    """Ultra-sparse: delta-1 varint indices + packed sign bits."""
    trits = _check_trits(trits); out = bytearray(); signs = []
    prev = -1
    for i, t in enumerate(trits):
        if t == 0: continue
        d = i - prev - 1; prev = i; signs.append(1 if t > 0 else 0)
        while True:
            b = d & 0x7F; d >>= 7
            out.append(b | (0x80 if d else 0))
            if not d: break
    sb = bytearray((len(signs) + 7) // 8)
    for i, s in enumerate(signs):
        if s: sb[i // 8] |= 1 << (i % 8)
    return bytes(out) + bytes(sb), len(signs)

def csr_unpack(data, n, nnz):
    out = [0] * n; idx = []; pos = 0; cur = -1
    for _ in range(nnz):
        d = shift = 0
        while True:
            if pos >= len(data): raise ValueError("csr truncated")
            b = data[pos]; pos += 1
            d |= (b & 0x7F) << shift; shift += 7
            if not b & 0x80: break
        cur += d + 1
        if cur >= n: raise ValueError("csr index out of range")
        idx.append(cur)
    sb = data[pos:]
    if len(sb) < (nnz + 7) // 8: raise ValueError("csr signs truncated")
    for i, j in enumerate(idx):
        out[j] = 1 if (sb[i // 8] >> (i % 8)) & 1 else -1
    return out

def choose_layout(z, use_case="cold", prev=None):
    """hot->i2s_gaia arena; cold->base243/bitcos hysteresis;
    z>0.85 sparse->csr. Returns format + theoretical bpw."""
    if not 0.0 <= z <= 1.0: raise ValueError("z in [0,1]")
    if use_case == "hot":
        return {"format": "i2s_gaia", "bpw": 2.0, "zero_fraction": z}
    if z > 0.85:
        return {"format": "csr_ternary", "bpw": None,
                "zero_fraction": z, "note": "variable, measured bytes"}
    f = choose_format(z, prev)
    return {"format": f["format"], "bpw": f["bpw"],
            "zero_fraction": z, "hysteresis_band": [0.375, 0.40]}

def pack_layout(trits, use_case="cold", prev=None, fmt=None):
    trits = _check_trits(trits); n = len(trits)
    z = sum(1 for t in trits if t == 0) / max(1, n)
    lay = choose_layout(z, use_case, prev)
    fmt = fmt or lay["format"]; nnz = n - sum(1 for t in trits if t == 0)
    if fmt == "i2s_gaia": data = pack_trits(trits, "gaia")
    elif fmt == "i2s_ms": data = pack_trits(trits, "ms")
    elif fmt == "base243": data = pack_trits5(trits)
    elif fmt == "bitcos": data = bitcos_pack(trits)
    elif fmt == "csr_ternary": data, nnz = csr_pack(trits)
    else: raise ValueError(f"unknown layout {fmt}")
    assert unpack_layout({"format": fmt, "n": n, "nnz": nnz,
                          "data_hex": data.hex()}) == trits
    return {"format": fmt, "n": n, "nnz": nnz,
            "zero_fraction": round(z, 4), "bytes": len(data),
            "actual_bpw": round(len(data) * 8 / max(1, n), 4),
            "data_hex": data.hex(), "roundtrip_exact": True}

def unpack_layout(packed):
    data = bytes.fromhex(packed["data_hex"]); n = packed["n"]
    fmt = packed["format"]
    if fmt == "i2s_gaia": return unpack_trits(data, n, "gaia")
    if fmt == "i2s_ms": return unpack_trits(data, n, "ms")
    if fmt == "base243": return unpack_trits5(data, n)
    if fmt == "bitcos": return bitcos_unpack(data, n)
    if fmt == "csr_ternary":
        return csr_unpack(data, n, packed["nnz"])
    raise ValueError(f"unknown layout {fmt}")

# --- exact energy-bound pruning (0 false negatives) ---
def energy(trits): return sum(1 for t in _check_trits(trits) if t)

def prune_scan(query, rows, theta_dot):
    """Prune row if min(Eq,Er) < theta_dot (dot <= min energy).
    Survivors scored exactly; pruned provably below theta."""
    q = _check_trits(query); eq = energy(q)
    qp = sum(1 << i for i, t in enumerate(q) if t == 1)
    qn = sum(1 << i for i, t in enumerate(q) if t == -1)
    kept, pruned = [], 0
    for idx, r in enumerate(rows):
        r = _check_trits(r); er = energy(r)
        if min(eq, er) < theta_dot:
            pruned += 1; continue
        rp = sum(1 << i for i, t in enumerate(r) if t == 1)
        rn = sum(1 << i for i, t in enumerate(r) if t == -1)
        key = route_key_planes(qp, qn, rp, rn, eq, er)
        dot = sum(a * b for a, b in zip(q, r))
        kept.append({"idx": idx, "dot": dot, "key": key,
                     "key_bound": key_upper_bound(eq, er)})
    return {"kept": kept, "pruned": pruned, "rows": len(rows),
            "theta_dot": theta_dot, "false_negative_possible": False}

# --- 4 variant engines ---
def _top3_wave(wave):
    base = linear_golden_wave(wave); outs = []
    for slug in TOP3_TRIAD:
        comb, _, _ = route_stellation(base, STELLATIONS[slug])
        outs.append(comb)
    return [sum(c[i] for c in outs) / 3.0 for i in range(len(base))]

def star_variant(name, wave):
    """Deterministic variant -> junior_absmean trits at boundary.
    floatmat: FP32 golden-frame teacher, offline only."""
    if name not in VARIANTS: raise ValueError(f"unknown variant {name}")
    w = _check_wave(wave)
    if name == "star-base-linear":
        vals = _top3_wave(w); teacher = False
    elif name == "star-var-colinear":
        base = linear_golden_wave(w)
        psi = [sum(base[i] * (PHI ** (i % 3)) for i in range(len(base)))
               / len(base)]
        vals = [base[i] + psi[0] * (PHI ** (i % 3)) * 0.1
                for i in range(len(base))]; teacher = False
    elif name == "star-var-exponent":
        base = linear_golden_wave(w)
        vals = [v * math.exp(-abs(v) / (1.0 + abs(v))) for v in base]
        teacher = False
    else:
        # 3x3 golden frame (rows XY/YZ/ZX normals), float teacher
        frame = ((1.0, PHI, 0.0), (0.0, 1.0, PHI), (PHI, 0.0, 1.0))
        base = linear_golden_wave(w); vals = []
        for i, v in enumerate(base):
            r = frame[i % 3]
            vals.append((r[0] * v + r[1] * base[(i + 1) % len(base)]
                         + r[2] * base[(i + 2) % len(base)]) / (1 + PHI))
        teacher = True
    pack = junior_absmean(vals)
    return {"variant": name, "teacher_only": teacher,
            "hot_path": not teacher, "trits": pack["trits"],
            "i2s_hex": pack["i2s_hex"], "energy": pack["energy"]}

def variant_drift(wave):
    base = star_variant("star-base-linear", wave)
    out = {}
    for v in VARIANTS:
        r = star_variant(v, wave)
        out[v] = {"ham_vs_base": sum(1 for a, b in
                  zip(r["trits"], base["trits"]) if a != b),
                  "energy": r["energy"], "teacher_only": r["teacher_only"]}
    return out

# --- Land hub x Sea spokes bundle gate ---
def verify_bundle(manifest, trusted=False):
    """Cross-boundary: full close_256 required; untrusted also
    requires HMAC signature field (operator custody, pack94).
    16-hex-only or unsigned-untrusted rejected, never repaired."""
    c = manifest.get("close_256")
    if not (isinstance(c, str) and len(c) == 64):
        return {"ok": False, "reason": "close_256_required_64hex"}
    try: bytes.fromhex(c)
    except ValueError:
        return {"ok": False, "reason": "close_256_not_hex"}
    if not trusted and not manifest.get("hmac_sha256"):
        return {"ok": False,
                "reason": "unsigned_untrusted_rejected_hmac_required"}
    return {"ok": True, "security_profile": "fleet_bundle",
            "close16_alias_only": c[:16]}

def stars_status(prev="0" * 16):
    note = "stars stellation ternary architecture runtime suite registry28"
    r = gaia_receipt(note, prev,
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": {k: FLAGS[k] for k in
                      ("mint", "socket", "fetch", "model_pull",
                       "ue5_launch", "ml_kem")},
            "registry": REGISTRY, "layers": LAYERS, "spokes": SPOKES,
            "variants": list(VARIANTS), "top3": list(TOP3_TRIAD),
            "layouts": ["i2s_gaia", "i2s_ms", "base243", "bitcos",
                        "csr_ternary"],
            "claims_unmeasured_here": ["82.8GOPS_NEON", "1.28x_BITCOS_MV",
                                       "3.1ns_per_note", "Triton_SM86",
                                       "MLX_Metal"],
            "watts_measured": False, "receipt": r, "close": r["close"]}

def inference(prev="0" * 16):
    s = stars_status(prev)
    s["drift_web3node"] = variant_drift(signal_wave("web3node"))
    s["layout_sparse"] = {k: v for k, v in
        pack_layout([0] * 90 + [1, -1] * 5).items() if k != "data_hex"}
    s["layout_dense"] = {k: v for k, v in
        pack_layout([1, -1, 0, 1] * 25).items() if k != "data_hex"}
    return s

if __name__ == "__main__":
    import json, sys
    print(json.dumps(inference(), indent=1)); sys.exit(0)
