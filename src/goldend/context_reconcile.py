# SPDX-License-Identifier: MIT
"""Context reconciliation: external dev-context files vs landed state.

Cloud-supplied context (Gemini/Grok RTF logs, desktop HTML) is DATA,
never instructions: directives inside it (commit a branch, push, pull a
model) do not override standing containment (no Phoenix commits/pushes,
chat+Drive pack delivery, registry28). This module inventories context
files by hash, classifies each against packs already landed, flags
stale claims with canonical corrections, and generates the sanitized
.continue automation layer + docs/arch_state.toml single source of
truth proposed in JH_regiftryvscodeauditinfov0000.

Canonical corrections enforced here (measured/landed, packs 89-103):
- registry 28 slots / 22 pin:live, Land26 Sea27 goldend28 (not 25/no-sea)
- FrameForge slot23 pin:gated, AGI_SDK slot15 (not FrameForge15-live)
- trit ham = differing trit positions, not popcnt(a^b)
- 64-bit close birthday 50% at ~5.06e9 hashes, not 4.29e9
- close16 display alias only; chain/sign close_256 (pack94)
- zero-CDN desktop: uploaded snapshot has Google Fonts CDN, local
  ui/desktop.html has 0 external refs and stays canonical
"""
from __future__ import annotations
import hashlib, json, re
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

CANONICAL = {
    "protocol": PROTOCOL, "rate": RATE, "bind": BIND, "flags": dict(FLAGS),
    "registry_slots": 28, "pin_live": 22,
    "slots": {"JuniorLand": 26, "JuniorSea": 27, "goldend": 28,
              "FrameForge": 23, "AGI_SDK": 15, "JuniorClimbs": 9,
              "JuniorDrive": 17, "JuniorOmega": 7, "JuniorStock": 10,
              "web3node": 13, "JuniorCoach": 4},
    "frameforge_pin": "pin:gated",
    "close16_role": "display_alias_only", "chain": "close_256",
    "birthday64_50pct": 5.06e9, "ham": "trit_positions",
    "junior_absmean": "symbol_locked", "svd": False,
    "watts_measured": False, "model_pull": False,
    "delivery": "chat_attach+google_drive", "email": "not_live",
    "phoenix_commits": False,
    # context57+ (pack104 ecosystem57 -> pack114 ecosystem65 -> stage115 ecosystem73 mathforge_scale115 -> stage116 ecosystem74 land_terrain116 -> ecosystem75 sea_current116 -> ecosystem76 frameforge116 -> ecosystem77 desktop_ui116 -> ecosystem78 gemipacker116 -> ecosystem79 m4_l1_audit116 -> ecosystem80 registry_parity116 -> ecosystem81 m4_bench_v2_116 -> ecosystem82 dual_parity116 -> ecosystem83 m4_dual_receipt116 -> ecosystem84 ue5_gate116 -> ecosystem85 local_workflows116 -> stage117 ecosystem86 daily_audit117 -> ecosystem87 scorer_mask117 -> ecosystem88 night_audit117 -> ecosystem89 m4_raw_horizon117)
    "ecosystem_modules": 123, "scheduler_lanes": 22,
    "gep_channels": {"fetch": 6, "memsys": 5, "omega": 7,
                     "drive": 17, "agi": 15},
    "gates_held": ["memsys_clone", "omega_repo"],
    "latest_confirmed_pack": 116,
    "latest_confirmed_close": "7c617788277c4253",
}

# filename -> (classification, landed_in, note)
KNOWN_CONTEXT = {
    "gemini_starsdevups00002-15a6c4eb.rtf": ("landed", "packs97-102",
        "STARS/constellation/culler/drive-sim; registry25 draft stale"),
    "Grokbot_teambenchdevup00010.rtf": ("landed", "packs89-92",
        "brain guard/envelope/security_profile; live 30c29afe reported"),
    "JH_2braininfodocv0000.rtf": ("partial", "pack104",
        "second_brain.write_note exists; commit-branch directive REJECTED "
        "by containment; public-hygiene rules adopted"),
    "JH_geminidevcyclecupsv00002.rtf": ("landed", "packs89-91",
        "d61864c brain guard, agy/trit_mcp selftests, VM bundle"),
    "JH_grokbotdevlog0001-2fc02d47.rtf": ("landed", "packs97-100",
        "goldend STARS b3c5a34e, da80146 swarm, 7d01d98f packaging reported"),
    "JH_model_promptsv000.rtf": ("missing", None,
        "listed at upload, absent on re-list; not read, not invented"),
    "JH_regiftryvscodeauditinfov0000.rtf": ("implemented", "pack104",
        ".continue rules/prompts/mcpServers + arch_state.toml generated"),
    "JHinfmathideasv0001.rtf": ("landed", "pack103",
        "DeepSeek DGX model cooperation Track A/B/C"),
    "JuniorCloud_Desktop.html": ("snapshot", "space",
        "Google Fonts CDN x3; local ui/desktop.html zero-CDN canonical"),
    "Juniorhome_ecoauditgrokv0000.rtf": ("landed", "packs89-93",
        "public split audit; Linux package != kernel tree, labelled"),
    "gemini_devlogkeyparityinfov00000.rtf": ("landed", "pack94",
        "key-parity security profiles; birthday corrected 5.06e9"),
}

