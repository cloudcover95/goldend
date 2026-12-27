# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Canonical core adapter bridging goldend.protocol + goldend.trit_pack for sandbox modules."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Union

from .protocol import (
    BIND_HOST as BIND,
    FLAGS,
    GENESIS_CLOSE,
    PROTOCOL_ID as PROTOCOL,
    RATE,
    canonical_close,
    evaluate_flagstaff_votes,
)
from .trit_pack import (
    GAIA_DEC,
    GAIA_ENC,
    MS_DEC,
    MS_ENC,
    ham_pq as _ham_pq_bytes,
    winsor_p95_absmean_pack,
)


def pack_i2s_hex(trits: Sequence[int], mode: str = "gaia") -> str:
    """Pack ternary values {-1, 0, +1} into 2-bit I2_S hex string (gaia or ms rail)."""
    enc = GAIA_ENC if mode == "gaia" else MS_ENC
    out = bytearray()
    for i in range(0, len(trits), 4):
        b = 0
        for j in range(4):
            if i + j < len(trits):
                t = int(trits[i + j])
                t = 1 if t > 0 else (-1 if t < 0 else 0)
                b |= (enc[t] & 0x3) << (2 * j)
        out.append(b)
    return out.hex()


def unpack_trits(data: Union[bytes, bytearray, str], n: int, mode: str = "gaia") -> List[int]:
    """Unpack n ternary values from 2-bit I2_S bytes or hex string."""
    raw = bytes.fromhex(data) if isinstance(data, str) else bytes(data)
    dec = GAIA_DEC if mode == "gaia" else MS_DEC
    out: List[int] = []
    for i in range(n):
        byte_idx = i >> 2
        code = (raw[byte_idx] >> (2 * (i & 3))) & 0x3 if byte_idx < len(raw) else 0
        out.append(dec[code])
    return out


def junior_absmean(vals: Sequence[float]) -> Dict[str, Any]:
    """Winsor-P95 + AbsMean ternary quantization returning trits, bitplanes, scale, n, and dual I2_S hex."""
    seq = [float(v) for v in vals]
    n = len(seq)
    if n == 0:
        return {
            "trits": [],
            "scale": 0.0,
            "n": 0,
            "i2s_hex": "",
            "i2s_hex_ms": "",
            "pos_mask": 0,
            "neg_mask": 0,
            "active": 0,
            "energy": 0,
        }
    res = winsor_p95_absmean_pack(seq)
    trits = [int(t) for t in res["trits"][:n]]
    pos_mask = 0
    neg_mask = 0
    active = 0
    for i, t in enumerate(trits):
        if t > 0:
            pos_mask |= 1 << i
            active += 1
        elif t < 0:
            neg_mask |= 1 << i
            active += 1
    return {
        "trits": trits,
        "scale": float(res["scale"]),
        "n": n,
        "i2s_hex": pack_i2s_hex(trits, "gaia"),
        "i2s_hex_ms": pack_i2s_hex(trits, "ms"),
        "pos_mask": pos_mask,
        "neg_mask": neg_mask,
        "active": active,
        "energy": active,
    }


def ham_pq(
    a: Union[Dict[str, Any], Sequence[int], bytes, str],
    b: Union[Dict[str, Any], Sequence[int], bytes, str],
) -> int:
    """Bitplane Hamming distance: popcount(pos_a ^ pos_b) + popcount(neg_a ^ neg_b)."""
    if isinstance(a, dict) and "pos_mask" in a and isinstance(b, dict) and "pos_mask" in b:
        return (a["pos_mask"] ^ b["pos_mask"]).bit_count() + (a["neg_mask"] ^ b["neg_mask"]).bit_count()
    if isinstance(a, dict) and "trits" in a:
        a = a["trits"]
    if isinstance(b, dict) and "trits" in b:
        b = b["trits"]
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        pa = na = pb = nb = 0
        for i, t in enumerate(a):
            if t > 0:
                pa |= 1 << i
            elif t < 0:
                na |= 1 << i
        for i, t in enumerate(b):
            if t > 0:
                pb |= 1 << i
            elif t < 0:
                nb |= 1 << i
        return (pa ^ pb).bit_count() + (na ^ nb).bit_count()
    ba = bytes.fromhex(a) if isinstance(a, str) else bytes(a)
    bb = bytes.fromhex(b) if isinstance(b, str) else bytes(b)
    return _ham_pq_bytes(ba, bb)


def flagstaff_votes(note: str, prev: str, pack: Union[bytes, bytearray, str] = b"") -> Dict[str, bool]:
    """Evaluate Flagstaff 6-vote AND gate for a receipt."""
    return evaluate_flagstaff_votes(note=note, prev=prev, pack=pack)


def gaia_receipt(
    note: str,
    prev: str = GENESIS_CLOSE,
    pack: Union[bytes, bytearray, str] = b"",
    *,
    pack_hex: Optional[str] = None,
) -> Dict[str, Any]:
    """Emit canonical goldend-osai-omega/1 receipt with Flagstaff 6-vote AND gate."""
    raw_pack: Union[bytes, bytearray, str] = pack_hex if pack_hex is not None else pack
    if isinstance(raw_pack, str):
        is_hex = len(raw_pack) % 2 == 0 and all(c in "0123456789abcdefABCDEF" for c in raw_pack)
        pack_bytes = bytes.fromhex(raw_pack) if is_hex else raw_pack.encode("utf-8")
        p_hex = raw_pack if is_hex else pack_bytes.hex()
    else:
        pack_bytes = bytes(raw_pack)
        p_hex = pack_bytes.hex()
    votes = flagstaff_votes(note, prev, pack_bytes)
    passed = sum(1 for v in votes.values() if v)
    close = canonical_close(prev, pack_bytes, note)
    return {
        "protocol": PROTOCOL,
        "rate": RATE,
        "bind": BIND,
        "flags": dict(FLAGS),
        "note": note,
        "prev": prev,
        "pack_hex": p_hex,
        "votes": votes,
        "votes_passed": passed,
        "accepted": passed == len(votes) and len(votes) == 6,
        "close": close,
    }


def verify_row(row: Dict[str, Any], expected_prev: Optional[str] = None) -> bool:
    """Verify receipt close hash, prev chain link, protocol, rate, bind, and Flagstaff votes."""
    if not isinstance(row, dict):
        return False
    if row.get("protocol") != PROTOCOL or row.get("rate") != RATE or row.get("bind") != BIND:
        return False
    if expected_prev is not None and row.get("prev") != expected_prev:
        return False
    p_hex = row.get("pack_hex", "")
    is_hex = isinstance(p_hex, str) and len(p_hex) % 2 == 0 and all(c in "0123456789abcdefABCDEF" for c in p_hex)
    pack_bytes = bytes.fromhex(p_hex) if is_hex else str(p_hex).encode("utf-8")
    expected_close = canonical_close(str(row.get("prev", "")), pack_bytes, str(row.get("note", "")))
    votes = row.get("votes", {})
    return row.get("close") == expected_close and bool(votes) and all(votes.values())
