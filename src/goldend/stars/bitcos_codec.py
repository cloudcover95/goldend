#!/usr/bin/env python3
"""STARS Phase 1 BITCOS / I2_S / base243 codecs (Python T0, stdlib only).

BITCOS stores a 1-bit presence bitmap plus a 1-bit sign for each nonzero.
Effective width before byte padding is ``2 - z`` bits per trit.

Hysteresis band [0.375, 0.40], inclusive:

* ``z > 0.40`` -> ``BITCOS``
* ``z < 0.375`` -> ``base243``
* ``0.375 <= z <= 0.40`` -> ``I2_S`` when ``previous_layout`` is omitted
  (stateless default). If ``previous_layout`` is one of ``BITCOS``,
  ``base243``, or ``I2_S``, that layout is kept (Schmitt hysteresis).

This three-way rule is the STARS Phase 1 rule. Existing
``goldend.jepa.choose_format`` is unchanged: it is two-way
(BITCOS vs base243), treats ``z <= 0.375`` as base243 and ``z >= 0.40``
as BITCOS, and defaults the open interior to base243.

base243 here uses the little-endian digit order requested for STARS:
``sum((t + 1) * 3**i)``. Existing ``goldend.scaling.pack_trits5`` is
big-endian and is not rewritten.

C11/NEON acceleration is an optional hook and is not loaded.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Union

LAYOUTS = ("BITCOS", "base243", "I2_S")
HYSTERESIS_LOW = 0.375
HYSTERESIS_HIGH = 0.40
BINARY_OPAQUE_SUFFIXES = (".gguf", ".int8", ".bin")

HOOKS: Dict[str, Any] = {
    "tier": "T0_python_stdlib",
    "c11_neon_hook": "optional_not_loaded",
    "c_kernel_owner": "goldend",
    "watts_measured": False,
    "m4_claimed": False,
    "JUNIOR_SVD": 0,
}

# gaia: 00=0, 01=+1, 10=-1. ms: 00=-1, 01=0, 10=+1. 11 is invalid.
_GAIA_DEC = {0: 0, 1: 1, 2: -1}
_MS_DEC = {0: -1, 1: 0, 2: 1}
_GAIA_ENC = {0: 0, 1: 1, -1: 2}
_MS_ENC = {-1: 0, 0: 1, 1: 2}


def _as_trits(trits: Iterable[int]) -> List[int]:
    out: List[int] = []
    for t in trits:
        if isinstance(t, bool) or not isinstance(t, int) or t not in (-1, 0, 1):
            raise ValueError(f"trit must be -1, 0, or +1, got {t!r}")
        out.append(t)
    return out


def _check_mode(mode: str) -> str:
    if mode not in ("gaia", "ms"):
        raise ValueError(f"mode must be 'gaia' or 'ms', got {mode!r}")
    return mode


def measure_zero_density(trits: Sequence[int]) -> float:
    vals = _as_trits(trits)
    n = len(vals)
    if n == 0:
        return 0.0
    zeros = sum(1 for t in vals if t == 0)
    return zeros / n


def _canonical_layout(name: Optional[str]) -> Optional[str]:
    if name is None:
        return None
    key = str(name).strip()
    aliases = {
        "BITCOS": "BITCOS",
        "bitcos": "BITCOS",
        "base243": "base243",
        "BASE243": "base243",
        "I2_S": "I2_S",
        "i2s": "I2_S",
        "i2_s": "I2_S",
    }
    if key not in aliases:
        raise ValueError(f"unknown layout {name!r}")
    return aliases[key]


def select_layout(z: float, previous_layout: Optional[str] = None) -> str:
    """Select BITCOS, base243, or I2_S from zero density ``z``.

    Exact rule (band inclusive):
    - z > 0.40 -> BITCOS
    - z < 0.375 -> base243
    - 0.375 <= z <= 0.40 and previous_layout is None -> I2_S
    - 0.375 <= z <= 0.40 and previous_layout is a known layout -> previous_layout
    """
    zf = float(z)
    if not 0.0 <= zf <= 1.0:
        raise ValueError("z must be in [0, 1]")
    prev = _canonical_layout(previous_layout)
    if zf > HYSTERESIS_HIGH:
        return "BITCOS"
    if zf < HYSTERESIS_LOW:
        return "base243"
    if prev is None:
        return "I2_S"
    return prev


def pack_bitcos(trits: Sequence[int]) -> Dict[str, Any]:
    """Pack presence bitmap + signs of nonzeros. LSB-first within each byte."""
    vals = _as_trits(trits)
    n = len(vals)
    presence = bytearray((n + 7) // 8)
    signs: List[int] = []
    for i, t in enumerate(vals):
        if t != 0:
            presence[i // 8] |= 1 << (i % 8)
            signs.append(1 if t == 1 else 0)
    nz = len(signs)
    sign_bytes = bytearray((nz + 7) // 8)
    for i, s in enumerate(signs):
        if s:
            sign_bytes[i // 8] |= 1 << (i % 8)
    z = 0.0 if n == 0 else (n - nz) / n
    effective = 2.0 - z
    if n:
        counted = (n + nz) / n
        if abs(counted - effective) > 1e-12:
            raise AssertionError("BITCOS width identity failed")
    return {
        "format": "BITCOS",
        "length": n,
        "nonzero_count": nz,
        "presence": bytes(presence),
        "signs": bytes(sign_bytes),
        "zero_density": z,
        "effective_bpw": effective,
        "hooks": dict(HOOKS),
    }


def unpack_bitcos(payload: Dict[str, Any]) -> List[int]:
    if not isinstance(payload, dict):
        raise ValueError("BITCOS payload must be a dict")
    n = int(payload["length"])
    nz = int(payload["nonzero_count"])
    if n < 0 or nz < 0 or nz > n:
        raise ValueError("invalid BITCOS length or nonzero_count")
    presence = bytes(payload["presence"])
    sign_bytes = bytes(payload["signs"])
    if len(presence) != (n + 7) // 8:
        raise ValueError("BITCOS presence bitmap length mismatch")
    if len(sign_bytes) != (nz + 7) // 8:
        raise ValueError("BITCOS sign vector length mismatch")
    out: List[int] = []
    si = 0
    for i in range(n):
        if (presence[i // 8] >> (i % 8)) & 1:
            if si >= nz:
                raise ValueError("BITCOS presence bits exceed nonzero_count")
            bit = (sign_bytes[si // 8] >> (si % 8)) & 1
            out.append(1 if bit else -1)
            si += 1
        else:
            out.append(0)
    if si != nz:
        raise ValueError("BITCOS nonzero_count does not match presence bitmap")
    return out


def pack_i2s(trits: Sequence[int], mode: str = "gaia") -> Dict[str, Any]:
    """2 bits per trit, 4 trits per byte, LSB-first. mode is gaia or ms."""
    mode = _check_mode(mode)
    vals = _as_trits(trits)
    enc = _GAIA_ENC if mode == "gaia" else _MS_ENC
    n = len(vals)
    out = bytearray((n + 3) // 4)
    for i, t in enumerate(vals):
        out[i >> 2] |= enc[t] << (2 * (i & 3))
    return {
        "format": "I2_S",
        "mode": mode,
        "length": n,
        "data": bytes(out),
    }


def unpack_i2s(payload: Dict[str, Any]) -> List[int]:
    if not isinstance(payload, dict):
        raise ValueError("I2_S payload must be a dict")
    mode = _check_mode(str(payload.get("mode", "gaia")))
    n = int(payload["length"])
    data = bytes(payload["data"])
    if n < 0 or len(data) != (n + 3) // 4:
        raise ValueError("I2_S data length mismatch")
    dec = _GAIA_DEC if mode == "gaia" else _MS_DEC
    out: List[int] = []
    for i in range(n):
        code = (data[i >> 2] >> (2 * (i & 3))) & 3
        if code == 3:
            raise ValueError("invalid I2_S code 0b11")
        out.append(dec[code])
    return out


def pack_base243(trits: Sequence[int]) -> Dict[str, Any]:
    """5 trits per byte, little-endian digits: sum((t+1) * 3**i), value 0..242."""
    vals = _as_trits(trits)
    n = len(vals)
    out = bytearray()
    for i in range(0, n, 5):
        chunk = vals[i:i + 5]
        acc = 0
        for j, t in enumerate(chunk):
            acc += (t + 1) * (3 ** j)
        if not 0 <= acc <= 242:
            raise ValueError("base243 digit out of range")
        out.append(acc)
    return {"format": "base243", "length": n, "data": bytes(out)}


def unpack_base243(payload: Dict[str, Any]) -> List[int]:
    if not isinstance(payload, dict):
        raise ValueError("base243 payload must be a dict")
    n = int(payload["length"])
    data = bytes(payload["data"])
    if n < 0 or len(data) != (n + 4) // 5:
        raise ValueError("base243 data length mismatch")
    out: List[int] = []
    for b in data:
        if b > 242:
            raise ValueError("base243 byte > 242")
        chunk = []
        v = b
        for _ in range(5):
            chunk.append(v % 3 - 1)
            v //= 3
        out.extend(chunk)
    return out[:n]


def gaia_code_to_ms_code(code: int) -> int:
    if isinstance(code, bool) or not isinstance(code, int) or code not in (0, 1, 2):
        raise ValueError(f"invalid gaia code {code!r}")
    return _MS_ENC[_GAIA_DEC[code]]


def ms_code_to_gaia_code(code: int) -> int:
    if isinstance(code, bool) or not isinstance(code, int) or code not in (0, 1, 2):
        raise ValueError(f"invalid ms code {code!r}")
    return _GAIA_ENC[_MS_DEC[code]]


def _translate_codes(data: bytes, n: int, src: str) -> bytes:
    src = _check_mode(src)
    if n < 0 or len(data) != (n + 3) // 4:
        raise ValueError("I2_S stream length mismatch")
    conv = gaia_code_to_ms_code if src == "gaia" else ms_code_to_gaia_code
    out = bytearray(len(data))
    for i in range(n):
        code = (data[i >> 2] >> (2 * (i & 3))) & 3
        if code == 3:
            raise ValueError("invalid I2_S code 0b11")
        out[i >> 2] |= conv(code) << (2 * (i & 3))
    for i in range(n, len(data) * 4):
        code = (data[i >> 2] >> (2 * (i & 3))) & 3
        if code == 3:
            raise ValueError("invalid I2_S code 0b11")
    return bytes(out)


def translate_gaia_to_ms(data: Union[bytes, bytearray], n: int) -> bytes:
    return _translate_codes(bytes(data), int(n), "gaia")


def translate_ms_to_gaia(data: Union[bytes, bytearray], n: int) -> bytes:
    return _translate_codes(bytes(data), int(n), "ms")


def _suffix_name(path_or_name: Union[str, Path]) -> str:
    text = str(path_or_name).strip()
    text = text.split("?", 1)[0].split("#", 1)[0]
    return text.replace("\\", "/").rsplit("/", 1)[-1].lower()


def is_binary_opaque(path_or_name: Union[str, Path]) -> bool:
    name = _suffix_name(path_or_name)
    return any(name.endswith(suf) for suf in BINARY_OPAQUE_SUFFIXES)


def guard_text_routing(path_or_name: Union[str, Path]) -> Dict[str, Any]:
    """Binary .gguf/.int8/.bin never enter text routing."""
    opaque = is_binary_opaque(path_or_name)
    if opaque:
        return {
            "binary_opaque": True,
            "enter_text_routing": False,
            "reason": "binary_opaque_suffix",
            "name": str(path_or_name),
        }
    return {
        "binary_opaque": False,
        "enter_text_routing": True,
        "reason": "not_binary_opaque",
        "name": str(path_or_name),
    }
