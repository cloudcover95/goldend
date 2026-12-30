# SPDX-License-Identifier: MIT
"""Stage127 (unpackaged): registry28/22 parity vs live GitHub head.

Guard v4: pack120 landed; pack121 build stays with pack-chain lane
(single token), this slice stages unpackaged. NO email/commits/
pushes. Registry28/22 Land26/Sea27/goldend28, composite slot=None
probe-only, goldend rate0.05 loopback127 flags mint/socket/fetch/
model_pull/ue5_launch/ml_kem/train=false, GOPS wall base-243, JEPA
SIGReg trit-only no SVD, watts_measured=false x86.

Live read-only 2026-12-30 head fd063094 (2026-12-30T20:12:48Z,
Advance GGUF header probe seal churn) past stage125 head 23d6d8e7;
all five registry blobs UNCHANGED since stage125 (pin_registry
b50f4269, catalog b85a45cb, lean 4ac8a310, full 67bb5174, suite
deedd5d1), parsed core identical both sides: 28 slots/22 pin:live,
runtimes os11 vault4 notes4 media3 cad3 stock3, image lean6/
full20/meta1/archive1, FrameForge23 pin:gated, Land26/Sea27/
goldend28 pin:live. Divergence reported never flipped (adoption =
Cloud call): catalog local28 in-table vs live25+federation_triad
side table; image full/suite local26 vs live23 (triad excluded),
lean6 identical set; slot26-28 bindings live bench/landsea +
ports/goldend_compute_bus vs local kernel/ui/envelope_parity.py;
live pin_registry no top-level deployment_identity (null).

Local fix: fresh VM bundle audit drifted 15 files (desktop_server
+ 14 ui html) vs 2026-12-29 tar — stage125 converged claim read
stored 2026-12-28 vm_bundle_parity.json, not a fresh audit. Stale
bundle archived stage125-stale (682581B sha256 1d4bbdf7...),
rebuilt from current source (682690B sha256 0ec4392b..., no
manifest writes, pack-chain owns), fresh audit converged drift0
missing0 bundle_only0, 453 files, ELF artifacts excluded 2,
profile-excluded imports 4. Bench audits fresh, never stored json;
stored results/vm_bundle_parity.json refreshed. Image builder
selftest PASS lean6/109/922647B full26/435/2864260B suite26/452/
2946795B close e2cd3173 identical stage125; stored manifests held.
Alignment+freshness rc0. Bench bench/registry_parity127_bench.py
close 93199854a0fb59ff deterministic rerun exact.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "live_head": "fd06309499eae394f9e75310d2ef9990a20489ee",
    "live_head_date": "2026-12-30T20:12:48Z",
    "live_head_stage125": "23d6d8e7b13c1cf2576de76555923257c973cd60",
    "blobs_changed_since_stage125": [],
    "registry_core_parity": True, "sea_pin_live_both_sides": True,
    "catalog_local": 28, "catalog_live": 25,
    "image_local": "lean6/full26/suite26",
    "image_live": "lean6/full23/suite23",
    "lean6_set_identical": True,
    "live_pin_deployment_identity": None,
    "vm_drift_pre_fix": 15,
    "vm_stale_bundle_bytes": 682581,
    "vm_stale_bundle_sha256": "1d4bbdf7bbd9488d9900fbec12f927001ea18f"
                              "9d9cfa8d7ec6f02f661b679dce",
    "vm_bundle_files": 453, "vm_bundle_bytes": 682690,
    "vm_bundle_sha256": "0ec4392bbaf8065592bb1581afd0707b7cc6a4245e"
                        "763961d0c994351bcad746",
    "vm_converged": True, "vm_drifted": 0, "vm_missing_critical": 0,
    "vm_audit_fresh_not_stored": True,
    "elf_build_artifacts_excluded": 2,
    "image_selftest": "PASS lean6/109/922647 full26/435/2864260 "
                      "suite26/452/2946795 close e2cd3173ba7f397d",
    "manifests_rewritten": False,
    "close": "93199854a0fb59ff",
    "close_256": "93199854a0fb59ff6fa1527fc3194a3bf98af15757390aba2d"
                 "092b2d71151f7c",
}


def verdict():
    return {"core_parity_exact": MEASURED["registry_core_parity"],
            "live_blobs_unchanged_since_stage125": True,
            "divergence_reported_not_flipped": True,
            "vm_bundle_converged_fresh_audit": MEASURED["vm_converged"],
            "stale_bundle_archived_not_deleted": True,
            "silent_default_change": False}


def registry_parity127_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 150,
            "stage": 127, "pack": "stage_unpackaged_pack121_pending",
            "domain": "registry28/22 parity live headfd063094 blobs "
                      "unchanged core exact catalog28v25 image26v23 "
                      "vm drift15 fixed converged453 manifests held",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"], "close_256": MEASURED["close_256"],
            "label": "live snapshot read-only; local recomputed; x86",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = registry_parity127_status()
    note = ("registry_parity127 core28/22 exact blobs unchanged "
            "catalog28v25 image26v23 vm drift15->converged453")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
