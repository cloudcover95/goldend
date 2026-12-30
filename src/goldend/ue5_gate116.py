#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# filepath: goldend/goldend/ue5_gate116.py
"""Stage116 rewrite: advance UE5 launch gate -> goldend-STARS-
constellations architecture (ecosystem84).

Source seal: advance_ue5_launch_gate_stays_false_local_platform_
python_version_seal_named_20261228_1412.py (Cloud-pasted; live blob
c60a359c). Automation context: JH_grokautosdevdocv000.rtf (Grok
guard/pin slices: rate0.05, pool held, mint/socket/model_pull/
ue5_launch false, docker.sock + wildcard hard bans, additive).

Diff semantics vs seal file:
- pack(): seal MSB-first gaia-values 4920 (divergence) -> canonical
  gaia LSB-first I2_S 6108 via core.pack_trits; legacy bytes kept
  labelled legacy_msb_hex, never fed to gaia/MS decoders. MS export
  labelled 8651. Vector [0,1,-1,0] gaia24 / MS49 held.
- Receipt: seal 16-hex tip only -> full256 close_256 authoritative
  (core.canonical_close_256 chain) + close16 display alias only,
  never crypto key/address (security profiles pack94).
- Anticon dict -> Flagstaff 6-vote AND (core.flagstaff_votes):
  protocol/rate0.05/flags/loopback/pack-bytes/structured-note;
  denied = denied_by_flagstaff, launch still hard False.
- STARS layout router (stars.pack_layout): hot i2s_gaia arena,
  cold base243/bitcos hysteresis z[0.375,0.40], csr z>0.85;
  roundtrip_exact asserted in router.
- Constellation: Pin-MCE plan (constellation.plan_constellation_
  compute, registry28/22, gated stars shed not executed) +
  dual-window context culling (context_culler.cull_context:
  verbatim vault, prefix-stable, daemon/KV untouched).
- Hard invariant unchanged: ue5_launch=False ALWAYS, even
  env=1 + watts>=80 (allowed_by_conditions labelled only);
  watts_min80 > ~45W envelope by design; never_boot, no socket,
  docker.sock rejected, bind 127.0.0.1, JUNIOR_SVD=0 trit-only.
NO email/commits/pushes. Stage116 unpackaged, pack116 token-held.
"""
from __future__ import annotations
import argparse, hashlib, json, os, platform, sys
from .core import (PROTOCOL, RATE, BIND, FLAGS, pack_trits,
                   unpack_trits, canonical_close_256, flagstaff_votes,
                   gaia_receipt)
from .stars import pack_layout, choose_layout, REGISTRY
from .constellation import plan_constellation_compute, text_trits
from .context_culler import cull_context, cull_response

POOL = "held"; OPT_IN = True; ANTICON = True
SEAL_TAG = "local_ue5_launch_gate_python_version_seal_20261228_1412"
REWRITE_TAG = "ue5_gate116_goldend_stars_constellations_ecosystem84"
ITEM = ("UE5 launch gate that stays false. Goldend-STARS-constellation "
        "rewrite. Never boots. Never listens. rate0.05 pool held "
        "mint/socket/model_pull/ue5_launch false.")
TRIT_PACK = (1, 0, -1, 1, 0, -1)
SOURCE = "UE5 launch gate"; ORDER = 5; WATTS_MIN = 80
_GAIA_ENC = {0: 0, 1: 1, -1: 2}

def pack_legacy_msb(trits) -> bytes:
    """Seal-file MSB-first pack, LABELLED legacy only. Do not feed
    to gaia/MS decoders (canonical is LSB-first core.pack_trits)."""
    acc = bits = 0; out = bytearray()
    for t in trits:
        if t not in _GAIA_ENC or isinstance(t, bool):
            raise ValueError("trit must be -1, 0 or 1")
        acc = (acc << 2) | _GAIA_ENC[t]; bits += 2
        if bits == 8:
            out.append(acc); acc = bits = 0
    if bits: out.append(acc << (8 - bits))
    return bytes(out)

def pack(trits) -> bytes:
    """Canonical gaia LSB-first I2_S (0->00,+1->01,-1->10)."""
    vals = list(trits)
    for t in vals:
        if t not in _GAIA_ENC or isinstance(t, bool):
            raise ValueError("trit must be -1, 0 or 1; rejected not repaired")
    return pack_trits(vals, "gaia")

PACK = pack(TRIT_PACK)                    # 6108 canonical
PACK_LEGACY_MSB = pack_legacy_msb(TRIT_PACK)  # 4920 labelled legacy
PACK_MS_LABELLED = pack_trits(TRIT_PACK, "ms")  # 8651 labelled export

