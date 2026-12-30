# SPDX-License-Identifier: MIT
"""Scheduler automation design reconciled against context_reconcile.

22 JuniorCloud lanes (11 original + 11 builder, doubled pack96,
enhanced packs95/100/105) audited as DATA against canonical
invariants from context_reconcile.CANONICAL: registry28, guard v3
chat+Drive, MANIFEST-<stem>.json, close_256 chain, security
profiles, no email/commits. Old alignment blocks inside lane bodies
carry superseded text (registry25, pack<=N) by design; the audit
therefore checks the LATEST alignment block for required invariants
and reports stale hits in earlier blocks as superseded, never as
live directives. Design rules codified: guard-first pack building,
single pack-builder token per time window (anti-race), stagger
analysis, stage-unpackaged when guard-blocked.
"""
from __future__ import annotations
import hashlib, re
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from .context_reconcile import CANONICAL, stale_claims

# name -> (HH:MM America/New_York, kind, plane/focus)
LANES = {
 "compile-swarm": ("00:30", "builder", "os"),
 "overnight-tslice": ("01:00", "original", "os"),
 "codify-goldend": ("02:00", "builder", "os"),
 "train-4b": ("03:00", "original", "os"),
 "pack-chain": ("04:00", "builder", "os"),
 "tda": ("05:00", "original", "os"),
 "drive-deploy": ("06:30", "builder", "os"),
 "trit-kernel": ("08:00", "builder", "os"),
 "agentic-feature-tour": ("09:50", "original", "media"),
 "inference-jepa": ("10:20", "builder", "os"),
 "land": ("11:00", "original", "media"),
 "landsea-kernel": ("11:45", "builder", "media"),
 "frameforge": ("12:30", "original", "media"),
 "desktop-ui": ("13:15", "builder", "os"),
 "sea": ("14:00", "original", "media"),
 "registry-parity": ("15:15", "builder", "os"),
 "daily-audit": ("16:45", "original", "os"),
 "weekly-chief": ("17:00", "original", "os"),  # Sun only
 "security-profiles": ("18:00", "builder", "vault"),
 "evening-slice": ("19:00", "original", "os"),
 "corpus-2": ("20:30", "builder", "notes"),
 "night-audit": ("22:00", "original", "os"),
}
REQUIRED_LATEST = ["registry28", "MANIFEST-", "close_256",
                   "guard v3", "NO email/commits",
                   "context57+", "ecosystem64", "gep_channels", "gep_pipeline",
                   "stars_home_gep", "convergence111", "protocol_training113"]
DESIGN_RULES = {
 "guard_first": "build next pack only if highest CHAT_CONFIRMED",
 "blocked": "stage unpackaged, development does not stop",
 "pack_builder_token": "one lane builds a pack per window; others stage",
 "delivery": "chat attach exact zip + Drive JuniorCloud packs",
 "ledger": "record only on Cloud confirmation",
 "manifest": "MANIFEST-<pack-stem>.json iteration filename",
 "chain": "close_256 full256, close16 alias only",
 "alignment": "append-only blocks, latest supersedes, read-back verify",
 "context_reconcile": "context57+ canonical ecosystem64, stale "
                      "claims corrected, gates held",
}

def _minutes(hhmm):
    h, m = hhmm.split(":"); return int(h) * 60 + int(m)

def stagger(lanes=None):
    """Gap analysis over daily lane start times (weekly excluded
    from collision math, noted separately)."""
    lanes = lanes or LANES
    daily = sorted(( _minutes(t), n) for n, (t, k, p) in lanes.items()
                   if n != "weekly-chief")
    gaps = []
    for (m1, n1), (m2, n2) in zip(daily, daily[1:] + [(daily[0][0] + 1440, daily[0][1])]):
        gaps.append({"from": n1, "to": n2, "gap_min": m2 - m1})
    tight = [g for g in gaps if g["gap_min"] < 45]
    return {"daily_lanes": len(daily), "gaps": gaps,
            "min_gap_min": min(g["gap_min"] for g in gaps),
            "max_gap_min": max(g["gap_min"] for g in gaps),
            "tight_pairs_lt45m": tight,
            "weekly": "Sun 17:00 weekly-chief (25m after daily-audit "
                      "16:45 Sun overlap risk, audit is read-mostly)"}

def latest_alignment_block(text):
    parts = re.split(r"(?=^## Alignment )", text, flags=re.M)
    blocks = [p for p in parts if p.startswith("## Alignment")]
    return blocks[-1] if blocks else ""

def audit_lane(name, text):
    latest = latest_alignment_block(text)
    missing = [r for r in REQUIRED_LATEST if r not in latest]
    stale_all = stale_claims(text)
    stale_latest = stale_claims(latest)
    return {"lane": name, "latest_block_chars": len(latest),
            "missing_required": missing,
            "stale_in_latest": stale_latest,
            "stale_superseded_blocks": len(stale_all) - len(stale_latest),
            "ok": not missing and not stale_latest}

