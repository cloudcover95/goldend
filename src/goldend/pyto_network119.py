# SPDX-License-Identifier: MIT
"""Stage119: Pyto local-network files via Drive connector, aligned.

Cloud 2026-12-29: pyto local network files, Drive connector context.
Drive Pyto/ holds exactly: .DS_Store, Network (148B), v01 (3395B).
Network is a macOS alias file, target nwnode://domain-Network --
a local-network share pointer, not code; its contents are not in
Drive and cannot be read through the connector. v01 is the iPad
Gemini Intelligence Node v1: Polygon gold aggs + ADF + ARIMA(5,1,0)
+ Reddit WSB volume + Google Trends, CSV ledger append. Keys are
placeholders (YOUR_KEY/YOUR_ID/YOUR_SECRET), no secret material.
Alignment: ADF/metals ledger already codified deep_search117;
ARIMA analogue omni_legacy117 bounded AR2; fetch/socket stay
false, so live API pulls are not wired. Defects recorded, not
repaired in legacy: datetime imported only under __main__ (works
as script, NameError if imported), forecast steps=1 labelled 7D,
bare except swallows node errors, no axis/finite checks.
Registry28/22 held, no new slot: Pyto era maps to web3node
slot13 vault lineage. Goldend rate0.05 loopback flags false,
trit-only no SVD, watts=false. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
 "drive_folder": "Pyto", "drive_children": [".DS_Store", "Network", "v01"],
 "network_bytes": 148, "network_kind": "macos_alias",
 "network_target": "nwnode://domain-Network",
 "network_contents_in_drive": False,
 "v01_bytes": 3395, "v01_node": "gemini_intelligence_node_v1",
 "v01_asset": "C:XAUUSD", "v01_models": ["ADF", "ARIMA(5,1,0)"],
 "v01_sources": ["polygon", "reddit_wsb", "google_trends"],
 "v01_keys_placeholder": True, "v01_secret_material": False,
 "defects": ["datetime_import_main_only", "forecast_steps1_labelled_7d",
             "bare_except_swallows_errors", "no_axis_finite_checks"],
 "aligned_to": {"adf_metals": "deep_search117",
                "arima": "omni_legacy117_bounded_ar2",
                "registry": "web3node_slot13_vault_lineage"},
 "fetch_wired": False, "silent_default": False,
}

def status():
    body = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "measured": MEASURED,
            "ecosystem_modules": 108, "registry_slots": 28,
            "pin_live": 22, "watts_measured": False}
    body["receipt"] = gaia_receipt(
        hashlib.sha256(repr(sorted(MEASURED.items())).encode()).hexdigest())
    return body
