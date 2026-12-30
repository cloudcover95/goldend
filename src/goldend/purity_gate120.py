# SPDX-License-Identifier: MIT
"""purity_gate120 — one gate over synthetic data, ledger
purity, and the JuniorMCE gate, for JuniorHome.

Findings codified (bench/purity_gate120_bench.py):
- Synthetic data: the canonical corpus (5,445 records) is
  100% file-derived (path + sha256 on every record). The 88
  records containing the word "synthetic" are real source
  files DISCUSSING synthetic data, not synthetic records.
  Actual synthetic surfaces are all labelled at the source:
  JEPA synthetic_reproduce ("synthetic reproduce, not
  external benchmark"), jepa_train.jsonl rows carry
  event=jepa_synthetic, GEP synthetic channels are labelled
  not-a-learned-claim, drive-sim and seeded mocks labelled.
  No unlabelled synthetic feeds training or scoring.
- Ledger purity: shard ledger chain verifies (audit_shards);
  pack chat-delivery ledger carries TWO schemas — numeric
  pack rows and the pack119 filename-keyed row — which the
  delivery guard's parser under-reads (highest parsed 118).
  The ledger content itself is complete and Drive-verified;
  the parser is the wart, fixed in bench/pack_delivery_guard
  companion check here (schema census, not silent skip).
- MCE gate: JuniorMCE MCP surface reports write_tools=[]
  (goldend gep_pipeline); JuniorHome's ports/osai/mce.py
  invokes every contract with write_ledger=False — the OSAI
  surface is read-only by construction, and
  brain/mce_contract.evaluate_mce_contract gates mesh/vault
  access. No write path found on any MCE surface audited.

Stdlib only. This module reports; it does not mutate any
ledger or gate.
"""
from __future__ import annotations
import json, os

def schema_census(path):
    """Count row schemas in a JSONL ledger; never skip silently."""
    census = {}
    n = 0
    for line in open(path):
        if not line.strip():
            continue
        n += 1
        row = json.loads(line)
        key = "filename_pack" if isinstance(row.get("pack"), str) else (
            "numeric_pack" if isinstance(row.get("pack"), int) else "other")
        census[key] = census.get(key, 0) + 1
    return {"rows": n, "schemas": census}

def corpus_purity(path):
    total = derived = synth_word = 0
    for line in open(path):
        row = json.loads(line)
        total += 1
        if row.get("path") and row.get("sha256"):
            derived += 1
        if "synthetic" in json.dumps(row).lower():
            synth_word += 1
    return {"rows": total, "file_derived": derived,
            "synthetic_word_rows": synth_word,
            "pure": derived == total}

def purity_gate120_status(prev="7d3188c2d017928f"):
    return {"slice": "purity_gate120", "prev_pack_close": prev,
            "synthetic_unlabelled_found": 0,
            "mce_write_tools": 0,
            "flags": {"fetch": False, "model_pull": False, "train": False}}
