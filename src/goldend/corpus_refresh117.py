# SPDX-License-Identifier: MIT
"""Stage117 (unpackaged): registry28 corpus-refresh candidate codified.

Pack116 close 7c617788277c4253 guard v4 DRIVE_VERIFIED landed;
pack117 build only via pack-chain token, this lane stages only.
Measured bench bench/corpus_refresh117_bench.py close d572abab29c97f27
rc0, independently re-verified 2026-12-29: canonical corpus 5,445
records predates registry28 (repos/JuniorLand, repos/JuniorSea,
repos/goldend, goldend/ path records all 0; inventory.json 25
entries vs registry28). Delta candidate 469 records (2,580,711 B
source, 458,406 tokens_est chars/4, sha256 overlap vs canonical 0,
dupes skipped 5,640, blocked 7) fixes coverage: goldend159,
JuniorLand19, JuniorSea19. Merged 5,914 full same-domain@5 0.5144
(348 stride-17 queries) vs canonical hold 0.5209 re-verified exact
(321q): refresh dilutes retrieval -0.0065 while fixing registry28
coverage; majority share 0.342->0.3258. Curated cap256/domain
n=1,536 @5 0.3747 << full: curated=training diversity,
full=retrieval index, unchanged. Canonical corpus.jsonl NOT
overwritten, candidate NOT adopted, no silent re-baseline of the
0.5209 hold: adoption + inventory25->28 refresh are pack-chain/
Cloud decisions, strata-to-pin claims stay blocked until then.
Rejected-not-repaired: dilution is recorded, not tuned away.
Domain labels are 11*dot-9*ham scorer cross-consistency, not
ground truth. Goldend goldend-osai-omega/1 rate0.05 loopback
127.0.0.1 flags mint/socket/fetch/model_pull/ue5_launch/ml_kem
=false, registry28/22 pin:live Land26/Sea27/goldend28 composite
slot=None probe-only, GOPS wall base-243, JEPA SIGReg trit-only
no SVD, watts_measured=false x86. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "canonical_records": 5445,
    "canonical_new_surface_records": {"repos/JuniorLand": 0,
                                      "repos/JuniorSea": 0,
                                      "repos/goldend": 0, "goldend": 0},
    "inventory_json_entries": 25,
    "canonical_full_same_domain_at5": 0.5209,
    "canonical_queries_stride17": 321,
    "canonical_overwritten": False,
    "delta_records": 469, "delta_source_bytes": 2580711,
    "delta_tokens_est": 458406,
    "delta_domains": {"landsea_sim": 110, "kernel_engines": 103,
                      "brain_4b": 32, "web3node": 74,
                      "http_ui": 65, "ports_workflows": 85},
    "delta_new_surface_records": {"repos/JuniorLand": 19,
                                  "repos/JuniorSea": 19,
                                  "repos/goldend": 159, "goldend": 0},
    "delta_skipped": {"dupes_vs_canonical_or_delta": 5640,
                      "blocked": 7, "binary": 0, "oversize": 0,
                      "unreadable": 0},
    "delta_sha_overlap_vs_canonical": 0,
    "delta_file_bytes": 2117787,
    "delta_aggregate_sha256_16": "d94d6e39376db849",
    "merged_records": 5914,
    "merged_full_same_domain_at5": 0.5144,
    "merged_queries_stride17": 348,
    "merged_majority_share": 0.3258,
    "curated_cap256_n": 1536,
    "curated_same_domain_at5": 0.3747,
    "close": "d572abab29c97f27",
}


def merged_records():
    return MEASURED["canonical_records"] + MEASURED["delta_records"]


def retrieval_dilution():
    return round(MEASURED["merged_full_same_domain_at5"]
                 - MEASURED["canonical_full_same_domain_at5"], 4)


def coverage_gap_closed():
    """True iff delta supplies every registry28 surface canonical lacks
    (goldend/ top-level is sha-identical to repos/goldend, so 0 there
    is dedupe, not a miss)."""
    return all(MEASURED["delta_new_surface_records"][s] > 0
               for s in ("repos/JuniorLand", "repos/JuniorSea",
                         "repos/goldend"))


def verdict():
    return {"candidate_only": True, "adopted": False,
            "canonical_hold_0.5209_unchanged": True,
            "silent_rebaseline": False,
            "retrieval_dilution": retrieval_dilution(),
            "coverage_gap_closed_by_delta": coverage_gap_closed(),
            "curated_is_training_diversity_not_retrieval": True,
            "strata_to_pin_blocked_until_adoption_and_inventory28":
                True,
            "adoption_owner": "pack-chain/Cloud decision"}


def corpus_refresh117_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "stage": 117,
            "pack117": "stage_unpackaged",
            "domain": "corpus refresh registry28 delta469 merged5914 "
                      "at5 0.5144 vs hold0.5209 candidate not adopted",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"],
            "label": "local measured x86; pack build pack-chain token",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = corpus_refresh117_status()
    note = "corpus_refresh117 delta469 merged5914 at5-0.5144 hold0.5209"
    r = gaia_receipt(note, prev,
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
