# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Core wire contracts, Flagstaff 6-vote AND gate, and SHA-256 close chains for `goldend`."""
from __future__ import annotations

import datetime
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

PROTOCOL_ID = "goldend-osai-omega/1"
RATE = 0.05
BIND_HOST = "127.0.0.1"
GENESIS_CLOSE = "0" * 16
LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})

SCHEMAS: Dict[str, Tuple[str, ...]] = {
    "junior://osai/gaia.system": ("system", "receipt", "heartbeat", "audit"),
    "junior://osai/golden": ("golden", "sim", "swarm", "infer"),
    "junior://omega/job": ("dash-viewport", "gaia-spine", "terrain-obj", "agi-capsule"),
}

FLAGS: Dict[str, bool] = {
    "mint": False,
    "socket": False,
    "fetch": False,
    "layer_one": False,
    "model_pull": False,
    "ue5_launch": False,
    "ml_kem": False,
    "train": False,
}


def assert_loopback_host(host: str) -> str:
    h = (host or "").strip().lower()
    if h not in LOOPBACK_HOSTS:
        raise ValueError(f"goldend_loopback_veto: non-loopback host rejected: {host!r}")
    return h


def canonical_close(prev: str, pack: Union[bytes, bytearray, str], note: str) -> str:
    """Compute canonical 16-hex receipt close = sha256(prev || pack || text)[:16]."""
    h = hashlib.sha256()
    h.update(prev.encode("utf-8"))
    if isinstance(pack, (bytes, bytearray)):
        h.update(bytes(pack))
    else:
        h.update(str(pack).encode("utf-8"))
    h.update(note.encode("utf-8"))
    return h.hexdigest()[:16]


def seal_triple_hash(payload: Union[Dict[str, Any], bytes, str]) -> Dict[str, Any]:
    """Stdlib triple cryptographic seal (`sha256`, `sha3_256`, `blake2b`, `ml_kem=False`)."""
    if isinstance(payload, (bytes, bytearray)):
        raw = bytes(payload)
    elif isinstance(payload, str):
        raw = payload.encode("utf-8")
    else:
        raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {
        "ml_kem": False,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "sha3_256": hashlib.sha3_256(raw).hexdigest(),
        "blake2b": hashlib.blake2b(raw, digest_size=32).hexdigest(),
    }


def validate_wire_schema(wire: str, job_kind: Optional[str] = None) -> bool:
    if wire not in SCHEMAS:
        return False
    if wire == "junior://omega/job":
        return job_kind in SCHEMAS[wire]
    if job_kind is not None:
        return job_kind in SCHEMAS[wire]
    return True


def evaluate_flagstaff_votes(
    note: str,
    prev: str,
    pack: Union[bytes, bytearray, str],
    wire: str = "junior://osai/gaia.system",
    job_kind: Optional[str] = None,
    invariants: Optional[Dict[str, Any]] = None,
) -> Dict[str, bool]:
    """Derived 6-vote Flagstaff AND gate — never hardcoded to True."""
    inv: Dict[str, Any] = {
        "protocol": PROTOCOL_ID,
        "rate": RATE,
        "bind": BIND_HOST,
        **FLAGS,
    }
    if invariants:
        inv.update(invariants)
    pack_ok = isinstance(pack, (bytes, bytearray)) or (
        isinstance(pack, str) and len(pack) % 2 == 0 and all(c in "0123456789abcdefABCDEF" for c in pack)
    )
    return {
        "v1_protocol_and_schema": inv.get("protocol") == PROTOCOL_ID and validate_wire_schema(wire, job_kind),
        "v2_rate_005": abs(float(inv.get("rate", 0.0)) - RATE) < 1e-9,
        "v3_safety_flags_locked": all(
            inv.get(k) is False
            for k in ("mint", "socket", "fetch", "layer_one", "model_pull", "ue5_launch", "ml_kem", "train")
        ),
        "v4_loopback_127_only": str(inv.get("bind", "")).strip().lower() in LOOPBACK_HOSTS,
        "v5_pack_valid": bool(pack_ok),
        "v6_structured_note_and_prev": bool(note and len(note.strip()) >= 12 and prev and len(prev.strip()) >= 7),
    }


class ReceiptChain:
    """Append-only prev->close chained receipt ledger with tamper detection & JSONL export."""

    def __init__(
        self,
        domain: str = "goldend",
        runtime: str = "os",
        wire: str = "junior://osai/gaia.system",
        genesis: str = GENESIS_CLOSE,
    ) -> None:
        self.domain = domain
        self.runtime = runtime
        self.wire = wire
        self.genesis = genesis
        self.prev = genesis
        self.entries: List[Dict[str, Any]] = []

    @property
    def tip(self) -> str:
        return self.prev

    def emit(
        self,
        action: str,
        payload: Dict[str, Any],
        i2s_hex: str = "",
        job_kind: Optional[str] = None,
        invariants: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        seq = len(self.entries)
        note = (
            f"receipt: {self.domain}.{action} seq={seq} "
            + json.dumps(payload, sort_keys=True, separators=(",", ":"))
        )
        votes = evaluate_flagstaff_votes(
            note=note,
            prev=self.prev,
            pack=i2s_hex,
            wire=self.wire,
            job_kind=job_kind,
            invariants=invariants,
        )
        if not all(votes.values()):
            raise ValueError(f"flagstaff_veto: {votes}")
        close = canonical_close(self.prev, i2s_hex, note)
        row: Dict[str, Any] = {
            "protocol": PROTOCOL_ID,
            "wire": self.wire,
            "job_kind": job_kind,
            "domain": self.domain,
            "runtime": self.runtime,
            "seq": seq,
            "action": action,
            "ts_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "rate": RATE,
            "bind": BIND_HOST,
            "flags": dict(FLAGS),
            "prev": self.prev,
            "i2s_hex": i2s_hex,
            "payload": payload,
            "note": note,
            "votes_passed": sum(1 for v in votes.values() if v),
            "close": close,
        }
        row["seal"] = seal_triple_hash({k: v for k, v in row.items() if k != "ts_utc"})
        self.entries.append(row)
        self.prev = close
        return row

    def verify(self) -> bool:
        cur = self.genesis
        for idx, e in enumerate(self.entries):
            expected_note = (
                f"receipt: {e['domain']}.{e['action']} seq={idx} "
                + json.dumps(e["payload"], sort_keys=True, separators=(",", ":"))
            )
            if e.get("prev") != cur or e.get("note") != expected_note:
                return False
            votes = evaluate_flagstaff_votes(
                note=expected_note,
                prev=cur,
                pack=e.get("i2s_hex", ""),
                wire=e.get("wire", self.wire),
                job_kind=e.get("job_kind"),
            )
            if not all(votes.values()):
                return False
            exp_close = canonical_close(cur, e.get("i2s_hex", ""), expected_note)
            if e.get("close") != exp_close:
                return False
            cur = exp_close
        return True

    def dump_jsonl(self, path: Path) -> int:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as fh:
            for e in self.entries:
                fh.write(json.dumps(e, sort_keys=True) + "\n")
        return len(self.entries)
