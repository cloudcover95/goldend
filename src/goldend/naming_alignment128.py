# SPDX-License-Identifier: MIT
"""Stage128: canonical naming registry — Chronos / Land vs Sea.

Cloud directive 2026-12-30: "align to chronos/cronus and land
vs sea", codified from bench/NAMING_ALIGNMENT128.md (locked
contracts across the Matrix Mesh blueprint, NAMING.md, and
brain/gaia_bus.py). Commit codified alignment to the JuniorHome
ecosystem under best-fit authorization.

Locked contracts:
  - Protocol goldend-osai-omega/1, loopback 127.0.0.1, rate
    0.05, junior_absmean frozen, never renamed. Allowed schema
    URIs and canonical goldend runtime symbols registered by
    reference (JuniorHome-side names, not invented here).
  - Chronos canonical (Land kingdom) — not Cronus, not
    Chronus. Chronus is a superseded alias: history is record,
    new surfaces use Chronos, alias resolution labels the
    supersession, never silently rewrites sealed records.
  - 22-ledger Gaia Bus partition: Land 9 / Sea 6 / LandxSea
    bridge 7. Ledger naming, not registry governance; the two
    are never conflated (JuniorLand26/JuniorSea27/goldend28
    pin:live unchanged, composite slot=None probe-only).
  - JuniorMCE = Mesh x Compute x Envelope, seven strands,
    always strand-qualified; bare "MCE" refused; only
    portal.core writes.
  - Tri-pack casing split: Temporal kebab-case, Activepieces
    piece:<kebab>, flows/node IDs/MCP tools snake_case, no
    dots.
  - Flagstaff 6-vote AND across os/vault/notes/media/cad/
    stock, fail-closed. Vote keys lowercase v1_-v6_ canonical
    for emitter/receipt surfaces; uppercase V1_-V6_ gate keys
    legacy read-compat — verifiers accept both casings on
    read, emitters write lowercase only.
  - close_256 full 64-hex authoritative chain seal; close
    16-hex display alias only, never chain identity; trit256
    non-cryptographic dual-tag candidate alongside sha256.
  - Normalized deterministic close shape (core_rigidity128):
    close + close_256 + audit_date + evidence label; no
    float, no wall-clock in any seal. train=false hard.
"""
from __future__ import annotations

import hashlib
import json
import re

from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from .core_rigidity128 import CLOSE_SHAPE, EVIDENCE_LABELS, seal_record

PROTOCOL_ID = "goldend-osai-omega/1"
REGISTRY_TAG = "proto:goldend-osai-omega-1"
SCHEMA_URIS = ("junior://osai/gaia.system",
               "junior://osai/golden",
               "junior://omega/job")
RUNTIME_SYMBOLS = ("GoldendTritBody", "GoldendTritAABB",
                   "goldend_trit_step", "libgoldend_trit_step.so",
                   "GoldendSimKernel", "GoldendComputeBus",
                   "handle_goldend_sim_mcp",
                   "goldend_parity_gate.jsonl")

# Chronos canonical; superseded aliases resolve with label.
CANONICAL_NAMES = {"Chronos": "Land"}
SUPERSEDED_ALIASES = {
    "Chronus": {"canonical": "Chronos",
                "status": "superseded_alias",
                "note": "Themis->Chronus rename 2026-12-30; "
                        "Cloud called Chronos same day; prior "
                        "commits/docs keep Chronus as record"},
    "Cronus": {"canonical": "Chronos",
               "status": "never_canonical",
               "note": "misspelling; 0 hits Phoenix-side audit"},
}

