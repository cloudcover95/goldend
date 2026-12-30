# SPDX-License-Identifier: MIT
"""rope_rotary121 — RoPE (rotary position embedding),
isolated as its own module, separate from both
model_stack120 (its original in-stack home) and
rope_harness120 (the MCE strand rope; unrelated system,
shares only a name root).

Provenance: the rotary embedding is the published
standard method (Su et al., "RoFormer", arXiv
2104.09864, 2021). This implementation is written from
the mathematical definition; no external code copied.

Isolation rationale (futureproofing):
- This module is the ONLY float surface on the model
  path (math.cos / math.sin for rotation angles).
  Everything downstream of the rotation is trit /
  integer. Any future fixed-point or integer angle
  table swaps in here, behind rope_rotate(), without
  touching model_stack120 or model_block121.
- model_stack120 keeps its in-place copy (additive-only
  rule: live code is not rewritten); this module is the
  canonical home and the parity target. Migration of
  callers is a separate, operator-directed step.
- The angle schedule is theta_i = pos * base^(-2i/d)
  with base 10000.0, consecutive-pair rotation; odd
  trailing dimension passes through unrotated.

Properties (tested): norm preservation (rotation is
orthogonal per pair); relative property — rope_dot
depends only on (m - n); parity with the
model_stack120 copy is bit-exact (identical float op
order).
"""
from __future__ import annotations

import hashlib
import math

BASE_DEFAULT = 10000.0


def rope_rotate(vec, pos, base=BASE_DEFAULT):
    """Apply RoPE rotations to consecutive pairs."""
    out = list(vec)
    d = len(vec)
    for i in range(0, d - 1, 2):
        theta = pos * (base ** (-(i) / d))
        c, s = math.cos(theta), math.sin(theta)
        x, y = vec[i], vec[i + 1]
        out[i] = x * c - y * s
        out[i + 1] = x * s + y * c
    return out


def rope_dot(q, k, m, n, base=BASE_DEFAULT):
    """<R_m q, R_n k> — depends only on (m-n)."""
    rq, rk = rope_rotate(q, m, base), rope_rotate(k, n, base)
    return sum(a * b for a, b in zip(rq, rk))


def angle_table(dim, max_pos, base=BASE_DEFAULT):
    """Precomputed (cos, sin) per (pos, pair) — the swap
    point for a future fixed-point table: consumers take
    the table, the float computation stays in here."""
    table = []
    for pos in range(max_pos):
        row = []
        for i in range(0, dim - 1, 2):
            theta = pos * (base ** (-(i) / dim))
            row.append((math.cos(theta), math.sin(theta)))
        table.append(row)
    return table


def rope_rotate_tabled(vec, pos, table):
    """rope_rotate via a precomputed angle_table row;
    parity with rope_rotate is exact (same values)."""
    out = list(vec)
    for j, (c, s) in enumerate(table[pos]):
        i = 2 * j
        x, y = vec[i], vec[i + 1]
        out[i] = x * c - y * s
        out[i + 1] = x * s + y * c
    return out


def rope_rotary121_status(prev=""):
    payload = {
        "module": "rope_rotary121",
        "system": "RoPE (rotary position embedding)",
        "not_system": "rope_harness120 (MCE strand rope)",
        "provenance": "Su et al. RoFormer arXiv:2104.09864; "
                      "implemented from definition, MIT",
        "float_surface": "isolated: cos/sin in this module only",
        "base": BASE_DEFAULT,
        "swap_point": "angle_table",
    }
    h = hashlib.sha256(repr(sorted(payload.items())).encode())
    payload["close"] = h.hexdigest()[:16]
    return payload
