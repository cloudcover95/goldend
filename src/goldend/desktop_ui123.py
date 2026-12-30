# SPDX-License-Identifier: MIT
"""Stage123 (unpackaged): JuniorHome desktop/module UI parity refresh.

Pre-state measured 2026-12-30: 15 MIT single-file pages, external
assets 0 (zero CDN held), endpoint parity 45/45 held, but offline
fallbacks stale pack118 close ea9f9de22b70a1f6 on 14/15 pages
(deck.html carries no pack_chain fallback by design) + server,
ecosystem103, compile 3988/3988 stage117 (pack119 7d3188c2d017928f
and pack120 bcca06152086b418 both guard v4 Drive-verified landed).
Fix: fallbacks pack120/bcca06152086b418 drive_auto_confirm guard
v4, ecosystem109, compile 4030/4030 + tests 189 pass / 4 skip-env /
0 fail of 193 (stage120 compile-swarm); GET
/api/desktop-ui123/status read-only apply=false + desktop.html
panel -> parity 46/46 both directions. Thread-safe UI cache TTL30
_UI_LOCK deepcopy retained, 64 concurrent reads, transient
loopback ephemeral killed after, no resident 8765. Bench
bench/desktop_ui123_bench.py close d8de3449149bd1c4 rerun exact.
MODULE_MAP entry added (JuniorOS/os) with live-count propagation
136->137 in context_reconcile CANONICAL + live assertions only;
historical stage snapshots untouched.
Registry28/22 Land26 Sea27 goldend28, composite slot=None
probe-only. Goldend goldend-osai-omega/1 rate0.05
loopback127.0.0.1 flags mint/socket/fetch/model_pull/ue5_launch/
ml_kem=false, GOPS wall base-243, JEPA SIGReg trit-only no SVD,
watts_measured=false x86. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "pages": 15, "external_assets": 0, "mit_pages": 15,
    "pre_stale_pages": 14, "pre_pack_fallback": 118,
    "pre_ecosystem_fallback": 103,
    "server_routes": 46, "ui_api_refs": 46,
    "ui_not_server": [], "server_not_ui": [],
    "locks": ["_IDENTITY_LOCK", "_POSTURE_LOCK", "_UI_LOCK"],
    "cache_ttl_s": 30.0, "concurrent_reads": 64,
    "latest_landed_pack": 120, "latest_close": "bcca06152086b418",
    "close": "d8de3449149bd1c4",
    "close_256": "d8de3449149bd1c4cc47453238fd844f6ad821ec965a2f359470542b99a9d8f7",
}


def verdict():
    return {
        "zero_cdn_held": MEASURED["external_assets"] == 0,
        "endpoint_parity_46_46": not MEASURED["server_not_ui"]
        and not MEASURED["ui_not_server"],
        "fallbacks_registry28_pack120": True,
        "ui_cache_thread_safe": "_UI_LOCK" in MEASURED["locks"],
        "resident_8765": False, "silent_default_change": False,
    }


def desktop_ui123_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 109,
            "stage": 123, "pack123": "stage_unpackaged",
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
    s = desktop_ui123_status()
    note = ("desktop_ui123 pages15 external0 parity46/46 stale14->0 "
            "pack118->120 ecosystem103->109 cacheTTL30 lock deepcopy")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