def anticon() -> dict:
    bad = []
    if not OPT_IN: bad.append("opt_in")
    for k in ("mint", "socket", "fetch", "model_pull", "ue5_launch", "ml_kem"):
        if FLAGS[k]: bad.append(k)
    if BIND != "127.0.0.1": bad.append("bind")
    if RATE != 0.05: bad.append("rate")
    return {"ok": not bad, "reject": bad}

def reject_docker(path: str) -> bool:
    p = str(path).lower()
    return "docker.sock" in p or "/var/run/docker" in p

def _stars_block():
    hot = pack_layout(list(TRIT_PACK), use_case="hot")
    sig = text_trits("ue5 launch gate stays false goldend stars", 64)
    cold = pack_layout(sig, use_case="cold")
    sparse = pack_layout([0] * 90 + [1, -1] * 5, use_case="cold")
    return {"hot": hot, "cold_signature64": cold, "sparse": sparse,
            "router": {"hot": "i2s_gaia",
                       "cold_hysteresis_z": [0.375, 0.40],
                       "csr_z_gt": 0.85,
                       "choose_z0.2": choose_layout(0.2),
                       "choose_z0.9": choose_layout(0.9)}}

def _constellation_block():
    plan = plan_constellation_compute("constellation.climbs_freight_intake")
    chunks = ["ue5 launch gate stays false never boot",
              "goldend stars layout router gaia base243 bitcos",
              "unrelated filler about weather and lunch menus today",
              "flagstaff six vote receipt close_256 loopback rate"]
    culled = cull_context("ue5 gate goldend stars flagstaff", chunks,
                          budget_tokens=64)
    resp = cull_response(["gate stays false", "gate stays false",
                          "gate stays false"])
    return {"plan_ok": plan["ok"], "constellation_id": plan["constellation_id"],
            "thermal_state": plan["thermal_state"],
            "stars": len(plan["stars"]),
            "gated_not_executed": sum(1 for s in plan["stars"]
                                      if s["assigned_lane"] == "gated_not_executed"),
            "daemon_contacted": plan["daemon_contacted"],
            "cull": {"kept_idx": culled["kept_idx"],
                     "vaulted": culled["vaulted"],
                     "prefix_stable": culled["prefix_stable"],
                     "verbatim_recall_exact": culled["verbatim_recall_exact"],
                     "daemon_contacted": culled["daemon_contacted"],
                     "kv_cache_touched": culled["kv_cache_touched"]},
            "response_signal": resp["signal"]}

def gate(env_ue5=None, watts=None, prev="0" * 16, prev_256=None) -> dict:
    """Gate state. Launch hard False under all conditions."""
    pyver = platform.python_version() or "unknown"
    if env_ue5 is None: env_ue5 = os.environ.get("JUNIOR_UE5", "")
    if watts is None:
        try: watts = max(0, int(os.environ.get("JUNIOR_WATTS", "0")))
        except ValueError: watts = 0
    allowed = env_ue5 == "1" and watts >= WATTS_MIN
    launch = False  # hard stay-false: never set True in this module
    note = (f"ue5 gate116 stays false {REWRITE_TAG} py{pyver} "
            f"gaia{PACK.hex()} legacy{PACK_LEGACY_MSB.hex()}")
    votes = flagstaff_votes(note, prev, PACK)
    flagstaff = all(votes.values()) and len(votes) == 6
    close_256 = canonical_close_256(prev_256 or prev, PACK, note)
    return {"ok": bool(flagstaff and not launch), "launch": launch,
            "ue5_launch": False, "never_boot": True,
            "allowed_by_conditions": allowed,
            "ue5_env": env_ue5 == "1", "watts": watts,
            "watts_min": WATTS_MIN, "watts_envelope_note":
                "watts_min80 exceeds ~45W envelope by design; launch hard false regardless",
            "python_version": pyver, "seal": SEAL_TAG,
            "rewrite": REWRITE_TAG, "protocol": PROTOCOL,
            "rate": RATE, "bind": BIND,
            "flags": {k: FLAGS[k] for k in ("mint", "socket", "fetch",
                      "model_pull", "ue5_launch", "ml_kem")},
            "pack_gaia_hex": PACK.hex(),
            "pack_ms_labelled_hex": PACK_MS_LABELLED.hex(),
            "pack_legacy_msb_hex_labelled": PACK_LEGACY_MSB.hex(),
            "votes": votes, "votes_passed": sum(votes.values()),
            "flagstaff_pass": flagstaff,
            "close": close_256[:16], "close_256": close_256,
            "receipt": close_256[:16],
            "receipt_kind": "close16 display alias only; close_256 authoritative",
            "note": "UE5 launch gate stays false; goldend-STARS-constellation"}

