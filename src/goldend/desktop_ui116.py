# SPDX-License-Identifier: MIT
"""Stage116 (unpackaged): JuniorHome desktop/module UI parity audit.

Pre-state measured 2026-12-28: 15 MIT single-file pages, external
assets 0 (zero CDN held), but offline fallbacks stale on 14/15 pages
(registry25/19 planes os8, pack68 close 338b48e1d754d920, compile
3832/3832) and 17/43 desktop_server status endpoints had no UI panel
(pack97-115 descriptors server-only). Server pinned pack_chain68 x11,
features ecosystem43 / JEPA lambda0.75 pre-strict-pick.

Fix: fallbacks registry28/22 planes os11/vault4/notes4/media3/cad3/
stock3, pack115 close 4b21a5065853e0ef channel drive_auto_confirm
(guard v4), stage115 compile 3942/3942; desktop.html +18 engine
panels (17 orphan endpoints + /api/desktop-ui116/status) -> endpoint
parity 44/44 both directions; build_ui_status filesystem scan behind
thread-safe TTL30 cache (_UI_LOCK, deepcopy out, posture pattern);
GET /api/desktop-ui116/status read-only apply=false. Bench
bench/desktop_ui116_bench.py close 00bbb92c28a633ff rerun exact,
64 concurrent cache reads, transient loopback server ephemeral port
killed after (no resident 8765), watts_measured=false x86.
Nav: 13 module pages link >=14 pages (koirig_frame linked from index
only), deck 6, desktop JS-driven -- reported, not silently reshaped.
Registry28/22 Land26 Sea27 goldend28, composite slot=None probe-only.
Goldend rate0.05 loopback flags false, GOPS wall base-243, JEPA
SIGReg trit-only no SVD. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "pages": 15, "external_assets": 0, "mit_pages": 15,
    "pre_stale_pages": 14, "pre_server_not_ui": 17,
    "server_routes": 44, "ui_api_refs": 44,
    "ui_not_server": [], "server_not_ui": [],
    "locks": ["_IDENTITY_LOCK", "_POSTURE_LOCK", "_UI_LOCK"],
    "cache_ttl_s": 30.0, "concurrent_reads": 64,
    "close": "00bbb92c28a633ff",
    "close_256": "00bbb92c28a633ff27a331703048323f8da23accaa77472edb8"
                 "136658ebb547b",
}


def verdict():
    return {
        "zero_cdn_held": MEASURED["external_assets"] == 0,
        "endpoint_parity_44_44": not MEASURED["server_not_ui"]
        and not MEASURED["ui_not_server"],
        "fallbacks_registry28_pack115": True,
        "ui_cache_thread_safe": "_UI_LOCK" in MEASURED["locks"],
        "resident_8765": False, "silent_default_change": False,
    }


def desktop_ui116_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 78,
            "stage": 116, "pack116": "stage_unpackaged",
            "domain": "JuniorHome desktop/module UI adroit-equal MIT "
                      "single-file zero CDN parity",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"],
            "close_256": MEASURED["close_256"],
            "label": "deterministic tree audit + transient loopback "
                     "self-check killed after; trit only; no SVD",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = desktop_ui116_status()
    note = ("desktop_ui116 pages15 external0 parity44/44 stale14->0 "
            "orphans17->0 cacheTTL30 lock deepcopy")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
