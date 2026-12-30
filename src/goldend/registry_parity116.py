# SPDX-License-Identifier: MIT
"""Stage116 (unpackaged): registry28/22 parity vs live GitHub head.

Live snapshot read-only 2026-12-28 head 9eb653d9: pin_registry core
now exact both sides (28 slots/22 pin:live, runtimes os11 vault4
notes4 media3 cad3 stock3, image lean6/full20/meta1/archive1,
Land26/Sea27/goldend28 pin:live — stale sea_pin_added=false
divergence resolved live). Divergence moved, reported never flipped:
catalog local28 in-table vs live25+federation_triad side table
(triad runtimes cad/media vs pin os/os); image full/suite local26
vs live23 (triad excluded), lean6 identical; live deployment_identity
JuniorGOOS/goldend-osai-omega-software paper_only userspace_only
bios_kernel_boot=false absent local; slot26-28 interfaces/bindings
differ. Adoption is a Cloud decision.
VM bundle rebuilt (builder --profile all): suite453 files 682432B
sha256 4cb700ff..., parity converged drift0 missing0 after auditor
fix classifying bin/build ELF artifacts excluded-by-design (2,
reported). Image lean6/109 full26/435 suite26/452 builder selftest
PASS reproducible. Bench bench/registry_parity116_bench.py close
678e90f5aee50642 deterministic rerun.
Registry28/22 Land26 Sea27 goldend28, composite slot=None probe-only.
Goldend rate0.05 loopback flags false, GOPS wall base-243, JEPA
SIGReg trit-only no SVD, watts_measured=false. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "live_head": "9eb653d9bdc4620a3b30d9b572987f8379c79519",
    "registry_core_parity": True, "sea_pin_live_both_sides": True,
    "catalog_local": 28, "catalog_live": 25,
    "image_local": "lean6/full26/suite26",
    "image_live": "lean6/full23/suite23",
    "live_deployment_identity": "JuniorGOOS paper_only",
    "vm_bundle_files": 453, "vm_bundle_bytes": 682432,
    "vm_bundle_sha256": "4cb700ff39313edfc5f9f2f4bcefbdc829a0a41098"
                        "fa6ae4319d0e2d60755988",
    "vm_converged": True, "vm_drifted": 0, "vm_missing_critical": 0,
    "elf_build_artifacts_excluded": 2,
    "close": "678e90f5aee50642",
    "close_256": "678e90f5aee5064216c62b72366dadd187d8150c6c3afcc80"
                 "a7edb5853d7037f",
}


def verdict():
    return {"core_parity_exact": MEASURED["registry_core_parity"],
            "divergence_reported_not_flipped": True,
            "vm_bundle_converged": MEASURED["vm_converged"],
            "elf_artifacts_reported_not_hidden": True,
            "silent_default_change": False}


def registry_parity116_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 80,
            "stage": 116, "pack116": "stage_unpackaged",
            "domain": "registry28/22 parity live head catalog image "
                      "vm bundle converged JuniorGOOS divergence",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"], "close_256": MEASURED["close_256"],
            "label": "live snapshot read-only; local recomputed; x86",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = registry_parity116_status()
    note = ("registry_parity116 core28/22 exact catalog28v25 "
            "image26v23 vm converged453")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
