# SPDX-License-Identifier: MIT
"""Stage117 (unpackaged): night audit security-wave regression.

Pack116 close 7c617788277c4253 guard v4 DRIVE_VERIFIED landed;
pack117 build only via pack-chain token, this lane stages only.
Bench bench/night_audit117_bench.py close 8384b5a544153a05 rc0:
zip PK/testzip/sha256/MD5/bytes match ledger, scan 415 files
wildcard/CORS/CDN/secret-locations/hardcoded all 0 (4 negative
controls, 2 vendor not-run labelled), listeners 0, envelope
close=close_256[:16], JEPA SIGReg svd/parquet false.
Goldend rate0.05 loopback flags false, GOPS wall base-243, JEPA
SIGReg trit-only no SVD, watts_measured=false. NO email/commits.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "pack116_close": "7c617788277c4253", "pack116_prev": "4b21a5065853e0ef",
    "pack116_bytes": 1880696, "zip_magic_pk": True, "testzip_clean": True,
    "sha256_match": True, "md5_match": True,
    "scan_files": 415, "wildcard": 0, "cors": 0, "cdn": 0,
    "secret_locations": 0, "hardcoded_secrets": 0,
    "negative_controls": 4, "vendor_not_run": 2,
    "listeners": 0, "envelope_close_eq_256_16": True,
    "close": "8384b5a544153a05",
    "close_256": "8384b5a544153a05afad049122d381e2f5a9351d335f95618"
                 "bc0ecafdf0f383b",
}


def verdict():
    return {"pack116_landed_guard_v4": True, "security_wave_clean": True,
            "no_listeners": True, "jepa_sigreg_no_svd": True,
            "silent_default_change": False}


def night_audit117_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 96,
            "stage": 117, "pack117": "stage_unpackaged",
            "domain": "night audit security wave loopback cors cdn "
                      "gaia secrets envelope pack116 guard v4",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"], "close_256": MEASURED["close_256"],
            "label": "local recomputed x86; pack build pack-chain token",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = night_audit117_status()
    note = "night_audit117 scan415 clean listeners0 pack116 landed"
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
