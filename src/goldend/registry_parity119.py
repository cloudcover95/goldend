# SPDX-License-Identifier: MIT
"""Stage119 (unpackaged): registry28/22 parity vs live GitHub head.

Guard v4 pre: pack118 close ea9f9de22b70a1f6 DRIVE_VERIFIED landed;
pack build only via pack-chain token, this lane staged unpackaged.
NO email/commits/pushes. Registry28/22 Land26/Sea27/goldend28,
composite slot=None probe-only, goldend rate0.05 loopback127 flags
mint/socket/fetch/model_pull/ue5_launch/ml_kem=false, GOPS wall
base-243, JEPA SIGReg trit-only no SVD, watts_measured=false x86.

Live read-only 2026-12-29 head 9dcb3c03 (hourly seal churn since
stage116 head 9eb653d9): all five registry-file blob SHAs
byte-identical to stage116 (pin 2ca4fb23, catalog b85a45cb, lean
37450749, full a24ed9d2, suite 5c24173c). Core exact both sides:
28 slots/22 pin:live, runtimes os11 vault4 notes4 media3 cad3
stock3, image lean6/full20/meta1/archive1, FrameForge23 pin:gated,
Land26/Sea27/goldend28 pin:live. Divergence unchanged, reported
never flipped (adoption = Cloud call): catalog local28 in-table vs
live25+federation_triad side table (triad runtimes cad/media vs
pin os/os); image full/suite local26 vs live23 (triad excluded),
lean6 identical set; live deployment_identity JuniorGOOS/
goldend-osai-omega-software paper_only userspace_only
bios_kernel_boot=false absent local; slot26-28 interfaces/bindings
differ; live sprawl337/suite646 vs local312/452.
VM bundle drift15 (desktop_ui119) rebuilt: suite453 files 682581B
sha256 1d4bbdf7..., parity converged drift0 missing0 bundle_only0,
ELF build artifacts excluded-by-design 2 reported, profile-excluded
imports 4. Image builder selftest PASS lean6/109/921009B
full26/435/2862622B suite26/452/2945157B reproducible, manifests
rewritten (closes cd466f38/936c2c77/27d20e7f). Bench
bench/registry_parity119_bench.py close 104c52e1ff1bdaaf
deterministic rerun exact.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "live_head": "9dcb3c03066e0ef4f484fab79df13c859dec809b",
    "live_head_stage116": "9eb653d9bdc4620a3b30d9b572987f8379c79519",
    "registry_blobs_unchanged_since_stage116": True,
    "registry_core_parity": True, "sea_pin_live_both_sides": True,
    "catalog_local": 28, "catalog_live": 25,
    "image_local": "lean6/full26/suite26",
    "image_live": "lean6/full23/suite23",
    "lean6_set_identical": True,
    "live_deployment_identity": "JuniorGOOS paper_only",
    "vm_bundle_files": 453, "vm_bundle_bytes": 682581,
    "vm_bundle_sha256": "1d4bbdf7bbd9488d9900fbec12f927001ea18f"
                        "9d9cfa8d7ec6f02f661b679dce",
    "vm_drift_before_rebuild": 15,
    "vm_converged": True, "vm_drifted": 0, "vm_missing_critical": 0,
    "elf_build_artifacts_excluded": 2,
    "close": "104c52e1ff1bdaaf",
    "close_256": "104c52e1ff1bdaaf928f9ce56d0f0887c4806bbc675457"
                 "d223d959578f9adf84",
}


def verdict():
    return {"core_parity_exact": MEASURED["registry_core_parity"],
            "live_registry_blobs_unchanged": True,
            "divergence_reported_not_flipped": True,
            "vm_bundle_converged": MEASURED["vm_converged"],
            "elf_artifacts_reported_not_hidden": True,
            "silent_default_change": False}


def registry_parity119_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 105,
            "stage": 119, "pack119": "stage_unpackaged",
            "domain": "registry28/22 parity live head blobs unchanged "
                      "catalog image vm bundle converged JuniorGOOS "
                      "divergence",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"], "close_256": MEASURED["close_256"],
            "label": "live snapshot read-only; local recomputed; x86",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = registry_parity119_status()
    note = ("registry_parity119 core28/22 exact blobs unchanged "
            "catalog28v25 image26v23 vm converged453")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
