#!/usr/bin/env python3
"""STARS Phase 1 per-block trit layout router (Python T0, stdlib only).

Measures zero density and dispatches BITCOS / base243 / I2_S using
``select_layout``. Binary sources (.gguf, .int8, .bin) are refused
before any text-routing interpretation.

Exact dot-product pre-filter:
    <q, r> <= min(E_q, E_r)
where E_x is the count of nonzero trits. A candidate is skipped only
when that bound cannot beat the current best. For a strict ``>``
argmax (earlier index wins ties) the skip test is ``bound <= best``.
When ties are requested, the skip test is ``bound < best`` so every
tie is still scored. Zero false negatives versus brute force.

Relationship to existing filters (not replaced, not duplicated in
JuniorHome):

* ``goldend.trit_filter.filter_route`` and JuniorHome
  ``kernel/bench/horizon_trit_math.filter_route`` prune the route key
  ``11*dot - 9*ham`` with ``key <= 29*min(Ea, Eb) - 9*(Ea + Eb)``.
* ``goldend.trit_filter.layout_stream`` / ``goldend.jepa.choose_format``
  choose only BITCOS vs base243.
* This router adds the three-way STARS layout choice and a top-1
  filter on the raw ternary dot. It does not change those modules.

C11/NEON hooks stay optional and unloaded.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

from ..protocol import BIND_HOST, FLAGS, PROTOCOL_ID, RATE
from .bitcos_codec import (
    HOOKS,
    guard_text_routing,
    measure_zero_density,
    pack_base243,
    pack_bitcos,
    pack_i2s,
    select_layout,
    unpack_base243,
    unpack_bitcos,
    unpack_i2s,
)

BOUND_RULE = "<q, r> <= min(E_q, E_r)"


def _energy(trits: Sequence[int]) -> int:
    return sum(1 for v in trits if v != 0)


def _dot(a: Sequence[int], b: Sequence[int]) -> int:
    return sum(x * y for x, y in zip(a, b))


def exact_energy_upper_bound(eq: int, er: int) -> int:
    """Exact ternary inner-product upper bound min(E_q, E_r)."""
    if isinstance(eq, bool) or isinstance(er, bool) or not isinstance(eq, int) or not isinstance(er, int):
        raise ValueError("energies must be integers")
    if eq < 0 or er < 0:
        raise ValueError("energies must be >= 0")
    return min(eq, er)


def route_block(
    trits: Sequence[int],
    previous_layout: Optional[str] = None,
    source_path: Optional[str] = None,
    mode: str = "gaia",
) -> Dict[str, Any]:
    """Measure z, choose a layout, pack, and verify exact roundtrip."""
    if source_path is not None:
        guard = guard_text_routing(source_path)
        if guard["binary_opaque"]:
            return {
                "ok": False,
                "binary_opaque": True,
                "enter_text_routing": False,
                "reason": guard["reason"],
                "source_path": str(source_path),
                "layout": None,
                "packed": None,
            }
    vals = list(trits)
    z = measure_zero_density(vals)
    layout = select_layout(z, previous_layout)
    if layout == "BITCOS":
        packed = pack_bitcos(vals)
        restored = unpack_bitcos(packed)
    elif layout == "base243":
        packed = pack_base243(vals)
        restored = unpack_base243(packed)
    else:
        packed = pack_i2s(vals, mode=mode)
        restored = unpack_i2s(packed)
    if restored != [int(t) for t in vals]:
        raise AssertionError("layout roundtrip mismatch")
    return {
        "ok": True,
        "binary_opaque": False,
        "enter_text_routing": True,
        "layout": layout,
        "zero_density": z,
        "length": len(vals),
        "previous_layout": previous_layout,
        "packed": packed,
        "roundtrip_exact": True,
        "hooks": dict(HOOKS),
    }


def route_top1_exact(
    query: Sequence[int],
    candidates: Sequence[Sequence[int]],
    return_ties: bool = False,
) -> Dict[str, Any]:
    """Exact top-1 ternary dot with energy-bound pruning.

    Skip a candidate only when min(E_q, E_r) cannot beat the current
    best score. Ties keep the earlier index, matching brute-force
    strict ``>`` argmax.
    """
    from .bitcos_codec import _as_trits

    q = _as_trits(query)
    rows = [_as_trits(c) for c in candidates]
    for row in rows:
        if len(row) != len(q):
            raise ValueError("candidate length must match query length")
    eq = _energy(q)
    best_score: Optional[int] = None
    best_index: Optional[int] = None
    evaluated = 0
    pruned = 0
    scored: List[Optional[int]] = [None] * len(rows)
    for i, row in enumerate(rows):
        er = _energy(row)
        bound = exact_energy_upper_bound(eq, er)
        if best_score is not None:
            cannot_beat = bound < best_score if return_ties else bound <= best_score
            if cannot_beat:
                pruned += 1
                continue
        evaluated += 1
        score = _dot(q, row)
        scored[i] = score
        if best_score is None or score > best_score:
            best_score = score
            best_index = i
    ties: List[int] = []
    if return_ties and best_score is not None:
        for i, row in enumerate(rows):
            if scored[i] is None:
                # Not pruned under the tie rule, so this should not happen.
                scored[i] = _dot(q, row)
            if scored[i] == best_score:
                ties.append(i)
    return {
        "best_index": best_index,
        "best_score": best_score,
        "ties": ties,
        "return_ties": bool(return_ties),
        "filter_stats": {
            "candidates": len(rows),
            "evaluated": evaluated,
            "pruned": pruned,
            "bound_rule": BOUND_RULE,
            "zero_false_negatives_guaranteed": True,
        },
    }


def stars_status() -> Dict[str, Any]:
    flags = {k: False for k in FLAGS}
    return {
        "protocol": PROTOCOL_ID,
        "rate": RATE,
        "model_pull": False,
        "bind": BIND_HOST,
        "JUNIOR_SVD": 0,
        "watts_measured": False,
        "m4_claimed": False,
        "home_is_linux_kernel_tree": False,
        "c_kernel_owner": "goldend",
        "land_is_c_kernel": False,
        "sea_is_c_kernel": False,
        "sea_pin_added": False,
        "safety_flags": flags,
        "hooks": dict(HOOKS),
        "hysteresis_band": [0.375, 0.40],
        "hysteresis_rule": (
            "z > 0.40 -> BITCOS; z < 0.375 -> base243; "
            "0.375 <= z <= 0.40 -> previous_layout if given else I2_S"
        ),
        "existing_layout_choice": "goldend.jepa.choose_format (BITCOS vs base243, unchanged)",
        "existing_energy_filter": (
            "goldend.trit_filter.filter_route bounds route_key "
            "11*dot-9*ham by 29*min(Ea,Eb)-9*(Ea+Eb); unchanged"
        ),
        "dot_bound_rule": BOUND_RULE,
    }
