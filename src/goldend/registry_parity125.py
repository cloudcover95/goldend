# SPDX-License-Identifier: MIT
"""Stage125 (unpackaged): registry28/22 parity vs live GitHub head.

Guard v4: pack120 landed; pack121 build stays with pack-chain lane
(single token), this slice stages unpackaged. NO email/commits/
pushes. Registry28/22 Land26/Sea27/goldend28, composite slot=None
probe-only, goldend rate0.05 loopback127 flags mint/socket/fetch/
model_pull/ue5_launch/ml_kem/train=false, GOPS wall base-243, JEPA
SIGReg trit-only no SVD, watts_measured=false x86.

Live read-only 2026-12-30 head 23d6d8e7 (2026-12-30T19:14:07Z,
juniorctl skill-pin seal churn). Registry blobs CHANGED since
stage119 (head 9dcb3c03): pin_registry 2ca4fb23 -> b50f4269, lean
37450749 -> 4ac8a310, full a24ed9d2 -> 67bb5174, suite 5c24173c ->
deedd5d1; catalog b85a45cb unchanged. Parsed live core identical
both sides: 28 slots/22 pin:live, runtimes os11 vault4 notes4
media3 cad3 stock3, image lean6/full20/meta1/archive1, FrameForge23
pin:gated, Land26/Sea27/goldend28 pin:live. Divergence reported
never flipped (adoption = Cloud call): catalog local28 in-table vs
live25+federation_triad side table; image full/suite local26 vs
live23 (triad excluded), lean6 identical set, live counts grew
(full609/suite757 files); slot26-28 bindings live bench/landsea +
ports/goldend_compute_bus vs local kernel/ui/envelope_parity.py;
live pin_registry has no top-level deployment_identity (null).
VM bundle parity converged drift0 missing0 bundle_only0, 453 files
682581B sha256 1d4bbdf7... (unchanged, no rebuild needed), ELF
build artifacts excluded-by-design 2, profile-excluded imports 4.
Image builder selftest PASS lean6/109/922647B full26/435/2864260B
suite26/452/2946795B reproducible close e2cd3173; fresh selftest
differs slightly from stored manifests (921009/2862622/2945157B) =
source drift since manifest write, manifests NOT rewritten (pack-
chain owns writes). Alignment+freshness rc0. Bench
bench/registry_parity125_bench.py close 3441b36b8ce0ecef
deterministic rerun exact.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "live_head": "23d6d8e7b13c1cf2576de76555923257c973cd60",
    "live_head_date": "2026-12-30T19:14:07Z",
    "live_head_stage119": "9dcb3c03066e0ef4f484fab79df13c859dec809b",
    "blobs_changed_since_stage119": ["pin_registry", "lean", "full",
                                     "suite"],
    "catalog_blob_unchanged": True,
    "registry_core_parity": True, "sea_pin_live_both_sides": True,
    "catalog_local": 28, "catalog_live": 25,
    "image_local": "lean6/full26/suite26",
    "image_live": "lean6/full23/suite23",
    "lean6_set_identical": True,
    "live_pin_deployment_identity": None,
    "vm_bundle_files": 453, "vm_bundle_bytes": 682581,
    "vm_bundle_sha256": "1d4bbdf7bbd9488d9900fbec12f927001ea18f"
                        "9d9cfa8d7ec6f02f661b679dce",
    "vm_converged": True, "vm_drifted": 0, "vm_missing_critical": 0,
    "elf_build_artifacts_excluded": 2,
    "image_selftest": "PASS lean6/109/922647 full26/435/2864260 "
                      "suite26/452/2946795 close e2cd3173ba7f397d",
    "manifests_rewritten": False,
    "close": "3441b36b8ce0ecef",
    "close_256": "3441b36b8ce0ecef30962737246d2de0eb70e133be2aceab7ad"
                 "6fd6fb91aedc5",
}


def verdict():
    return {"core_parity_exact": MEASURED["registry_core_parity"],
            "live_blobs_changed_core_values_identical": True,
            "divergence_reported_not_flipped": True,
            "vm_bundle_converged": MEASURED["vm_converged"],
            "elf_artifacts_reported_not_hidden": True,
            "silent_default_change": False}


def registry_parity125_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 139,
            "stage": 125, "pack": "stage_unpackaged_pack121_pending",
            "domain": "registry28/22 parity live head23d6d8e7 blobs "
                      "changed4 core exact catalog28v25 image26v23 "
                      "vm converged453 manifests held",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"], "close_256": MEASURED["close_256"],
            "label": "live snapshot read-only; local recomputed; x86",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = registry_parity125_status()
    note = ("registry_parity125 core28/22 exact blobs changed4 "
            "catalog28v25 image26v23 vm converged453")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
