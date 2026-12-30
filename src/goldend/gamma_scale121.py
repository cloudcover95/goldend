# SPDX-License-Identifier: MIT
"""gamma_scale121 — rigid naming + protocol alignment
for the gamma inference scale.

Canonical quantity (one name per surface, no synonyms
introduced):
  gamma  := mean( min(|v_i|, cap) ),
  cap    := sorted|v| at index int((n-1)*0.95),
  thresh := 0.5 * gamma,
  trit_i := +1 if clip(v_i) > thresh, -1 if < -thresh,
            else 0; gaia I2_S packing, LSB-first.

Name map (rigid):
  gamma            — JuniorDrive core/trit_kinematic.py
                     (winsor_p95_i2s), the origin surface.
  scale            — goldend core junior_absmean's field
                     name for the SAME quantity. Parity
                     is tested, not assumed.
  wire name        — the trit MCP server declares it:
                     quantization.wire_math =
                     "winsor_p95_junior_absmean_i2s"
                     (JuniorHome kernel/trit_mcp).
  junior_absmean   — the function name; never renamed.

Known edge divergence (recorded, not silently fixed):
the zero-guard differs by surface — goldend core uses
scale < 1e-12, trit_kinematic uses gamma >= 1e-9 as
its active band. In the band [1e-12, 1e-9) the two
surfaces disagree on whether trits fire. Canonical
here: goldend core (1e-12). Drive parity tests use
values outside the band.

L4 merge rule (binding, from ORIGIN_GAMMA121): gamma
does NOT merge by averaging shard gammas. Exact merge
requires (capped_sum, n) pairs under a COMMON cap, and
the cap is a full-set order statistic: merge_gamma_pairs
is exact iff the supplied cap is the full-set cap.
"""
from __future__ import annotations

import hashlib

from .core import PROTOCOL, RATE, BIND, junior_absmean
from .drive import winsor_p95_i2s as drive_pack

NAMES = {
    "gamma": "trit_kinematic winsor_p95_i2s field",
    "scale": "goldend core junior_absmean field (same value)",
    "wire_math": "winsor_p95_junior_absmean_i2s",
    "function": "junior_absmean (never renamed)",
    "mcp_tool": "trit_winsor_pack",
}


def gamma_of(values):
    """Canonical gamma + full pack, via junior_absmean."""
    r = junior_absmean(values)
    return {"gamma": r["scale"], "thresh": 0.5 * r["scale"],
            "trits": r["trits"], "i2s_hex": r["i2s_hex"],
            "active": r["active"], "n": r["n"]}


def cap_of(values):
    ws = sorted(abs(float(v)) for v in values)
    if not ws:
        return 0.0
    return ws[int((len(ws) - 1) * 0.95)]


def capped_sum_pair(values, cap):
    """(sum of min(|v|, cap), n) — the only exact
    shard-merge unit for gamma."""
    vals = [float(v) for v in values]
    return (sum(min(abs(v), cap) for v in vals), len(vals))


def merge_gamma_pairs(pairs):
    """Exact gamma from (capped_sum, n) pairs, valid iff
    every pair was computed under the full-set cap."""
    total = sum(p[0] for p in pairs)
    n = sum(p[1] for p in pairs)
    return total / n if n else 0.0


def drive_parity(values):
    """Parity vs the origin surface (trit_kinematic via
    goldend drive). Returns per-field verdicts; gamma
    compared at drive's 6dp rounding, trits on the
    unpadded length."""
    mine = gamma_of(values)
    ref = drive_pack(values)
    return {
        "gamma_equal_6dp": round(mine["gamma"], 6) == ref["gamma"],
        "trits_equal": mine["trits"] == _drive_trits(values),
        "active_equal": mine["active"] == ref["active"],
    }


def _drive_trits(values):
    ref = drive_pack(values)
    from .core import unpack_trits
    packed = bytes.fromhex(ref["i2s_hex"]) if ref["i2s_hex"] else b""
    return unpack_trits(packed, len(values), "gaia")


def gamma_scale121_status(prev=""):
    payload = {"module": "gamma_scale121",
               "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
               "names": dict(NAMES),
               "zero_guard_canonical": "core scale < 1e-12",
               "edge_divergence": "drive gamma >= 1e-9 band recorded",
               "merge_rule": "(capped_sum, n) pairs, common full-set cap only"}
    h = hashlib.sha256(repr(sorted(payload.items())).encode())
    payload["close"] = h.hexdigest()[:16]
    return payload
