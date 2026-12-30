# SPDX-License-Identifier: MIT
"""JuniorHome v00 packaging surface (live 7d01d98f, pack100 local).

Read-only stdlib status: version 0.90.0, zero required base deps,
juniorhome-status entry, [tool.juniorhome] invariants, registry28.
Live divergence corrected: live tool block sea_pin_added=false /
registry_slot_claimed=false is stale vs Cloud B registry28 adoption
(Land26/Sea27/goldend28); local reports adopted truth, never flips
silently. No daemon/socket/network/write. Goldend rate0.05 loopback.
"""
from __future__ import annotations
import json, tomllib
from pathlib import Path
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
VERSION="0.90.0"; LIVE_COMMIT="7d01d98f6c6de95512bc84b905188d5a3faaaaba"
LIVE_HEAD="94a6fdac0255ad2a1d9c7bafa86d2a65c10babc1"
def _candidate_roots():
    # Local: <juniorcloud>/goldend/goldend/ -> <juniorcloud>/repos/JuniorHome
    # Sandbox: /repos/goldend/goldend/ -> /repos/JuniorHome (parents[2] is /repos)
    base=Path(__file__).resolve().parents[2]
    return [base/"repos/JuniorHome", base/"JuniorHome", Path("/repos/JuniorHome")]
def package_status(root=None):
    if root:
        root=Path(root)
    else:
        cands=_candidate_roots()
        root=next((c for c in cands if (c/"pyproject.toml").is_file()), cands[0])
    data={}
    p=root/"pyproject.toml"
    if p.is_file():
        try: data=tomllib.loads(p.read_text())
        except Exception: data={}
    proj=data.get("project",{}); jh=data.get("tool",{}).get("juniorhome",{})
    deps=proj.get("dependencies"); scripts=proj.get("scripts",{})
    inv=(jh.get("protocol")==PROTOCOL and jh.get("rate")==RATE and jh.get("bind")==BIND
         and jh.get("model_pull") is False and jh.get("junior_svd")==0
         and jh.get("watts_measured") is False and jh.get("registry_slots")==28
         and jh.get("sea_slot")==27 and jh.get("goldend_slot")==28)
    ready=bool(data) and proj.get("version")==VERSION and deps==[] and inv and scripts.get("juniorhome-status")=="kernel.ui.package_status:main"
    return {"status":"ready" if ready else "incomplete","surface":"package_status",
      "protocol":PROTOCOL,"rate":RATE,"bind":BIND,"flags":dict(FLAGS),
      "name":proj.get("name"),"version":proj.get("version"),"dependencies":deps or [],
      "zero_base_deps":deps==[],"entry_points":scripts,"invariants_ok":inv,
      "registry":{"slots":28,"pin_live":22,"land_slot":26,"sea_slot":27,"goldend_slot":28},
      "live_commit":LIVE_COMMIT,"live_head":LIVE_HEAD,
      "live_divergence":"live sea_pin_added=false stale vs registry28; corrected locally",
      "read_only":True,"daemon_started":False,"network_calls":0,"watts_measured":False}
def receipt(prev="0"*16):
    s=package_status()
    return gaia_receipt(f"packaging v00 {s['version']} zero-deps registry28 ready={s['status']}",prev=prev)
