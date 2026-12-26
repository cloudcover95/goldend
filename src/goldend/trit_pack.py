# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Tiered 2-bit I2_S Ternary Packing, Rail Translation, Delta Routing & Batch GEMV.

Tiers:
  - T0: Pure Python stdlib (`Winsor-P95 -> junior_absmean -> 2-bit I2_S hex`)
  - T1: Bitplane / SWAR64 integer popcount (`int.bit_count()` / 64-bit bitplanes)
  - T2: Optional compiled C11 + ARM64 NEON (`csrc/goldend_trit.c`) with automatic fallback
"""
from __future__ import annotations

import ctypes
import hashlib
import math
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .protocol import FLAGS, GENESIS_CLOSE, PROTOCOL_ID, RATE, canonical_close

GAIA_ENC = {0: 0, 1: 1, -1: 2}
GAIA_DEC = {0: 0, 1: 1, 2: -1, 3: 0}
MS_ENC = {-1: 0, 0: 1, 1: 2}
MS_DEC = {0: -1, 1: 0, 2: 1, 3: 0}

_NATIVE_LIB: Optional[ctypes.CDLL] = None
_NATIVE_TRIED = False

_BLOCKED_SEGMENTS = (
    "01_" + "legal",
    "02_" + "assets",
    "fin" + "ancial",
    "junior" + "solana",
    "." + "env",
    "." + "gguf",
    "docker" + ".sock",
)


def _find_c_source() -> Optional[Path]:
    here = Path(__file__).resolve()
    for anc in here.parents:
        cand = anc / "csrc" / "goldend_trit.c"
        if cand.is_file():
            return cand
    return None


def ensure_native_lib(out_dir: Optional[Path] = None) -> Optional[ctypes.CDLL]:
    """Compile & load C11/NEON `goldend_trit.c` into an ephemeral/build shared library."""
    global _NATIVE_LIB, _NATIVE_TRIED
    if _NATIVE_LIB is not None:
        return _NATIVE_LIB
    if _NATIVE_TRIED and out_dir is None:
        return None
    _NATIVE_TRIED = True
    c_src = _find_c_source()
    cc = shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
    if c_src is None or cc is None:
        return None
    bdir = out_dir or (Path(tempfile.gettempdir()) / "goldend_c11_cache")
    bdir.mkdir(parents=True, exist_ok=True)
    so_path = bdir / "libgoldend_trit.so"
    if not so_path.is_file() or so_path.stat().st_mtime < c_src.stat().st_mtime:
        proc = subprocess.run(
            [cc, "-std=c11", "-O3", "-fPIC", "-shared", str(c_src), "-lm", "-o", str(so_path)],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            return None
    try:
        lib = ctypes.CDLL(str(so_path))
        lib.goldend_has_neon.argtypes = []
        lib.goldend_has_neon.restype = ctypes.c_int
        lib.goldend_winsor_p95_pack.argtypes = [
            ctypes.POINTER(ctypes.c_double),
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.POINTER(ctypes.c_uint64),
            ctypes.POINTER(ctypes.c_uint64),
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_size_t),
        ]
        lib.goldend_winsor_p95_pack.restype = ctypes.c_double
        for fn_name in ("goldend_bitplane_gemv_swar", "goldend_bitplane_gemv_neon"):
            fn = getattr(lib, fn_name)
            fn.argtypes = [
                ctypes.POINTER(ctypes.c_uint64),
                ctypes.POINTER(ctypes.c_uint64),
                ctypes.POINTER(ctypes.c_uint64),
                ctypes.POINTER(ctypes.c_uint64),
                ctypes.c_size_t,
                ctypes.c_size_t,
                ctypes.POINTER(ctypes.c_int32),
            ]
            fn.restype = None
        _NATIVE_LIB = lib
        return lib
    except Exception:
        return None


def text_to_field_vector(text: str, dim: int = 32) -> List[float]:
    """Deterministic trigram FNV-1a projection into an `n=dim` continuous field vector."""
    assert dim >= 4 and (dim & (dim - 1)) == 0, "dim must be a power of 2 >= 4"
    raw = (text or "").encode("utf-8", "ignore")
    if not raw:
        return [0.0] * dim
    acc = [0.0] * dim
    mask = dim - 1
    for i in range(len(raw)):
        h = 2166136261
        b0 = raw[i - 1] if i > 0 else 32
        b1 = raw[i]
        b2 = raw[i + 1] if i + 1 < len(raw) else 32
        for b in (b0, b1, b2):
            h = ((h ^ b) * 16777619) & 0xFFFFFFFF
        acc[(h >> 8) & mask] += 1.0 if (h & 1) else -1.0
    return acc


def winsor_p95_absmean_pack(
    values: Sequence[float],
    mode: str = "gaia",
    prefer_native: bool = True,
) -> Dict[str, Any]:
    """Canonical Winsor-P95 -> junior_absmean -> trit {-1, 0, +1} -> 2-bit I2_S hex."""
    if mode not in ("gaia", "ms"):
        raise ValueError(f"Unsupported I2_S mode: {mode!r}")
    vals = [float(v) for v in values]
    pad = (4 - (len(vals) % 4)) % 4
    if pad:
        vals.extend([0.0] * pad)
    n = len(vals)
    if n == 0:
        return {
            "trits": [],
            "i2s_hex": "",
            "scale": 0.0,
            "active": 0,
            "energy": 0,
            "n": 0,
            "pos_mask": 0,
            "neg_mask": 0,
            "mode": mode,
            "tier": "T0_python",
        }

    lib = ensure_native_lib() if (prefer_native and mode == "gaia") else None
    if lib is not None:
        n_words = (n + 63) // 64
        n_bytes = n // 4
        c_vals = (ctypes.c_double * n)(*vals)
        c_i2s = (ctypes.c_uint8 * n_bytes)()
        c_pos = (ctypes.c_uint64 * n_words)()
        c_neg = (ctypes.c_uint64 * n_words)()
        c_act = ctypes.c_size_t(0)
        gamma = float(lib.goldend_winsor_p95_pack(c_vals, n, c_i2s, c_pos, c_neg, n_words, ctypes.byref(c_act)))
        raw_i2s = bytes(c_i2s)
        pos_mask = 0
        neg_mask = 0
        for w in range(n_words):
            pos_mask |= int(c_pos[w]) << (64 * w)
            neg_mask |= int(c_neg[w]) << (64 * w)
        trits = unpack_i2s_hex(raw_i2s.hex(), n, mode="gaia")
        return {
            "trits": trits,
            "i2s_hex": raw_i2s.hex(),
            "scale": round(gamma, 6),
            "active": int(c_act.value),
            "energy": int(c_act.value),
            "n": n,
            "pos_mask": pos_mask,
            "neg_mask": neg_mask,
            "mode": "gaia",
            "tier": "T2_c11_neon" if lib.goldend_has_neon() else "T1_c11_swar",
        }

    ab = sorted(abs(v) for v in vals)
    cap = ab[int(0.95 * (n - 1))]
    if cap <= 1e-12:
        cap = 1.0
    clipped = [max(-cap, min(cap, v)) for v in vals]
    gamma = sum(abs(v) for v in clipped) / float(n)
    enc = GAIA_ENC if mode == "gaia" else MS_ENC
    if gamma < 1e-12:
        z = enc[0]
        z_byte = z | (z << 2) | (z << 4) | (z << 6)
        return {
            "trits": [0] * n,
            "i2s_hex": bytes([z_byte] * (n // 4)).hex(),
            "scale": 0.0,
            "active": 0,
            "energy": 0,
            "n": n,
            "pos_mask": 0,
            "neg_mask": 0,
            "mode": mode,
            "tier": "T0_python",
        }

    thr = 0.5 * gamma
    trits = []
    pos_mask = 0
    neg_mask = 0
    active = 0
    out = bytearray(n // 4)
    for i, v in enumerate(clipped):
        if v > thr:
            q = 1
            pos_mask |= 1 << i
            active += 1
        elif v < -thr:
            q = -1
            neg_mask |= 1 << i
            active += 1
        else:
            q = 0
        trits.append(q)
        out[i >> 2] |= enc[q] << (2 * (i & 3))
    return {
        "trits": trits,
        "i2s_hex": bytes(out).hex(),
        "scale": round(gamma, 6),
        "active": active,
        "energy": active,
        "n": n,
        "pos_mask": pos_mask,
        "neg_mask": neg_mask,
        "mode": mode,
        "tier": "T0_python",
    }


def unpack_i2s_hex(i2s_hex: str, n_trits: Optional[int] = None, mode: str = "gaia") -> List[int]:
    if mode not in ("gaia", "ms"):
        raise ValueError(f"Unsupported I2_S mode: {mode!r}")
    raw = bytes.fromhex(i2s_hex) if i2s_hex else b""
    dec = GAIA_DEC if mode == "gaia" else MS_DEC
    limit = n_trits if n_trits is not None else len(raw) * 4
    out: List[int] = []
    for b in raw:
        for k in range(4):
            if len(out) < limit:
                out.append(dec[(b >> (2 * k)) & 3])
    return out


def translate_i2s_rails(i2s_hex: str, n_trits: Optional[int] = None, src: str = "gaia", dst: str = "ms") -> str:
    """Losslessly translate 2-bit packed ternary hex between 'gaia' and 'ms' rails."""
    if src == dst:
        return i2s_hex.lower()
    trits = unpack_i2s_hex(i2s_hex, n_trits=n_trits, mode=src)
    pad = (4 - (len(trits) % 4)) % 4
    if pad:
        trits.extend([0] * pad)
    enc = GAIA_ENC if dst == "gaia" else MS_ENC
    out = bytearray(len(trits) // 4)
    for bi in range(len(out)):
        acc = 0
        for k in range(4):
            acc |= enc[trits[bi * 4 + k]] << (2 * k)
        out[bi] = acc
    return bytes(out).hex()


def ham_pq(pack_a: Dict[str, Any], pack_b: Dict[str, Any]) -> int:
    """2-bit plane Hamming distance across positive & negative masks."""
    dp = (int(pack_a["pos_mask"]) ^ int(pack_b["pos_mask"])).bit_count()
    dn = (int(pack_a["neg_mask"]) ^ int(pack_b["neg_mask"])).bit_count()
    return int(dp + dn)


class PackedBitplaneMatrix:
    """Pre-packed 2-bit ternary matrix in 64-bit positive/negative bitplanes (16x smaller than FP32)."""

    def __init__(self, matrix_trits: Sequence[Sequence[int]]) -> None:
        self.rows = len(matrix_trits)
        self.cols = len(matrix_trits[0]) if self.rows else 0
        self.words_per_row = (self.cols + 63) // 64
        self.m_pos = [0] * (self.rows * self.words_per_row)
        self.m_neg = [0] * (self.rows * self.words_per_row)
        for r, row in enumerate(matrix_trits):
            base = r * self.words_per_row
            for c, w in enumerate(row):
                if w > 0:
                    self.m_pos[base + (c >> 6)] |= 1 << (c & 63)
                elif w < 0:
                    self.m_neg[base + (c >> 6)] |= 1 << (c & 63)
        n_total = len(self.m_pos)
        self._c_mp = (ctypes.c_uint64 * n_total)(*self.m_pos) if n_total else None
        self._c_mn = (ctypes.c_uint64 * n_total)(*self.m_neg) if n_total else None

    def gemv(self, query_trits: Sequence[int], tier: str = "auto") -> Tuple[List[int], str]:
        if self.rows == 0:
            return [], "T0_empty"
        wpr = self.words_per_row
        q_pos = [0] * wpr
        q_neg = [0] * wpr
        for c, q in enumerate(query_trits):
            if q > 0:
                q_pos[c >> 6] |= 1 << (c & 63)
            elif q < 0:
                q_neg[c >> 6] |= 1 << (c & 63)

        lib = ensure_native_lib() if tier in ("auto", "T2", "T1_C") else None
        if lib is not None and self._c_mp is not None and self._c_mn is not None and tier in ("auto", "T2", "T1_C"):
            c_qp = (ctypes.c_uint64 * wpr)(*q_pos)
            c_qn = (ctypes.c_uint64 * wpr)(*q_neg)
            c_out = (ctypes.c_int32 * self.rows)()
            if tier != "T1_C" and lib.goldend_has_neon():
                lib.goldend_bitplane_gemv_neon(self._c_mp, self._c_mn, c_qp, c_qn, self.rows, wpr, c_out)
                return [int(c_out[r]) for r in range(self.rows)], "T2_c11_arm64_neon"
            lib.goldend_bitplane_gemv_swar(self._c_mp, self._c_mn, c_qp, c_qn, self.rows, wpr, c_out)
            return [int(c_out[r]) for r in range(self.rows)], "T1_c11_swar64"

        out_t1: List[int] = []
        for r in range(self.rows):
            base = r * wpr
            acc = 0
            for w in range(wpr):
                rp = self.m_pos[base + w]
                rn = self.m_neg[base + w]
                qp = q_pos[w]
                qn = q_neg[w]
                acc += (rp & qp).bit_count() + (rn & qn).bit_count() - (rp & qn).bit_count() - (rn & qp).bit_count()
            out_t1.append(acc)
        return out_t1, "T1_python_bitplane"


def batch_ternary_gemv(
    matrix_trits: Sequence[Sequence[int]],
    query_trits: Sequence[int],
    tier: str = "auto",
) -> Tuple[List[int], str]:
    """Compute exact integer ternary matrix-vector dot products across T0 / T1 / T2 NEON."""
    rows = len(matrix_trits)
    if rows == 0:
        return [], "T0_python_scalar"
    cols = len(query_trits)

    if tier == "T0":
        scores: List[int] = []
        for row in matrix_trits:
            acc = 0
            for c in range(cols):
                w = row[c]
                q = query_trits[c]
                if w == 0 or q == 0:
                    continue
                acc += 1 if w == q else -1
            scores.append(acc)
        return scores, "T0_python_skip_zero"

    return PackedBitplaneMatrix(matrix_trits).gemv(query_trits, tier=tier)


DOMAIN_SEEDS: Dict[str, str] = {
    "protocol_bus": "goldend protocol gaia receipt flagstaff close sha256 bus ring sqlite",
    "forward_infer": "bitnet b158 tq2 gguf rope rmsnorm swiglu ste forward token decode",
    "land_domain": "land touring terrain cad dfm hephaestus thermal bms kinship 16c1r",
    "sea_domain": "sea craft buoyancy drag current poseidon stellation liquidity koopman",
    "equal_swarm": "agent swarm router consensus ham_pq handoff temporal activepieces mcp",
}


def trit_delta_score_files(
    files: Dict[str, bytes],
    prev_close: str = GENESIS_CLOSE,
    dim: int = 64,
    threshold: float = 0.58,
    mode: str = "gaia",
) -> Dict[str, Any]:
    """Zero-SVD ternary delta scorer & milestone sealer across file maps."""
    t0 = time.perf_counter()
    for path in files:
        low = path.lower()
        if any(seg in low for seg in _BLOCKED_SEGMENTS):
            raise ValueError(f"goldend_hygiene_veto: blocked path segment in {path}")

    centroids = {
        dom: winsor_p95_absmean_pack(text_to_field_vector(seed, dim), mode=mode, prefer_native=False)
        for dom, seed in DOMAIN_SEEDS.items()
    }
    peaks = {dom: 0.0 for dom in DOMAIN_SEEDS}
    per_file = []
    for path in sorted(files):
        raw = files[path]
        snippet = f"{path}\n{raw[:2048].decode('utf-8', 'ignore')}"
        fp = winsor_p95_absmean_pack(text_to_field_vector(snippet, dim), mode=mode, prefer_native=False)
        best_score = 0.0
        best_dom = "general"
        for dom, cp in centroids.items():
            same = (int(fp["pos_mask"]) & int(cp["pos_mask"])).bit_count() + (int(fp["neg_mask"]) & int(cp["neg_mask"])).bit_count()
            opp = (int(fp["pos_mask"]) & int(cp["neg_mask"])).bit_count() + (int(fp["neg_mask"]) & int(cp["pos_mask"])).bit_count()
            dot = same - opp
            h_dist = ham_pq(fp, cp)
            sc = round(0.55 * ((dot / float(dim) + 1.0) * 0.5) + 0.45 * (1.0 - h_dist / float(2 * dim)), 4)
            if sc > peaks[dom]:
                peaks[dom] = sc
            if sc > best_score:
                best_score = sc
                best_dom = dom
        per_file.append(
            {
                "path": path,
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "i2s_hex": fp["i2s_hex"],
                "i2s_mode": mode,
                "energy": fp["energy"],
                "route_domain": best_dom,
                "route_score": best_score,
            }
        )

    triggered = sorted(d for d, s in peaks.items() if s >= threshold)
    agg_hex = hashlib.sha256("".join(p["i2s_hex"] for p in per_file).encode("utf-8")).hexdigest()[:16]
    note = f"receipt: goldend_delta_seal | files={len(files)} | gates={','.join(triggered) or 'none'} | rate={RATE}"
    close = canonical_close(prev_close, agg_hex, note)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return {
        "protocol": PROTOCOL_ID,
        "rate": RATE,
        "flags": dict(FLAGS),
        "svd_removed": True,
        "i2s_mode": mode,
        "domain_scores": peaks,
        "triggered_gates": triggered,
        "aggregate_i2s_sha": agg_hex,
        "bench_pipe_ms_per_file": round(elapsed_ms / max(1, len(files)), 4),
        "prev": prev_close,
        "note": note,
        "close": close,
        "files": per_file,
    }
