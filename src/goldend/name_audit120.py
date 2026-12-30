# SPDX-License-Identifier: MIT
"""name_audit120 — model/name/patent-posture check against the
registry modules (full investigation in bench/NAME_AUDIT120
_STAGE.md and JuniorHome docs/audits/MODEL_NAME_AUDIT120.md).

Classes:
A) Cloud coinages (Junior* family, goldend, OSai, trit-pack,
   STARS, GEP, StoneField/FieldCore, rain-mesh, route key
   11*dot-9*ham, gate -320): no external conflict found.
   Patent posture: publicly disclosed in dated public
   commits — prior art against third parties, and the US
   12-month grace clock runs from first disclosure; most
   non-US systems are absolute-novelty. General information,
   not legal advice.
B) Published literature methods, implemented from papers,
   cited not claimed: Tanimoto, Page-Hinkley, Winsor,
   Hilbert, Freedman, Vietoris-Rips, BitNet b1.58 / BitLinear
   (Microsoft Research), LeJEPA / SIGReg (2025 papers), JEPA.
   Largest surface: BitNet name in ~579 files, descriptive.
C) External product/model names used as live labels —
   the exposure class:
   - ECOSYSTEM_LLM_PORTALS.md (live main): JuniorPortal-K3
     (Moonshot Kimi K3) claims a 2.8T MoE re-architecture in
     JuniorLLM adaptations/kimi_k3/; JuniorGemma-4 claims a
     committed BitNet+MLX skeleton in adaptations/gemma4/.
     JuniorLLM overlay is absent (slot=None) — neither
     adaptation is verifiable in-tree. The doc also calls
     Gemma "Apache 2.0"; Gemma ships under the Gemma Terms
     of Use, not Apache — license line is wrong.
   - local_software_factory routing names model gemma4:12b
     for tiers that run on local defaults (model_pull=false;
     nothing pulls it).
   - Themis / Olympus persona names in the swarm/brain
     layer (themis-mce-gate review portal): persona class,
     same pattern as the pulled Fable name.
D) Format/runtime names, descriptive and accurate: GGUF,
   TQ2_0 (llama.cpp), MLX (genuine M4 runtime). Note I2_S
   (his trit packing label) sits one underscore from I2S,
   the Inter-IC Sound bus standard — confusion risk only.

Clean: Grok mentions are commit attribution (factual);
DeepSeek appears only as the gated Track B teacher label;
the deck board already carries a third-party patent note
(inMusic MPCe) — awareness practiced in-tree.
"""
from __future__ import annotations

CLASSES = {
    "A_own_coinages": ["Junior*", "goldend", "OSai", "trit-pack", "STARS",
                       "GEP", "StoneField", "FieldCore", "rain-mesh"],
    "B_literature": ["Tanimoto", "Page-Hinkley", "Winsor", "BitNet b1.58",
                     "BitLinear", "LeJEPA", "SIGReg", "JEPA"],
    "C_external_labels": ["JuniorPortal-K3 (Kimi)", "JuniorGemma-4 (Gemma)",
                          "gemma4:12b routing label", "Themis/Olympus personas"],
    "D_formats": ["GGUF", "TQ2_0", "MLX"],
}

PATENT_REFS120 = [
    ("US12824275B1", "ternary MAC bit-plane circuit (2026)", "counsel_review"),
    ("WO2025235540A1", "GSI single-cycle popcount matmul", "counsel_review"),
    ("US11263518B2", "IBM bi-scale histogram quantization", "differentiated_verified"),
    ("US11403530B1", "Amazon/Perceive ternary inference circuits", "low_hardware"),
    ("US12632219B2", "MatX low-precision AI processor ICs", "low_hardware"),
    ("US20250348732A1", "trained-mask KV-cache compression", "counsel_review"),
    ("WO2026035335A1", "per-layer KV sizing by input", "watch_pending"),
    ("US9135194B2", "IBM bit-vector Jaccard (EXPIRED)", "prior_art"),
    ("WO2016082081A1", "balanced ternary base-243 encoding", "prior_art"),
    ("US20190340499A1", "ternary modes + STE", "prior_art"),
]

def name_audit120_status(prev="7d3188c2d017928f"):
    return {"slice": "name_audit120", "prev_pack_close": prev,
            "classes": {k: len(v) for k, v in CLASSES.items()},
            "patent_refs120": PATENT_REFS120,
            "open_items": ["portals doc claims vs absent JuniorLLM overlay",
                           "Gemma license line (Terms, not Apache)",
                           "Themis/Olympus persona naming (Cloud call)",
                           "third-party patent landscape addendum 2026-12-30: US12824275B1/WO2025235540A1/US11403530B1 bit-plane hardware vs software retrieval differentiation; US11263518B2 IBM bi-scale histogram vs junior_absmean single-cap single-scale VERIFIED in core; US12632219B2 MatX ICs"]}
