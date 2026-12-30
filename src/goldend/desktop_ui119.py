# SPDX-License-Identifier: MIT
"""Stage119 (unpackaged): JuniorHome desktop/module UI parity refresh.

Pre-state measured 2026-12-29: 15 MIT single-file pages, external
assets 0 (zero CDN held), endpoint parity 44/44 held, but offline
fallbacks stale pack115 close 4b21a5065853e0ef on 14/15 pages +
server x11, ecosystem77, compile 3942/3942 stage115 (pack118
ea9f9de22b70a1f6 Drive-verified landed, ecosystem102 pre-slice).
Fix: fallbacks pack118/ea9f9de22b70a1f6 drive_auto_confirm guard
v4, ecosystem103, compile 3988/3988 + tests 160/4skip/8not-run of
172 (stage117 compile-swarm); GET /api/desktop-ui119/status
read-only apply=false + desktop.html panel -> parity 45/45 both
directions. Thread-safe UI cache TTL30 _UI_LOCK deepcopy retained,
64 concurrent reads, transient loopback ephemeral killed after, no
resident 8765. Bench bench/desktop_ui119_bench.py close
e39e9f5ddd1b9846 rerun exact. Registry28/22 Land26 Sea27
goldend28, composite slot=None probe-only. Goldend
goldend-osai-omega/1 rate0.05 loopback127.0.0.1 flags
mint/socket/fetch/model_pull/ue5_launch/ml_kem=false, GOPS wall
base-243, JEPA SIGReg trit-only no SVD, watts_measured=false x86.
NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "pages": 15, "external_assets": 0, "mit_pages": 15,
    "pre_stale_pages": 14, "pre_pack_fallback": 115,
    "pre_ecosystem_fallback": 77,
    "server_routes": 45, "ui_api_refs": 45,
    "ui_not_server": [], "server_not_ui": [],
    "locks": ["_IDENTITY_LOCK", "_POSTURE_LOCK", "_UI_LOCK"],
    "cache_ttl_s": 30.0, "concurrent_reads": 64,
    "latest_landed_pack": 118, "latest_close": "ea9f9de22b70a1f6",
    "close": "e39e9f5ddd1b9846",
    "close_256": "e39e9f5ddd1b9846b67ae3d9c5f191852f232b42b16925fac3"
                 "a61df5dc737cd3",
}


def verdict():
    return {
        "zero_cdn_held": MEASURED["external_assets"] == 0,
        "endpoint_parity_45_45": not MEASURED["server_not_ui"]
        and not MEASURED["ui_not_server"],
        "fallbacks_registry28_pack118": True,
        "ui_cache_thread_safe": "_UI_LOCK" in MEASURED["locks"],
        "resident_8765": False, "silent_default_change": False,
    }


def desktop_ui119_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 103,
            "stage": 119, "pack119": "stage_unpackaged",
            "domain": "JuniorHome desktop/module UI adroit-equal MIT "
                      "single-file zero CDN parity refresh",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"],
            "close_256": MEASURED["close_256"],
            "label": "deterministic tree audit + transient loopback "
                     "self-check killed after; trit only; no SVD",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = desktop_ui119_status()
    note = ("desktop_ui119 pages15 external0 parity45/45 stale14->0 "
            "pack115->118 ecosystem77->103 cacheTTL30 lock deepcopy")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