# 22-ledger Gaia Bus partition: kingdom/bridge names + ledgers.
PARTITION = {
    "Land": {
        "count": 9,
        "names": ("Chronos", "Chronos+Gaia", "Gaia", "Mnemosyne",
                  "Themis", "Hephaestus", "Envelope"),
        "ledgers": {
            "brain_activity_ledger.jsonl": ("Land/Chronos", "notes"),
            "osai_boot_ledger.jsonl": ("Land/Chronos+Gaia", "os"),
        },
    },
    "Sea": {
        "count": 6,
        "names": ("Poseidon", "Poseidon+Omega", "Pontus",
                  "Prometheus", "Hermes"),
        "ledgers": {
            "web3node_gravity_ledger.jsonl": ("Sea/Poseidon", None),
            "juniorstock_paper_gate_ledger.jsonl": ("Sea", "stock"),
            "stellation_sandbox_ledger.jsonl": ("Sea", None),
            "model_router_ledger.jsonl": ("Sea", None),
            "hermes_ipc_ledger.jsonl": ("Sea/Hermes", None),
        },
    },
    "LandxSea": {
        "count": 7,
        "names": ("Olympus", "Autonomy", "Pipelines", "MCE",
                  "W3N-MCE", "Temporal", "Activepieces"),
        "ledgers": {
            "mce_gate_ledger.jsonl": ("LandxSea/MCE", None),
            "web3node_mce_ledger.jsonl": ("LandxSea/W3N-MCE", None),
            "temporal_durable_ledger.jsonl": ("LandxSea/Temporal", None),
            "activepieces_flows_ledger.jsonl":
                ("LandxSea/Activepieces", None),
        },
    },
}

MCE_EXPANSION = "Mesh x Compute x Envelope"
MCE_STRANDS = 7
MCE_SOLE_WRITER = "portal.core"

PLANES = ("os", "vault", "notes", "media", "cad", "stock")
# Emitter/receipt vote keys, lowercase canonical (goldend core).
VOTE_KEYS = ("v1_protocol_id", "v2_rate_005",
             "v3_safety_flags_locked", "v4_loopback_127_only",
             "v5_pack_bytes_valid", "v6_structured_note")
# Gate-side legacy keys, read-compat only.
LEGACY_GATE_VOTE_KEYS = ("V1_loopback_policy", "V2_trit_pack_parity",
                         "V3_gravity_bound", "V4_cavity_clearance",
                         "V5_tip_continuity",
                         "V6_compliance_paper_gate")

_KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
_SNAKE = re.compile(r"^[a-z0-9]+(_[a-z0-9]+)*$")
_VOTE = re.compile(r"^([vV])([1-6])_(.+)$")


def resolve_name(name):
    """Resolve a kingdom name to canonical form with label."""
    if name in CANONICAL_NAMES:
        return {"input": name, "canonical": name,
                "status": "canonical",
                "kingdom": CANONICAL_NAMES[name]}
    if name in SUPERSEDED_ALIASES:
        a = SUPERSEDED_ALIASES[name]
        return {"input": name, "canonical": a["canonical"],
                "status": a["status"], "note": a["note"],
                "kingdom": CANONICAL_NAMES[a["canonical"]]}
    for part, spec in PARTITION.items():
        if name in spec["names"]:
            return {"input": name, "canonical": name,
                    "status": "canonical", "kingdom": part}
    return {"input": name, "canonical": None,
            "status": "unknown", "kingdom": None}


def partition_of(name):
    """Land / Sea / LandxSea for a kingdom or ledger name."""
    r = resolve_name(name)
    if r["kingdom"]:
        return r["kingdom"]
    for part, spec in PARTITION.items():
        if name in spec["ledgers"]:
            return part
    return None


def check_strand_qualified(ref):
    """Bare MCE refused; strand-qualified refs pass."""
    if not isinstance(ref, str) or not ref:
        return {"ok": False, "reason": "empty_ref"}
    if ref.strip().upper() == "MCE":
        return {"ok": False, "reason": "bare_mce_refused",
                "expansion": MCE_EXPANSION, "strands": MCE_STRANDS}
    return {"ok": True, "ref": ref}


