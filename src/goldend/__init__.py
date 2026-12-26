# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""goldend — Local-First Agent x Swarm x AGI Forward Trit-Efficient Data Protocol."""
from __future__ import annotations

from .protocol import (
    BIND_HOST,
    FLAGS,
    PROTOCOL_ID,
    RATE,
    SCHEMAS,
    ReceiptChain,
    assert_loopback_host,
    canonical_close,
    evaluate_flagstaff_votes,
    seal_triple_hash,
)
from .trit_pack import (
    batch_ternary_gemv,
    ham_pq,
    text_to_field_vector,
    translate_i2s_rails,
    trit_delta_score_files,
    unpack_i2s_hex,
    winsor_p95_absmean_pack,
)

__version__ = "0.1.0"
__all__ = [
    "BIND_HOST",
    "FLAGS",
    "PROTOCOL_ID",
    "RATE",
    "SCHEMAS",
    "ReceiptChain",
    "assert_loopback_host",
    "batch_ternary_gemv",
    "canonical_close",
    "evaluate_flagstaff_votes",
    "ham_pq",
    "seal_triple_hash",
    "text_to_field_vector",
    "translate_i2s_rails",
    "trit_delta_score_files",
    "unpack_i2s_hex",
    "winsor_p95_absmean_pack",
]