def advance() -> dict:
    ac = anticon(); sample = gate()
    stars = _stars_block(); const = _constellation_block()
    ok = bool(ac["ok"] and sample["ok"] and sample["flagstaff_pass"]
              and not sample["launch"] and stars["hot"]["roundtrip_exact"]
              and const["plan_ok"] and const["cull"]["verbatim_recall_exact"])
    return {"ok": ok, "item": ITEM, "source": SOURCE,
            "named": "UE5 launch gate that stays false (goldend-STARS rewrite)",
            "order": ORDER, "opt_in": OPT_IN, "anticon": ac,
            "rate": RATE, "pool": POOL, "bind": BIND,
            "mint": FLAGS["mint"], "socket": FLAGS["socket"],
            "model_pull": FLAGS["model_pull"],
            "ue5_launch": False, "trit_pack": list(TRIT_PACK),
            "pack_gaia_hex": PACK.hex(),
            "pack_legacy_msb_hex_labelled": PACK_LEGACY_MSB.hex(),
            "registry": dict(REGISTRY), "stars": stars,
            "constellation": const, "sample_gate": sample,
            "tip": sample["close"], "close_256": sample["close_256"],
            "ecosystem_modules": 84, "stage": 116,
            "note": "stage116 rewrite; additive; no UE boot/socket/pull"}

def ue5_gate116_status():
    a = advance()
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 84,
            "stage": 116, "pack116": "stage_unpackaged",
            "domain": "ue5 gate116 rewrite canonical gaia6108 legacy4920 "
                      "labelled stars router constellation cull flagstaff6 "
                      "full256 ue5_launch hard false",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "advance_ok": a["ok"], "launch": False,
            "close": a["tip"], "close_256": a["close_256"],
            "watts_measured": False}

def inference(prev="0" * 16):
    s = ue5_gate116_status()
    note = "ue5_gate116 goldend stars constellation launch false"
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}

def selftest() -> int:
    e = []
    def chk(cond, msg):
        if not cond: e.append(msg)
    chk(anticon()["ok"], "anticon")
    chk(RATE == 0.05 and POOL == "held" and BIND == "127.0.0.1", "envelope")
    chk(not any(FLAGS[k] for k in ("mint", "socket", "fetch",
                                   "model_pull", "ue5_launch", "ml_kem")), "flags")
    chk(pack([0, 1, -1, 0]).hex() == "24", "gaia vector24")
    chk(pack_trits([0, 1, -1, 0], "ms").hex() == "49", "ms vector49")
    chk(PACK.hex() == "6108", f"canonical pack {PACK.hex()}")
    chk(PACK_LEGACY_MSB.hex() == "4920", "legacy msb4920 labelled")
    chk(PACK_MS_LABELLED.hex() == "8651", "ms labelled8651")
    chk(unpack_trits(PACK, 6, "gaia") == list(TRIT_PACK), "gaia roundtrip")
    try:
        pack([2]); chk(False, "non-trit not rejected")
    except ValueError: pass
    g = gate(); chk(g["ok"] and not g["launch"] and g["never_boot"], "gate")
    chk(g["flagstaff_pass"] and g["votes_passed"] == 6, "flagstaff6")
    chk(len(g["close_256"]) == 64 and g["close"] == g["close_256"][:16], "full256")
    g1 = gate(env_ue5="1", watts=100)
    chk(not g1["launch"] and g1["allowed_by_conditions"] and g1["ok"],
        "conditions met launch forced false")
    chk(not gate(env_ue5="1", watts=10)["allowed_by_conditions"], "env only")
    chk(not gate(env_ue5="", watts=200)["allowed_by_conditions"], "watts only")
    chk(reject_docker("/var/run/docker.sock"), "docker reject")
    a = advance(); chk(a["ok"] and a["close_256"], "advance")
    chk(a["stars"]["hot"]["format"] == "i2s_gaia"
        and a["stars"]["hot"]["roundtrip_exact"], "stars hot")
    chk(a["stars"]["sparse"]["format"] == "csr_ternary", "stars csr")
    chk(a["constellation"]["plan_ok"]
        and a["constellation"]["cull"]["verbatim_recall_exact"]
        and a["constellation"]["cull"]["prefix_stable"], "constellation cull")
    chk(advance()["close_256"] == a["close_256"], "deterministic")
    if e:
        print(json.dumps({"selftest": "FAIL", "errors": e}, indent=2)); return 1
    print(json.dumps({"selftest": "PASS", "checks": 21, "rate": RATE,
                      "ue5_launch": False, "launch": False,
                      "pack_gaia_hex": PACK.hex(),
                      "pack_legacy_msb_hex_labelled": PACK_LEGACY_MSB.hex(),
                      "close": a["tip"], "close_256": a["close_256"],
                      "ecosystem_modules": 84}, indent=2))
    return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="UE5 gate116 goldend-STARS rewrite; launch stays false")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest: sys.exit(selftest())
    out = advance(); print(json.dumps(out, indent=2, default=str))
    sys.exit(0 if out["ok"] else 1)
