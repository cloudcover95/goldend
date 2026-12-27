# SPDX-License-Identifier: MIT
# Protocol: goldend-osai-omega/1
"""L3 probe adapter for compute_envelope (pure user-space).

compute_envelope.probe() looks for `goldend.trit_native.available()` to decide
whether L3 (C11/NEON goldend_trit) is present. That module did not exist, so
the probe always reported L3 absent and trit_infer always sat on L0.

This adapter reuses trit_pack.ensure_native_lib(), which compiles
csrc/goldend_trit.c into the temp cache (never into the repo) and loads it
with ctypes. On x86 the C11 code runs its SWAR64 path; NEON is ARM64 only.
"""
from __future__ import annotations

from typing import Any, Optional


def _lib() -> Optional[Any]:
    try:
        from .trit_pack import ensure_native_lib
        return ensure_native_lib()
    except Exception:
        return None


def available() -> bool:
    """True when the C11 goldend_trit shared library builds and loads here."""
    return _lib() is not None


def has_neon() -> bool:
    """True only when the loaded C library was built with ARM NEON."""
    lib = _lib()
    if lib is None:
        return False
    try:
        return bool(lib.goldend_has_neon())
    except Exception:
        return False