def validate_casing(kind, name):
    """Tri-pack casing split validators. No dots anywhere."""
    if not isinstance(name, str) or not name or "." in name:
        return {"ok": False, "kind": kind, "name": name,
                "reason": "empty_or_dotted"}
    if kind == "temporal":
        ok = bool(_KEBAB.match(name))
    elif kind == "activepieces":
        ok = name.startswith("piece:") and \
            bool(_KEBAB.match(name[len("piece:"):]))
    elif kind in ("flow", "node", "mcp_tool"):
        ok = bool(_SNAKE.match(name)) or \
            bool(re.match(r"^[0-9][a-z0-9]*(_[a-z0-9]+)+$", name))
    else:
        return {"ok": False, "kind": kind, "name": name,
                "reason": "unknown_kind"}
    return {"ok": ok, "kind": kind, "name": name,
            "reason": None if ok else "casing_violation"}


def normalize_vote_key(key):
    """Lowercase canonical; uppercase legacy read-compat."""
    m = _VOTE.match(key) if isinstance(key, str) else None
    if not m:
        return {"ok": False, "input": key, "reason": "not_vote_key"}
    canonical = "v%s_%s" % (m.group(2), m.group(3))
    return {"ok": True, "input": key, "canonical": canonical,
            "legacy_read": m.group(1) == "V",
            "emit": canonical}


def flagstaff_shape(votes):
    """Flagstaff 6-vote AND shape across the six planes.

    Accepts either vote-key casing on read; emits lowercase.
    Fail-closed: anything but six explicit 1 votes fails.
    """
    if not isinstance(votes, dict):
        return {"ok": False, "reason": "votes_not_dict",
                "planes": list(PLANES)}
    normalized = {}
    for k, v in votes.items():
        n = normalize_vote_key(k)
        if n["ok"]:
            normalized[n["canonical"]] = v
    missing = [k for k in VOTE_KEYS if k not in normalized]
    passed = not missing and all(
        normalized[k] == 1 for k in VOTE_KEYS)
    return {"ok": passed, "planes": list(PLANES),
            "vote_keys": list(VOTE_KEYS),
            "missing": missing,
            "votes": {k: normalized.get(k) for k in VOTE_KEYS},
            "fail_closed": True}


def seal_alignment(prev_close_256, audit_date="2026-12-30",
                   evidence="measured-here"):
    """Seal the registry state in normalized close shape."""
    if evidence not in EVIDENCE_LABELS:
        raise ValueError(f"evidence label {evidence!r} "
                         "not in registry")
    body = {
        "audit_date": audit_date,
        "evidence": evidence,
        "module": "naming_alignment128",
        "protocol": PROTOCOL_ID,
        "chronos": "canonical_land",
        "chronus": "superseded_alias",
        "partition_counts": {k: v["count"]
                             for k, v in PARTITION.items()},
        "partition_total": sum(v["count"]
                               for v in PARTITION.values()),
        "mce_strands": MCE_STRANDS,
        "vote_keys_canonical": "lowercase",
        "train": False,
    }
    return seal_record(body, prev_close_256), body


def inference(prev="0" * 16):
    total = sum(v["count"] for v in PARTITION.values())
    note = (f"naming alignment128 chronos canonical land "
            f"partition {total} strands {MCE_STRANDS} "
            f"vote lowercase bare_mce refused")
    r = gaia_receipt(note, prev,
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "partition_total": total,
            "chronos": resolve_name("Chronos"),
            "chronus": resolve_name("Chronus"),
            "receipt": r, "close": r["close"]}


def status():
    return {"module": "naming_alignment128",
            "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "protocol_id": PROTOCOL_ID,
            "schema_uris": list(SCHEMA_URIS),
            "partition": {k: v["count"]
                          for k, v in PARTITION.items()},
            "mce_expansion": MCE_EXPANSION,
            "mce_strands": MCE_STRANDS,
            "vote_keys": list(VOTE_KEYS),
            "close_shape": list(CLOSE_SHAPE),
            "read_only": True, "write_tools": []}
