"""STARS Phase 1 — Adaptive Trit-Pack Core with BITCOS (stdlib T0).

Python package lives at ``src/goldend/stars`` because goldend imports from ``src``.
C11/NEON hooks are optional and not loaded.
"""

from .bitcos_codec import (
    HOOKS,
    guard_text_routing,
    is_binary_opaque,
    pack_base243,
    pack_bitcos,
    pack_i2s,
    select_layout,
    unpack_base243,
    unpack_bitcos,
    unpack_i2s,
)
from .trit_layout_router import (
    exact_energy_upper_bound,
    measure_zero_density,
    route_block,
    route_top1_exact,
    stars_status,
)

__all__ = [
    "HOOKS",
    "guard_text_routing",
    "is_binary_opaque",
    "pack_base243",
    "pack_bitcos",
    "pack_i2s",
    "select_layout",
    "unpack_base243",
    "unpack_bitcos",
    "unpack_i2s",
    "exact_energy_upper_bound",
    "measure_zero_density",
    "route_block",
    "route_top1_exact",
    "stars_status",
]
