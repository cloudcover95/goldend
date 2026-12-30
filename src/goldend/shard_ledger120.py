# SPDX-License-Identifier: MIT
"""shard_ledger120 — training-data shard ledger, goldend protocol.

Born from the WikiText shard1 loss: shard0 was uploaded to Drive
twice (identical bytes) while shard1 never landed, and nothing in
the pipeline noticed for days. This module makes shard loss
structurally visible:

- Every training shard is registered in an append-only JSONL
  ledger with a goldend close chain (prev_close -> close over
  sha256 of the canonical record), same shape as the quant brain
  execution ledgers.
- A shard record carries: dataset, shard_id, rows, bytes,
  sha256, source (local path or drive file id), and role
  (canonical / duplicate / candidate).
- audit_shards() compares the ledger against the EXPECTED shard
  set for a dataset and reports: missing (expected, absent),
  duplicates (same sha256 under 2+ shard ids or sources),
  unregistered (files present but not ledgered, when a listing
  is supplied), and chain_ok.
- Rule: a dataset is TRAINABLE only when audit reports no
  missing and chain_ok. Partial corpora stay labelled partial;
  the ledger never silently papers over a missing shard.

Stdlib only. JUNIOR_SVD=0. train flag untouched (registration is
bookkeeping, not training).
"""
from __future__ import annotations
import hashlib, json, os

GENESIS = ""

def _close(prev, record):
    body = {k: v for k, v in record.items() if k != "close"}
    return hashlib.sha256(
        (prev + json.dumps(body, sort_keys=True)).encode()).hexdigest()

def shard_record(dataset, shard_id, rows, nbytes, sha256, source,
                 role="canonical"):
    return {"dataset": dataset, "shard_id": shard_id, "rows": rows,
            "bytes": nbytes, "sha256": sha256, "source": source,
            "role": role}

def append_shard(ledger_path, record):
    prev = GENESIS
    if os.path.exists(ledger_path):
        for line in open(ledger_path):
            if line.strip():
                prev = json.loads(line)["close"]
    rec = dict(record); rec["prev_close"] = prev
    rec["close"] = _close(prev, rec)
    with open(ledger_path, "a") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")
    return rec

def verify_chain(ledger_path):
    prev, n = GENESIS, 0
    if not os.path.exists(ledger_path):
        return {"rows": 0, "ok": True}
    for line in open(ledger_path):
        if not line.strip():
            continue
        row = json.loads(line)
        if row["prev_close"] != prev or _close(prev, row) != row["close"]:
            return {"rows": n, "ok": False}
        prev, n = row["close"], n + 1
    return {"rows": n, "ok": True}

def audit_shards(ledger_path, dataset, expected_ids, present=None):
    """present: optional {shard_id: sha256} from a live listing
    (Drive or local) to catch unledgered/mismatched files."""
    rows = []
    if os.path.exists(ledger_path):
        rows = [json.loads(l) for l in open(ledger_path) if l.strip()]
    mine = [r for r in rows if r["dataset"] == dataset
            and r["role"] == "canonical"]
    have = {r["shard_id"] for r in mine}
    missing = [s for s in expected_ids if s not in have]
    by_hash = {}
    for r in rows:
        if r["dataset"] == dataset:
            by_hash.setdefault(r["sha256"], []).append(
                (r["shard_id"], r["source"]))
    duplicates = {h: v for h, v in by_hash.items() if len(v) > 1}
    unregistered, mismatched = [], []
    if present:
        ledgered = {r["shard_id"]: r["sha256"] for r in mine}
        for sid, h in present.items():
            if sid not in ledgered:
                unregistered.append(sid)
            elif ledgered[sid] != h:
                mismatched.append(sid)
    chain = verify_chain(ledger_path)
    return {"dataset": dataset, "expected": list(expected_ids),
            "have": sorted(have), "missing": missing,
            "duplicates": duplicates, "unregistered": unregistered,
            "mismatched": mismatched, "chain_ok": chain["ok"],
            "trainable": not missing and chain["ok"] and not mismatched}

def shard_ledger120_status(prev="7d3188c2d017928f"):
    return {"slice": "shard_ledger120", "prev_pack_close": prev,
            "wikitext_known_state": {
                "shard0": "present twice in Drive (duplicate, same bytes)",
                "shard1": "MISSING — audit flags it, trainable=false"},
            "flags": {"train": False, "fetch": False}}