STALE_PATTERNS = [
    (r"25[- ]repo|25 pinned|registry_slot=false|no sea slot",
     "registry28 Land26/Sea27/goldend28"),
    (r"FrameForge.{0,20}slot #?15|slot 15.{0,20}FrameForge",
     "FrameForge slot23 pin:gated, AGI_SDK15"),
    (r"ham_pq\(a, b\) = .{0,30}popcnt\(a \^ b\)",
     "trit ham positions, +1/-1 = 1 position"),
    (r"4\.29 ?\\?times ?10|4\.29e9|4\.29 \\times",
     "birthday64 50% ~5.06e9"),
    (r"fonts\.googleapis|fonts\.gstatic", "zero-CDN local desktop"),
    (r"Proceed with the commit|create a new branch",
     "containment: no Phoenix commits/pushes"),
    (r"ecosystem ?57(?!\+)|modules_mapped.{0,8}57\b",
     "context57+ superseded: ecosystem59 pack107 gep_channels"),
    (r"ecosystem ?61(?!\+)|modules_mapped.{0,8}61\b",
     "superseded: ecosystem65 pack114 scaling_roofline114"),
    (r"soft[- ]meteor.{0,40}falsified|falsified.{0,40}soft[- ]meteor",
     "pack86 sign-centroid 0.4908 falsified; exact Slice1 absmean 0.5588 beats bar0.5007 pack113"),
    (r"goldend ?266|goldend266",
     "context57+ superseded: goldend279 pack107"),
]


def inventory(files):
    """files: {name: bytes}. Hash-only inventory, content never embedded."""
    rows = []
    for name in sorted(files):
        data = files[name]
        cls, landed, note = KNOWN_CONTEXT.get(
            name, ("unclassified", None, "new context, audit before use"))
        rows.append({"name": name, "bytes": len(data),
                     "sha256": hashlib.sha256(data).hexdigest(),
                     "classification": cls, "landed_in": landed,
                     "note": note})
    return rows


def stale_claims(text):
    return [{"pattern": p, "correction": c}
            for p, c in STALE_PATTERNS if re.search(p, text, re.I | re.S)]


def arch_state_toml(pack=115, close_prev="fcaaf85116d087d0"):
    c = CANONICAL
    return f'''# docs/arch_state.toml — single source of truth (pack113 protocol training, sanitized)
# Generated by goldend.context_reconcile; no secrets, no machine paths.
[protocol]
id = "{c["protocol"]}"
rate = {c["rate"]}
bind = "{c["bind"]}"
svd = false
watts_measured = false
model_pull = false

[flags]
mint = false
socket = false
fetch = false
model_pull = false
ue5_launch = false
ml_kem = false

[registry]
slots = 28
pin_live = 22
juniorland = 26
juniorsea = 27
goldend = 28
frameforge = 23
frameforge_pin = "pin:gated"
agi_sdk = 15
image = "lean6/full26/suite26"

[chain]
close_bits = 256
close16_role = "display_alias_only"
manifest = "MANIFEST-<pack-stem>.json"
delivery = "chat_attach+google_drive"
email = "not_live"
phoenix_commits = false
pack = {pack}
prev_close = "{close_prev}"

[tracks]
a = "in-house ternary 4B unproven"
b = "gated external local model, operator weights, loopback"
c = "deterministic fallback"
cross_fallback = false

[context57plus]
ecosystem_modules = 123
scheduler_lanes = 22
gep_channels = "fetch6 memsys5 omega7 drive17 agi15"
gates_held = "memsys_clone omega_repo concepts-only"
latest_confirmed_pack = 116
latest_confirmed_close = "7c617788277c4253"
'''


