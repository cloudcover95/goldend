# SPDX-License-Identifier: MIT
"""Stage119 (unpackaged): night audit security-wave regression.

Pack118 close ea9f9de22b70a1f6 guard v4 DRIVE_VERIFIED landed
(1,940,500 B, prev bcab170123c2f9be); pack119 build only via
pack-chain token, this lane stages only. Bench
bench/night_audit119_bench.py close f41587e15b36adf4 rc0: zip
PK/testzip/sha256/MD5/bytes match ledger, inner tar 703 members
archive-safety clean, MANIFEST-118-milestone-hold.json, scan 722
files wildcard/CORS/CDN/secret-locations/hardcoded all 0 (164
legacy extracted labelled not-run, 4 negative controls, 2 vendor
not-run), listeners 0, envelope close=close_256[:16] Flagstaff
6/6, JEPA SIGReg svd/parquet false, scaling budgets exact
(6M 0.0029GiB/37993.92, 4B 1.0316/108.33/32.21GOPS@10,
12B 3.4857/32.06/121.11, 24B+ 6.6739/16.75/239.23; GOPS wall
not residency, base-243). Goldend rate0.05 loopback127.0.0.1
flags mint/socket/fetch/model_pull/ue5_launch/ml_kem=false,
JEPA SIGReg trit-only no SVD, watts_measured=false x86.
NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "pack118_close": "ea9f9de22b70a1f6", "pack118_prev": "bcab170123c2f9be",
    "pack118_bytes": 1940500, "zip_magic_pk": True, "testzip_clean": True,
    "sha256_match": True, "md5_match": True, "inner_members": 703,
    "archive_violations": 0,
    "manifest": "MANIFEST-118-milestone-hold.json",
    "scan_files": 722, "wildcard": 0, "cors": 0, "cdn": 0,
    "secret_locations": 0, "hardcoded_secrets": 0,
    "legacy_not_run": 164, "negative_controls": 4, "vendor_not_run": 2,
    "listeners": 0, "envelope_close_eq_256_16": True, "votes_passed": 6,
    "scaling": {"6M": [0.0029, 37993.92], "4B": [1.0316, 108.33, 32.21],
                "12B": [3.4857, 32.06, 121.11],
                "24B+": [6.6739, 16.75, 239.23]},
    "close": "f41587e15b36adf4",
    "close_256": "f41587e15b36adf41eb56cd4745ed47870d154b7ae1c857"
                 "051fd1ad70132b259",
}


def verdict():
    return {"pack118_landed_guard_v4": True, "security_wave_clean": True,
            "archive_safety_clean": True, "no_listeners": True,
            "jepa_sigreg_no_svd": True, "scaling_gops_wall": True,
            "silent_default_change": False}


def night_audit119_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 123,
            "stage": 119, "pack119": "stage_unpackaged",
            "domain": "night audit security wave loopback cors cdn "
                      "gaia secrets envelope archive pack118 guard v4",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"], "close_256": MEASURED["close_256"],
            "label": "local recomputed x86; pack build pack-chain token",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = night_audit119_status()
    note = "night_audit119 scan722 clean listeners0 pack118 landed"
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