def audit_lanes(texts):
    """texts: {lane_name: cron body}. Unknown/missing lanes flagged."""
    rows = [audit_lane(n, texts[n]) for n in sorted(texts)]
    return {"lanes_audited": len(rows),
            "lanes_expected": len(LANES),
            "missing_lanes": sorted(set(LANES) - set(texts)),
            "unknown_lanes": sorted(set(texts) - set(LANES)),
            "ok_lanes": sum(1 for r in rows if r["ok"]),
            "rows": rows, "stagger": stagger(),
            "design_rules": DESIGN_RULES, "canonical": CANONICAL}

def inference(context=None):
    texts = (context or {}).get("lane_texts", {})
    a = audit_lanes(texts) if texts else {
        "lanes_expected": len(LANES), "stagger": stagger(),
        "design_rules": DESIGN_RULES, "canonical": CANONICAL}
    note = (f"scheduler design lanes {len(LANES)} daily "
            f"{a['stagger']['daily_lanes']} min_gap "
            f"{a['stagger']['min_gap_min']}m guard-first registry28")
    r = gaia_receipt(note, (context or {}).get("prev", "0" * 16),
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "audit": a, "receipt": r,
            "close": r["close"], "watts_measured": False}


def alignment_block(pack=113, prev_close="9a42633e062a7043"):
    """Canonical append-only alignment block (2026-12-27p) pack113."""
    return (
        "## Alignment 2026-12-27p pack113 protocol_training113 "
        "(supersedes stale pack<=112 text)\n"
        f"Pack112 close {prev_close} chat-confirmed; pack113 exact Slice1 "
        "soft_meteor_native_centroids retest + protocol training, "
        "pack114 BLOCKED until Cloud confirms pack113 (guard v3 chat+Drive: run "
        "bench/pack_delivery_guard.py first, present exact verified "
        "zip in chat + upload exact zip to Google Drive JuniorCloud "
        "packs folder, verify id/size/webViewLink, never "
        "public-share/fake, ledger only on Cloud confirmation, stage "
        "unpackaged if blocked, development does not stop). "
        "context57+ reconcile: ecosystem64 protocol_training113; exact "
        "absmean Slice1 0.5588 vs bar0.5007, pack86 sign-centroid "
        "0.4908 label corrected, one meteor epoch gate-320 adopted, "
        "iterative reweighting oscillates not eval-tuned, candidate "
        "not silent default, scorer labels not ground truth. "
        "gep_channels gep_pipeline stars_home_gep convergence111 retained. "
        "registry28/22 pin:live Land26/Sea27/goldend28 FrameForge23 "
        "pin:gated AGI_SDK15 ham trit positions, MemSys/Omega gates held. "
        "Scheduler 22 lanes guard-first single pack-builder token "
        "append-only latest-supersedes propagate read-back all 22. "
        "Manifest MANIFEST-<pack-stem>.json, close_256 chain close16 "
        "alias only, security profiles fleet_bundle HMAC network_sync "
        "gated secret_material no ternary/parity, alignment+freshness "
        "rc0 pre/post. Goldend goldend-osai-omega/1 rate0.05 "
        "loopback127.0.0.1 flags mint/socket/fetch/model_pull/"
        "ue5_launch/ml_kem=false, GOPS wall base-243, JEPA SIGReg "
        "trit-only no SVD, watts_measured=false x86. "
        "NO email/commits/pushes.\n")

# Combined context57 scheduler x GEP channels (pack108): each parsing
# channel is owned by existing lanes (no new lanes/daemons), trit-pack
# layout by zero-density, compute stack T0/T1/T2 labelled.
CHANNEL_LANES = {
 "fetch": ["corpus-2", "registry-parity"],
 "drive": ["landsea-kernel", "drive-deploy"],
 "memsys": ["corpus-2", "night-audit"],
 "omega": ["frameforge", "security-profiles"],
 "agi": ["inference-jepa", "codify-goldend"],
}
COMPUTE_STACKS = ["T0_stdlib", "T1_numpy_optional", "T2_c11_optional"]

def channel_lane_plan():
    """Fetch/Drive/MemSys/Omega/AGI channel -> scheduler lanes +
    trit-pack layout rule + compute stacks. Gates held labelled."""
    from .gep_channels import CHANNELS, layout_for
    rows = {}
    for ch, meta in CHANNELS.items():
        lanes = CHANNEL_LANES[ch]
        rows[ch] = {"slot": meta["slot"], "plane": meta["plane"],
                    "formats": list(meta["formats"]),
                    "gate": meta["gate"], "lanes": lanes,
                    "lane_times": [LANES[n][0] for n in lanes],
                    "layout_rule": "hot i2s_gaia; csr z>0.85; "
                                   "bitcos z>=0.40; base243 z<=0.375",
                    "layout_examples": {str(z): layout_for(z)
                                        for z in (0.2, 0.5, 0.9)},
                    "compute_stacks": list(COMPUTE_STACKS)}
    return {"channels": rows,
            "all_lanes_known": all(n in LANES for v in CHANNEL_LANES.values()
                                   for n in v),
            "gates_held": CANONICAL["gates_held"],
            "ecosystem_modules": CANONICAL["ecosystem_modules"]}
