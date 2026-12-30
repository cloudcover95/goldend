# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Agent x Equal-Swarm x AGI Decoupled Execution Bus & Zero-Drift SQLite WAL Replay.

Implements:
  1. `GoldendAgentEnvelope`: Inter-agent message frame carrying 2-bit `I2_S` intent,
     `T67` `16C1R` header-only kinship verification (*Never body. Never fetch.*),
     and Flagstaff 6-vote admission.
  2. `EqualSwarmRouter`: N-peer equal-weight consensus & domain router (Land / Sea / Bridge / AGI)
     using 2-bit plane `ham_pq` agreement without central leader bottlenecks.
  3. `DurableTritBus`: Decoupled in-RAM `I2_S` compute ring + batched SQLite WAL persistence
     with zero-drift deterministic crash-resume replay and LIFO saga compensation (`parquet=False`).
"""
from __future__ import annotations

import collections
import json
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Deque, Dict, List, Optional, Sequence

from .protocol import BIND_HOST, FLAGS, GENESIS_CLOSE, PROTOCOL_ID, RATE, canonical_close, evaluate_flagstaff_votes
from .trit_pack import ham_pq, text_to_field_vector, winsor_p95_absmean_pack


def verify_t67_header_only_kinship(
    hdr_hex: str,
    degree: int = 16,
    removal: int = 1,
    payload: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """T67 `16C1R` header-only kinship filter — rejects any frame carrying raw skill bodies or remote fetches."""
    clean = (hdr_hex or "").strip().lower()
    hdr_ok = len(clean) == 64 and all(c in "0123456789abcdef" for c in clean)
    body_present = bool(payload and any(k in payload for k in ("body", "skill_body", "raw_markdown", "remote_url")))
    ok = hdr_ok and not body_present and degree >= 1 and removal >= 0
    return {
        "ok": ok,
        "op": "sixteenth-cousins-once-removed" if (degree == 16 and removal == 1) else f"kinship-{degree}c{removal}r",
        "degree": degree,
        "removal": removal,
        "hdr_prefix": clean[:16],
        "body_included": body_present,
        "fetch": False,
        "bind": f"{BIND_HOST}:8765",
    }


@dataclass
class GoldendAgentEnvelope:
    sender_id: str
    domain: str
    intent_text: str
    kinship_hdr: str = "a" * 64
    prev_close: str = GENESIS_CLOSE

    def seal(self) -> Dict[str, Any]:
        kin = verify_t67_header_only_kinship(self.kinship_hdr, degree=16, removal=1)
        if not kin["ok"]:
            raise ValueError(f"kinship_header_veto: {kin}")
        pk = winsor_p95_absmean_pack(text_to_field_vector(f"{self.domain}|{self.sender_id}|{self.intent_text}", 32))
        note = (
            f"receipt: agent_envelope sender={self.sender_id} domain={self.domain} "
            f"i2s={pk['i2s_hex']} hdr={kin['hdr_prefix']} rate={RATE}"
        )
        votes = evaluate_flagstaff_votes(note=note, prev=self.prev_close, pack=pk["i2s_hex"], wire="junior://osai/golden", job_kind="swarm")
        if not all(votes.values()):
            raise ValueError(f"flagstaff_veto: {votes}")
        return {
            "protocol": PROTOCOL_ID,
            "sender_id": self.sender_id,
            "domain": self.domain,
            "pack": pk,
            "i2s_hex": pk["i2s_hex"],
            "kinship": kin,
            "votes_passed": 6,
            "prev": self.prev_close,
            "note": note,
            "close": canonical_close(self.prev_close, pk["i2s_hex"], note),
        }


class EqualSwarmRouter:
    """Equal-peer ternary consensus router (Olympus Land x Sea / 5-Subagent AGI Swarm)."""

    DEFAULT_PEERS = ("packer", "router", "land_hephaestus", "sea_poseidon", "chronus_critic")

    def __init__(self, peers: Sequence[str] = DEFAULT_PEERS) -> None:
        if len(peers) < 3:
            raise ValueError("EqualSwarmRouter requires >= 3 equal peers")
        self.peers = tuple(peers)

    def run_consensus_round(self, task_prompt: str, prev_close: str = GENESIS_CLOSE) -> Dict[str, Any]:
        t0 = time.perf_counter()
        envelopes: List[Dict[str, Any]] = []
        cur_prev = prev_close
        for peer in self.peers:
            dom = "land" if "land" in peer else ("sea" if "sea" in peer else "bridge")
            env = GoldendAgentEnvelope(
                sender_id=peer,
                domain=dom,
                intent_text=f"{task_prompt} [peer_ focus=canonical_goldend_consensus]",
                prev_close=cur_prev,
            ).seal()
            envelopes.append(env)
            cur_prev = env["close"]

        # Compute ternary majority vote per dimension across all equal peers
        dim = len(envelopes[0]["pack"]["trits"])
        consensus_vec: List[float] = []
        for d in range(dim):
            s = sum(int(e["pack"]["trits"][d]) for e in envelopes)
            consensus_vec.append(1.0 if s > 0 else (-1.0 if s < 0 else 0.0))
        consensus_pack = winsor_p95_absmean_pack(consensus_vec)
        mean_drift = sum(ham_pq(e["pack"], consensus_pack) for e in envelopes) / float(len(envelopes))
        note = (
            f"receipt: equal_swarm_consensus peers={len(self.peers)} "
            f"mean_ham_pq={mean_drift:.2f} i2s={consensus_pack['i2s_hex']} rate={RATE}"
        )
        close = canonical_close(cur_prev, consensus_pack["i2s_hex"], note)
        return {
            "ok": True,
            "protocol": PROTOCOL_ID,
            "peers": list(self.peers),
            "peer_count": len(self.peers),
            "consensus_i2s_hex": consensus_pack["i2s_hex"],
            "mean_peer_ham_pq": round(mean_drift, 3),
            "converged": mean_drift <= dim,
            "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 3),
            "peer_closes": [e["close"] for e in envelopes],
            "note": note,
            "close": close,
        }


class NonDeterministicReplayError(RuntimeError):
    """Raised when SQLite WAL replay detects tampered payload or non-zero ham_pq drift."""


@dataclass
class BusStep:
    name: str
    fn: Callable[[Dict[str, Any]], Dict[str, Any]]
    compensate_fn: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None


class DurableTritBus:
    """Decoupled in-RAM I2_S compute ring + SQLite WAL durable zero-drift replay bus."""

    def __init__(self, db_path: Path, ring_capacity: int = 256) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.ring: Deque[Dict[str, Any]] = collections.deque(maxlen=ring_capacity)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS bus_events (
                seq INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                step_name TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                i2s_hex TEXT NOT NULL,
                pos_mask INTEGER NOT NULL,
                neg_mask INTEGER NOT NULL,
                prev_close TEXT NOT NULL,
                close TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def submit_ring_frame(self, topic: str, signal: str, domain: str = "bridge") -> Dict[str, Any]:
        pk = winsor_p95_absmean_pack(text_to_field_vector(f"{domain}|{topic}|{signal}", 32))
        prev = self.ring[-1]["close"] if self.ring else GENESIS_CLOSE
        note = f"receipt: bus_ring domain={domain} topic={topic} i2s={pk['i2s_hex']} rate={RATE}"
        frame = {
            "topic": topic,
            "domain": domain,
            "payload": {"signal": signal},
            "pack": pk,
            "i2s_hex": pk["i2s_hex"],
            "prev": prev,
            "note": note,
            "close": canonical_close(prev, pk["i2s_hex"], note),
        }
        self.ring.append(frame)
        return frame

    def flush_ring_to_wal(self, run_id: str = "ring-batch") -> Dict[str, Any]:
        flushed = 0
        tip = GENESIS_CLOSE
        while self.ring:
            f = self.ring.popleft()
            pjson = json.dumps(f["payload"], sort_keys=True)
            self.conn.execute(
                "INSERT INTO bus_events (run_id, step_name, payload_json, i2s_hex, pos_mask, neg_mask, prev_close, close) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    run_id,
                    f["topic"],
                    pjson,
                    f["i2s_hex"],
                    int(f["pack"]["pos_mask"]),
                    int(f["pack"]["neg_mask"]),
                    f["prev"],
                    f["close"],
                ),
            )
            tip = f["close"]
            flushed += 1
        self.conn.commit()
        return {"ok": True, "parquet": False, "flushed": flushed, "tip_close": tip}

    def execute_durable_pipeline(self, run_id: str, steps: Sequence[BusStep], initial_ctx: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        rows = self.conn.execute(
            "SELECT * FROM bus_events WHERE run_id=? ORDER BY seq ASC",
            (run_id,),
        ).fetchall()
        completed = {str(r["step_name"]): r for r in rows}
        prev_close = str(rows[-1]["close"]) if rows else GENESIS_CLOSE
        ctx: Dict[str, Any] = {"input": dict(initial_ctx or {}), "results": {}}
        replayed: List[str] = []
        executed: List[str] = []
        done_specs: List[BusStep] = []
        compensated: List[str] = []
        drift_total = 0

        for sp in steps:
            if sp.name in completed:
                row = completed[sp.name]
                pjson = str(row["payload_json"])
                exp_pk = winsor_p95_absmean_pack(text_to_field_vector(f"{sp.name}|{pjson}", 32), prefer_native=False)
                drift = ham_pq({"pos_mask": int(row["pos_mask"]), "neg_mask": int(row["neg_mask"])}, exp_pk)
                exp_close = canonical_close(str(row["prev_close"]), str(row["i2s_hex"]), f"{sp.name}|{pjson}")
                if drift != 0 or str(row["close"]) != exp_close:
                    raise NonDeterministicReplayError(f"tamper_or_drift_detected:{sp.name}:drift={drift}")
                drift_total += drift
                ctx["results"][sp.name] = json.loads(pjson)
                replayed.append(sp.name)
                done_specs.append(sp)
                continue

            try:
                out = sp.fn(ctx)
            except Exception as exc:
                for prior in reversed(done_specs):
                    if prior.compensate_fn is not None:
                        prior.compensate_fn(ctx)
                        compensated.append(prior.name)
                return {
                    "ok": False,
                    "run_id": run_id,
                    "failed_step": sp.name,
                    "error": f"{type(exc).__name__}: {exc}",
                    "compensated_steps": compensated,
                    "replayed_steps": replayed,
                    "executed_steps": executed,
                }

            pjson = json.dumps(out, sort_keys=True)
            pk = winsor_p95_absmean_pack(text_to_field_vector(f"{sp.name}|{pjson}", 32), prefer_native=False)
            cl = canonical_close(prev_close, pk["i2s_hex"], f"{sp.name}|{pjson}")
            self.conn.execute(
                "INSERT INTO bus_events (run_id, step_name, payload_json, i2s_hex, pos_mask, neg_mask, prev_close, close) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (run_id, sp.name, pjson, pk["i2s_hex"], int(pk["pos_mask"]), int(pk["neg_mask"]), prev_close, cl),
            )
            self.conn.commit()
            prev_close = cl
            ctx["results"][sp.name] = out
            executed.append(sp.name)
            done_specs.append(sp)

        return {
            "ok": True,
            "protocol": PROTOCOL_ID,
            "flags": dict(FLAGS),
            "parquet": False,
            "run_id": run_id,
            "replayed_steps": replayed,
            "executed_steps": executed,
            "replay_ham_pq_drift": drift_total,
            "results": ctx["results"],
            "tip_close": prev_close,
        }