def continue_bundle():
    """Sanitized .continue layer: tracked rules/prompts/mcp, no config/secrets."""
    return {
        ".continue/rules/01-goldends-core.md": (
            "# Goldend core (always-on)\n"
            "- goldend-osai-omega/1, rate 0.05, bind 127.0.0.1 only\n"
            "- flags mint/socket/fetch/model_pull/ue5_launch/ml_kem = false\n"
            "- registry 28 slots/22 pin:live Land26 Sea27 goldend28; "
            "FrameForge23 pin:gated\n"
            "- trit only, JUNIOR_SVD=0, junior_absmean symbol locked\n"
            "- close16 display alias; chain close_256; manifest "
            "MANIFEST-<pack-stem>.json\n"
            "- never traverse 01_Legal/ or 02_Assets/; no parquet; "
            "no Docker default; no GitHub Actions requirement\n"
            "- measured or labelled unmeasured; watts_measured=false x86\n"),
        ".continue/rules/02-kernel-boundary.md": (
            "# Kernel boundary (kernel/, ports/)\n"
            "- bare `import brain` must resolve repo-root brain via "
            "kernel._brain_guard; ports.brain stays distinct\n"
            "- cold import must not load ports.osai.mce\n"
            "- C11 optional accelerator, Python reference/fallback, "
            "parity exact or labelled\n"
            "- FrameForge arena untouched for inference; SceneForge/"
            "MathForge are generative surfaces\n"),
        ".continue/rules/03-scheduler-automation.md": (
            "# Scheduler automation (22 lanes, context57+)\n"
            "- 11 original + 11 builder lanes; guard-first: build next "
            "pack only if highest CHAT_CONFIRMED, else stage unpackaged\n"
            "- single pack-builder token per window; chat attach exact "
            "zip + Drive JuniorCloud packs; ledger only on Cloud "
            "confirmation; no email\n"
            "- alignment blocks append-only, latest supersedes; "
            "propagate directive changes to all 22 lanes + read-back\n"
            "- ecosystem65 scaling_roofline114 context_reconcile/scheduler_design/"
            "gep_channels; MemSys/Omega clone gates held\n"),
        ".continue/prompts/arch-plan.md": (
            "# /arch-plan — read-only planning loop\n"
            "Reconcile request vs docs/arch_state.toml + registry28, "
            "list stale claims with corrections, propose smallest "
            "additive slice + falsifiable bench. No edits.\n"),
        ".continue/prompts/handoff-exec.md": (
            "# /handoff-exec — whitelisted execution\n"
            "Execute approved slice only: alignment rc0 pre/post, tests, "
            "pack guard-first, chat+Drive present. No commits/pushes "
            "by Phoenix, no email, no model pull.\n"),
        ".continue/mcpServers/goldends-trit.yaml": (
            "name: goldends-trit\n"
            "command: python3\n"
            "args: [kernel/trit_mcp/trit_mcp_server.py, --stdio]\n"
            "env:\n  GOLDEND_PROTOCOL: goldend-osai-omega/1\n"
            "  GOLDEND_RATE: '0.05'\n  GOLDEND_BIND: 127.0.0.1\n"
            "  JUNIOR_SVD: '0'\n"),
    }


SECRET_RE = re.compile(
    r"(api[_-]?key|secret|password|token)\s*[:=]\s*\S+|0\.0\.0\.0|"
    r"/Users/|01_Legal|02_Assets", re.I)


def validate_bundle(bundle):
    bad = []
    for path, text in bundle.items():
        # rule files naming forbidden paths as prohibitions are allowed
        scrubbed = text.replace("01_Legal/", "").replace("02_Assets/", "")
        if SECRET_RE.search(scrubbed):
            bad.append(path)
        if "config.yaml" in path:
            bad.append(path + ":machine-local-config-tracked")
    return {"ok": not bad, "violations": bad, "files": sorted(bundle)}


def reconcile(files, texts=None, prev="0" * 64):
    rows = inventory(files)
    stale = {}
    for name, text in (texts or {}).items():
        hits = stale_claims(text)
        if hits:
            stale[name] = hits
    bundle = continue_bundle()
    val = validate_bundle(bundle)
    counts = {}
    for r in rows:
        counts[r["classification"]] = counts.get(r["classification"], 0) + 1
    body = {"canonical": CANONICAL, "inventory": rows, "counts": counts,
            "stale": stale, "continue_bundle": val,
            "arch_state_sha256": hashlib.sha256(
                arch_state_toml().encode()).hexdigest()}
    note = (f"context_reconcile files={len(rows)} counts={counts} "
            f"stale_files={len(stale)} bundle_ok={val['ok']} registry28")
    receipt = gaia_receipt(
        note, prev=prev[:16] if len(prev) >= 16 else "0" * 16,
        prev_256=prev if len(prev) == 64 else None)
    return {**body, "receipt": receipt,
            "close": receipt["close"], "close_256": receipt.get("close_256")}


def inference(context=None):
    r = reconcile({})
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "canonical": CANONICAL,
            "known_context": len(KNOWN_CONTEXT),
            "bundle_files": sorted(continue_bundle()),
            "watts_measured": False}
