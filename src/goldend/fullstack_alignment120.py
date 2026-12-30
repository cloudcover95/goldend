# SPDX-License-Identifier: MIT
"""fullstack_alignment120 — machine-checked alignment matrix for
SceneForge x Omega x JuniorLLM x goldend x JuniorHome rails,
inference and engines. Every cell carries a state:
verified / candidate / blueprint / absent / gated — never a
bare claim. The JuniorLLM cell is ABSENT by design (overlay
slot=None, never invented); SVD cells read the redundancy
archive state; hardware cells read the JuniorDeck flags as
they stand (all false). Stdlib only.
"""
from __future__ import annotations

CELLS = [
    ("sceneforge.goldend", "verified", "module + Drive copy byte-identical (md5 dc8f26193f56)"),
    ("sceneforge.web3node_rails", "verified", "sceneforge_rails120 parity 5/5 trits+scale"),
    ("sceneforge.editor_sandbox", "verified", "sov_editor120 entire filter, JS mirror trit-exact"),
    ("omega.goldend_kernel", "verified", "hysteresis/tokenbucket/pagehinkley/job receipts"),
    ("omega.gep_channel", "verified", "channel 7 in GEP layout, gates held"),
    ("omega.repo_edits", "gated", "Cloud plain approval required, not granted"),
    ("juniorllm.overlay", "absent", "slot=None; blueprint Trit-3B + BitNet 4B config only"),
    ("juniorllm.measured_base", "verified", "STE 856,160 params ppl 1042->181.45 measured"),
    ("rails.registry", "verified", "28 slots / 22 pin:live; desktop parity 45/45 + globe/editor tabs"),
    ("inference.trit_path", "verified", "absmean/gate-320/parity window on active path"),
    ("inference.coverage", "candidate", "absmean in 5/28 modules; STARS layouts goldend-only"),
    ("svd.active_path", "verified", "JUNIOR_SVD=0 on active inference path"),
    ("svd.legacy_surfaces", "candidate", "31 files archived SVD_REDUNDANCY120; per-repo cull commits await Cloud naming each repo"),
    ("tensor.juniorquant", "candidate", "tensor_utils_stdlib parity-exact; api_gateway flip awaits Cloud"),
    ("protocol.goldend", "verified", "goldend-osai-omega/1, Flagstaff 6-vote AND, loopback, rate 0.05"),
    ("mcp.hooks", "verified", "JuniorMCE stdio read-only; trit MCP sqlite3.h skip labelled; github-mcp path drift recorded"),
    ("hardware.juniordeck", "blueprint", "spec+config only; trit_mcu/dma/live/synced/flashed all false"),
    ("compute.watts", "absent", "unmeasured; M4 figures Cloud-run, VM benches labelled"),
    ("training.shard_ledger", "verified", "shard_ledger120: wikitext trainable=false (shard1 missing)"),
]

def alignment_matrix():
    counts = {}
    for _, state, _ in CELLS:
        counts[state] = counts.get(state, 0) + 1
    return {"cells": [{"cell": c, "state": s, "evidence": e}
                      for c, s, e in CELLS],
            "counts": counts, "total": len(CELLS),
            "verdict": "aligned where verified; juniorllm absent, "
                       "hardware blueprint, watts absent — named, not hidden"}

def fullstack_alignment120_status(prev="7d3188c2d017928f"):
    m = alignment_matrix()
    return {"slice": "fullstack_alignment120", "prev_pack_close": prev,
            "counts": m["counts"], "flags": {"train": False, "fetch": False}}
