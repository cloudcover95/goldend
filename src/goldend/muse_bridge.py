# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Muse 4B Side-Training Sandbox, Land-vs-Sea Span & Runtime/MCP Bridge for `goldend`.

Bridges:
  1. In-house 4B BitNet b1.58 I2_S/TQ2_0 side-training architectural profile and
     deterministic micro-sandbox STE inference (zero weight downloads, `model_pull=False`).
  2. Unified `JuniorLand` vs `JuniorSea` domain span and canonical 9-slot sibling
     registry across all three `goldend-osai-omega/1` receipt conventions:
       - `fieldcore_i2s`: blake2b byte-trigram -> Winsor-P95 I2_S -> sha256(prev||pack||note)[:16]
       - `stock_rate_close`: sha256(prev||pack||note||b"0.05")[:16]
       - `sha256_vec_i2s`: sha256 32-dim -> AbsMean I2_S -> sha256(prev||pack||note)[:16]
  3. Honest Python-engine <-> Linux C11/NEON <-> Apple Silicon Metal/MLX <-> MCP
     runtime descriptors, plus stdlib AST loopback-CORS invariant verification.
"""
from __future__ import annotations

import ast
import hashlib
import json
import math
from typing import Any, Dict, List, Optional, Sequence

from .forward_infer import BitNetB158ForwardModel, ForwardConfig, GoldendBPETokenizer
from .protocol import (
    BIND_HOST,
    FLAGS,
    GENESIS_CLOSE,
    LOOPBACK_HOSTS,
    PROTOCOL_ID,
    RATE,
    assert_loopback_host,
    canonical_close,
    evaluate_flagstaff_votes,
    seal_triple_hash,
)
from .trit_pack import winsor_p95_absmean_pack

EXECUTION_PLANE = "user-space"
RATE_BYTES = b"0.05"
TILE_BUDGET_BYTES = 32_768

# Target 4B in-house BitNet b1.58 ternary architecture specification (side-trained via Muse sandbox).
# Weight & KV sizing matches the 32 KB tile-budget scale-flip contract; no external weights are pulled.
MUSE_4B_PROFILE: Dict[str, Any] = {
    "name": "muse-4b-b158-i2s",
    "protocol": PROTOCOL_ID,
    "params_total": 4_020_000_000,
    "n_layers": 32,
    "d_model": 3072,
    "n_heads": 24,
    "n_kv_heads": 8,
    "ffn_dim": 8192,
    "vocab_size": 32_768,
    "weight_format": "I2_S/TQ2_0",
    "activation_format": "INT8_ABSMAX",
    "i2s_weights_bytes": 906_000_000,
    "mixed_fp32_emb_norm_bytes": 2_480_000_000,
    "i2s_kv_bytes_per_token": 18_576,
    "tile_budget_bytes": TILE_BUDGET_BYTES,
    "kv_tokens_per_32kb_tile_i2s": TILE_BUDGET_BYTES // 18_576,
    "kv_tokens_per_32kb_tile_fp32": 0,
    "model_pull": False,
    "execution_plane": EXECUTION_PLANE,
}

# Canonical 9-slot sibling registry audited from the goldend-osai-omega/1 tech sheets.
SIBLING_SLOTS: Dict[str, Dict[str, Any]] = {
    "JuniorMemSys-Suite": {
        "slot": 5, "plane": "notes", "role": "palace", "kingdom": "Land",
        "binding": "kernel/engines/omni_svd_tda.py tda-mesh",
        "gaia_module": "gaia_bridge.py", "close_family": "sha256_vec_i2s",
    },
    "JuniorOmega": {
        "slot": 7, "plane": "cad", "role": "cad", "kingdom": "Land",
        "binding": "kernel/engines/omega_spatial_rail.py gcode-dryrun",
        "gaia_module": "core/gaia_receipt.py", "close_family": "fieldcore_i2s",
    },
    "JuniorStock": {
        "slot": 10, "plane": "stock", "role": "quant-book", "kingdom": "Sea",
        "binding": "kernel/stock/privilege_split.py paper-gate",
        "gaia_module": "src/juniorstock/gaia_receipt.py", "close_family": "stock_rate_close",
    },
    "JuniorQuant": {
        "slot": 11, "plane": "stock", "role": "quant", "kingdom": "Sea",
        "binding": "kernel/stock/ingest_trit.py atml-45w",
        "gaia_module": "src/jc_quant/gaia_receipt.py", "close_family": "stock_rate_close",
    },
    "stocksnode": {
        "slot": 12, "plane": "stock", "role": "quant", "kingdom": "Sea",
        "binding": "kernel/stock/consume_research.py telemetry-jsonl",
        "gaia_module": "src/stocksnode/core/gaia_receipt.py", "close_family": "stock_rate_close",
    },
    "web3node": {
        "slot": 13, "plane": "vault", "role": "web3", "kingdom": "Sea",
        "binding": "web3node/deck_port.py receipt-chain",
        "gaia_module": "gaia_receipt.py", "close_family": "fieldcore_i2s",
    },
    "JuniorSOL": {
        "slot": 14, "plane": "vault", "role": "web3", "kingdom": "Sea",
        "binding": "kernel/sol/consensus_vault.py naming-preferred",
        "gaia_module": "gaia_receipt.py", "close_family": "fieldcore_i2s",
    },
    "JuniorPoker": {
        "slot": 19, "plane": "notes", "role": "vertical", "kingdom": "Sea",
        "binding": "127.0.0.1 sha3-256 holdem",
        "gaia_module": "gaia_bridge.py", "close_family": "sha256_vec_i2s",
    },
    "JuniorPython-Suite": {
        "slot": 20, "plane": "os", "role": "runtime", "kingdom": "Land",
        "binding": "kernel/engines/python_adapter.py",
        "gaia_module": "core/gaia_receipt.py", "close_family": "fieldcore_i2s",
    },
}

# Honest cross-runtime architectural matrix bridging Python engines, Linux/Metal kernels, and MCP.
RUNTIME_TARGET_MATRIX: Dict[str, Dict[str, Any]] = {
    "python_engine": {
        "layer": "workflow-orchestrator",
        "stdlib_only": True,
        "execution_plane": EXECUTION_PLANE,
        "i2s_internal_encoding": {"-1": "10", "0": "00", "+1": "01", "bit_order": "LSB-first"},
        "transport": "in-process / stdio-jsonrpc",
        "bind_host": BIND_HOST,
    },
    "linux_c11_neon": {
        "layer": "native-kernel-sdk",
        "source": "csrc/goldend_trit.c",
        "isa_targets": ["x86_64", "aarch64-neon"],
        "tile_budget_bytes": TILE_BUDGET_BYTES,
        "execution_plane": EXECUTION_PLANE,
        "watts_measured": False,
    },
    "metal_mlx_darwin": {
        "layer": "apple-silicon-runtime",
        "isa_targets": ["arm64-apple-darwin", "asahi-aarch64"],
        "gguf_export_type": "TQ2_0",
        "ms_bitnet_export_only": True,
        "execution_plane": EXECUTION_PLANE,
        "watts_measured": False,
    },
    "mcp_stdio_loopback": {
        "layer": "agent-tool-bus",
        "transport": "jsonrpc-2.0-stdio",
        "bind_host": BIND_HOST,
        "cors_wildcard_allowed": False,
        "domains": ["goldend", "JuniorLand", "JuniorSea"],
    },
}


def fieldcore_trigram_vector(text: str, dim: int = 32) -> List[float]:
    """Deterministic blake2b byte-trigram fieldcore projection matching sibling gaia_receipt modules."""
    buckets = [0.0] * dim
    data = (text or "").encode("utf-8", errors="ignore")
    if not data:
        return buckets
    padded = b"  " + data + b"  "
    mask = dim - 1
    for i in range(len(padded) - 2):
        h = hashlib.blake2b(padded[i : i + 3], digest_size=4).digest()
        buckets[h[0] & mask] += 1.0 if (h[1] & 1) else -1.0
    return buckets


def sha256_unit_vector(text: str, dim: int = 32) -> List[float]:
    """Deterministic SHA-256 32-dim projection matching compact gaia_bridge modules."""
    h = hashlib.sha256(str(text).encode("utf-8")).digest()
    return [((h[i % len(h)] / 255.0) * 2.0 - 1.0) for i in range(dim)]


def verify_sibling_receipt(receipt: Dict[str, Any], family: str) -> Dict[str, Any]:
    """Verify a receipt from any of the three sibling goldend-osai-omega/1 close families."""
    if receipt.get("protocol") != PROTOCOL_ID:
        return {"ok": False, "reason": "protocol_mismatch"}
    if receipt.get("rate") != RATE:
        return {"ok": False, "reason": "rate_mismatch"}
    host = receipt.get("bind_host", receipt.get("bind", ""))
    try:
        assert_loopback_host(str(host))
    except ValueError as exc:
        return {"ok": False, "reason": str(exc)}

    prev = str(receipt.get("prev", GENESIS_CLOSE))
    note = str(receipt.get("note", ""))
    claimed = str(receipt.get("close", ""))

    if family == "stock_rate_close":
        pack_hex = str(receipt.get("pack_hex", ""))
        pack_bytes = bytes.fromhex(pack_hex) if pack_hex else b""
        expected = hashlib.sha256(
            prev.encode("utf-8") + pack_bytes + note.encode("utf-8") + RATE_BYTES
        ).hexdigest()[:16]
    elif family in ("fieldcore_i2s", "sha256_vec_i2s"):
        pack_hex = str(
            receipt.get("pack_hex")
            or (receipt.get("pack") or {}).get("i2s_hex", "")
        )
        pack_bytes = bytes.fromhex(pack_hex) if pack_hex else b""
        expected = canonical_close(prev, pack_bytes, note)
    else:
        return {"ok": False, "reason": f"unknown_family:{family}"}

    ok = len(claimed) == 16 and claimed == expected
    return {"ok": ok, "family": family, "expected": expected, "claimed": claimed}


def audit_loopback_cors_ast(source_code: str) -> Dict[str, Any]:
    """Stdlib AST invariant audit: reject wildcard CORS and non-loopback LOOPBACK_ORIGINS."""
    tree = ast.parse(source_code)
    violations: List[str] = []
    loopback_origins: Optional[List[str]] = None

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "add_middleware":
            for kw in node.keywords:
                if kw.arg in ("allow_origins", "allow_methods", "allow_headers"):
                    rendered = ast.unparse(kw.value)
                    if "*" in rendered:
                        violations.append(f"wildcard_cors:{kw.arg}")

    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "LOOPBACK_ORIGINS":
                    val = ast.literal_eval(node.value)
                    if isinstance(val, (list, tuple)):
                        loopback_origins = [str(x) for x in val]
                        for origin in loopback_origins:
                            if not origin.startswith(("http://127.0.0.1", "http://localhost")):
                                violations.append(f"non_loopback_origin:{origin}")

    return {
        "ok": len(violations) == 0,
        "violations": violations,
        "loopback_origins": loopback_origins,
    }


def run_muse_4b_sandbox_step(
    domain: str = "span",
    prompt: str = "juniorland touring meets juniorsea seacraft goldend 4b trit",
    ste_steps: int = 4,
    prev_close: str = GENESIS_CLOSE,
) -> Dict[str, Any]:
    """Run a deterministic micro-sandbox STE adaptation step targeting the 4B Muse profile.

    Executes entirely in user-space with zero external model pulls (`model_pull=False`).
    """
    if domain not in ("land", "sea", "span"):
        raise ValueError(f"unsupported_muse_domain:{domain}")

    corpus = [
        "juniorland touring kinematics stl euler dfm 48v 45w governor t67 kinship",
        "juniorsea seacraft hydrodynamics poseidon stellations atml koopman paper only",
        "goldend osai omega protocol 127.0.0.1 rate 0.05 i2s tq2 4b muse sandbox",
    ] * 4
    tok = GoldendBPETokenizer.train(corpus, vocab_size=288)
    cfg = ForwardConfig(vocab_size=tok.vocab_size, dim=32, n_layers=2, n_heads=4, n_kv_heads=2, ffn_dim=64)
    model = BitNetB158ForwardModel(cfg)
    seq = tok.encode(corpus[0 if domain == "land" else 1 if domain == "sea" else 2], add_bos=True, add_eos=True)
    loss_before, loss_after = model.ste_adapt(seq[:18], lr=0.4, steps=ste_steps)

    p_ids = tok.encode(prompt, add_bos=True)[:20]
    logits = model.forward_logits(p_ids)[-1]
    pk = winsor_p95_absmean_pack(logits[:32], mode="gaia")
    note = (
        f"receipt: muse_4b_sandbox domain={domain} target={MUSE_4B_PROFILE['name']} "
        f"loss={loss_before:.4f}->{loss_after:.4f} i2s={pk['i2s_hex']} rate={RATE}"
    )
    votes = evaluate_flagstaff_votes(
        note=note, prev=prev_close, pack=pk["i2s_hex"], wire="junior://osai/golden", job_kind="infer"
    )
    if not all(votes.values()):
        raise ValueError(f"flagstaff_veto:{votes}")

    close = canonical_close(prev_close, pk["i2s_hex"], note)
    return {
        "ok": True,
        "protocol": PROTOCOL_ID,
        "rate": RATE,
        "bind_host": BIND_HOST,
        "execution_plane": EXECUTION_PLANE,
        "sandbox_only": True,
        "domain": domain,
        "target_profile": dict(MUSE_4B_PROFILE),
        "sandbox_params": cfg.param_count(),
        "ste_loss_before": round(loss_before, 4),
        "ste_loss_after": round(loss_after, 4),
        "ste_improved": loss_after < loss_before,
        "i2s_hex": pk["i2s_hex"],
        "flags": dict(FLAGS),
        "votes_passed": sum(1 for v in votes.values() if v),
        "note": note,
        "close": close,
    }


class DomainSpanBridge:
    """Bridges JuniorLand (terrestrial/CAD/host) and JuniorSea (hydro/stellations/paper-quant)."""

    def __init__(self) -> None:
        self.slots = dict(SIBLING_SLOTS)

    def slots_for_kingdom(self, kingdom: str) -> List[str]:
        return sorted(name for name, meta in self.slots.items() if meta["kingdom"] == kingdom)

    def bridge_land_sea_span(
        self,
        land_tip: str,
        sea_tip: str,
        land_i2s_hex: str,
        sea_i2s_hex: str,
        note_tag: str = "shoreline_span",
    ) -> Dict[str, Any]:
        assert_loopback_host(BIND_HOST)
        if len(land_tip) != 16 or len(sea_tip) != 16:
            raise ValueError("land_tip and sea_tip must be 16-hex canonical closes")
        combined_pack = bytes.fromhex(land_i2s_hex) + bytes.fromhex(sea_i2s_hex)
        span_prev = canonical_close(land_tip, sea_tip, "land_sea_pair")
        note = (
            f"receipt: goldend_span {note_tag} land={land_tip} sea={sea_tip} "
            f"profile={MUSE_4B_PROFILE['name']} rate={RATE}"
        )
        votes = evaluate_flagstaff_votes(
            note=note, prev=span_prev, pack=combined_pack, wire="junior://osai/golden", job_kind="swarm"
        )
        if not all(votes.values()):
            raise ValueError(f"flagstaff_veto:{votes}")
        close = canonical_close(span_prev, combined_pack, note)
        return {
            "ok": True,
            "protocol": PROTOCOL_ID,
            "rate": RATE,
            "bind_host": BIND_HOST,
            "execution_plane": EXECUTION_PLANE,
            "flags": dict(FLAGS),
            "land_tip": land_tip,
            "sea_tip": sea_tip,
            "land_slots": self.slots_for_kingdom("Land"),
            "sea_slots": self.slots_for_kingdom("Sea"),
            "runtime_targets": sorted(RUNTIME_TARGET_MATRIX.keys()),
            "triple_seal": seal_triple_hash({"land": land_tip, "sea": sea_tip, "close": close}),
            "note": note,
            "close": close,
        }


def selftest() -> Dict[str, Any]:
    s_land = run_muse_4b_sandbox_step(domain="land", ste_steps=4)
    s_sea = run_muse_4b_sandbox_step(domain="sea", ste_steps=4, prev_close=s_land["close"])
    assert s_land["ok"] and s_land["ste_improved"] and s_sea["ok"] and s_sea["ste_improved"]
    bridge = DomainSpanBridge()
    span = bridge.bridge_land_sea_span(
        land_tip=s_land["close"],
        sea_tip=s_sea["close"],
        land_i2s_hex=s_land["i2s_hex"],
        sea_i2s_hex=s_sea["i2s_hex"],
    )
    assert span["ok"] and len(span["close"]) == 16
    assert len(span["land_slots"]) == 3 and len(span["sea_slots"]) == 6
    return {
        "ok": True,
        "selftest": "PASS",
        "protocol": PROTOCOL_ID,
        "target_4b": MUSE_4B_PROFILE["name"],
        "land_close": s_land["close"],
        "sea_close": s_sea["close"],
        "span_close": span["close"],
    }


if __name__ == "__main__":
    print(json.dumps(selftest(), indent=2))
