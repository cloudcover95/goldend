# SPDX-License-Identifier: MIT
"""STARS x JuniorHome ecosystem aligned with GEP x goldend (pack110).

One deterministic alignment surface joining:
- STARS (pack97-102): stellation variants, layout router, energy
  prune, Land hub x Sea spokes, L0-L5 layers, registry28.
- JuniorHome ecosystem: goldend MODULE_MAP planes/layers, desktop
  read-only status routes, scheduler 22 lanes, context_reconcile
  CANONICAL invariants.
- GEP x goldend (pack107-109): Fetch6/Drive17/MemSys5/Omega7/AGI15
  parsing channels -> block-adaptive trit-pack -> JuniorMCE/MCP
  read-only -> FieldCore/StoneField, GEP trit-constant objective.

Alignment is audited, not asserted: channel slots vs CANONICAL,
layout-router agreement across a zero-density grid, ecosystem map
coverage of every referenced module, filter-rule + security gates,
exact prune false-negatives vs brute force on a skewed arena.
Filter rule holds (symmetric transform, soft weights, horizon
abstain; never per-row key selection). MemSys/Omega clone gates
held, concepts only. No daemon/network/model pull, flags false,
watts_measured=false, no SVD, ternary never on secret material.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from .stars import (REGISTRY, LAYERS, SPOKES, VARIANTS, choose_layout,
                    pack_layout, prune_scan, verify_bundle,
                    variant_drift)
from .stellation import TOP3_TRIAD, signal_wave
from .gep_channels import CHANNELS, COMPUTE_STACKS
from .gep_pipeline import MCP_TOOLS, pack_blocks, compute_dispatch
from .context_reconcile import CANONICAL
from .scheduler_design import CHANNEL_LANES, LANES
from .ecosystem import MODULE_MAP

# STARS layer -> JuniorHome ecosystem modules that own it locally.
STARS_HOME_LAYERS = {
 "L0_kernel_confinement": ["security", "fieldcore", "rails"],
 "L1_ipc_transport": ["gep_pipeline", "scheduler_design", "packaging"],
 "L2_trit_pack_native": ["stars", "trit_filter", "packers",
                         "converters", "layered_compute"],
 "L3_stellation_inference": ["stars", "stellation", "kinship16",
                             "across_matrix", "model_cooperation"],
 "L4_swarm_filtering": ["constellation", "context_culler",
                        "drive_sim_filter", "gep_channels",
                        "gep_pipeline", "scheduler_design"],
 "L5_signing_receipts": ["security", "context_reconcile", "core",
                         "ecosystem"],
}
# GEP channel -> goldend module surface (concepts-only where gated).
GEP_GOLDEND_CHANNELS = {
 "fetch": ["fetch", "gep_channels", "gep_pipeline"],
 "drive": ["drive", "drive_sim_filter", "gep_pipeline"],
 "memsys": ["memsys_infer", "context_culler", "gep_channels"],
 "omega": ["omega", "junioragi", "gep_channels"],
 "agi": ["agi", "junioragi", "model_cooperation", "gep_pipeline"],
}
DESKTOP_ROUTES = ["/api/stars/status", "/api/gep-channels/status",
                  "/api/gep-pipeline/status", "/api/scheduler/status",
                  "/api/stars-home-gep/status"]
LAYOUT_GRID = [round(i / 20, 2) for i in range(21)]

def layout_agreement():
    """STARS choose_layout vs GEP pack_blocks on synthetic dim64
    blocks spanning the z grid: same format choice per block."""
    rows, agree = [], 0
    for z in LAYOUT_GRID:
        zeros = round(z * 64)
        block = [0] * zeros + [1, -1] * ((64 - zeros) // 2)
        block = (block + [1])[:64]
        want = choose_layout(sum(1 for t in block if t == 0) / 64)
        got = pack_blocks([block])
        fmt = next(iter(got["layout_hist"]))
        ok = fmt == want["format"] and got["roundtrip_exact"]
        agree += ok
        rows.append({"z": round(sum(1 for t in block if t == 0) / 64, 4),
                     "stars_format": want["format"], "gep_format": fmt,
                     "bytes": got["adaptive_bytes"], "agree": ok})
    return {"grid": rows, "agree": agree, "of": len(rows),
            "all_agree": agree == len(rows)}

def prune_exactness():
    """Energy-bound prune vs brute force, skewed arena (labelled)."""
    query = [1] * 24 + [-1] * 8 + [0] * 32
    rows = []
    for r in range(256):
        nz = 2 + (r * 37) % 39
        row = [0] * 64
        for j in range(nz):
            row[(r * 13 + j * 7) % 64] = 1 if (j + r) % 3 else -1
        rows.append(row)
    theta = 14
    scan = prune_scan(query, rows, theta)
    brute = {i for i, r in enumerate(rows)
             if sum(a * b for a, b in zip(query, r)) >= theta}
    kept = {k["idx"] for k in scan["kept"] if k["dot"] >= theta}
    return {"rows": len(rows), "theta_dot": theta,
            "pruned": scan["pruned"],
            "prune_frac": round(scan["pruned"] / len(rows), 4),
            "false_negatives": len(brute - kept),
            "exact": brute == kept, "label": "synthetic skewed arena"}

def alignment_matrix():
    channels = {}
    for name, meta in CHANNELS.items():
        channels[name] = {
            "slot": meta["slot"], "plane": meta["plane"],
            "formats": meta["formats"], "gate": meta["gate"],
            "lanes": CHANNEL_LANES[name],
            "lane_times": [LANES[n][0] for n in CHANNEL_LANES[name]],
            "goldend_modules": GEP_GOLDEND_CHANNELS[name],
            "canonical_slot_ok":
                CANONICAL["gep_channels"][name] == meta["slot"]}
    return {
        "registry": REGISTRY,
        "stars_layers": {k: {"desc": LAYERS[k], "home_modules": v}
                         for k, v in STARS_HOME_LAYERS.items()},
        "variants": list(VARIANTS), "top3": list(TOP3_TRIAD),
        "spokes": SPOKES, "channels": channels,
        "compute_stacks": COMPUTE_STACKS,
        "compute_dispatch": compute_dispatch(65536, hot=True),
        "mcp_tools": MCP_TOOLS, "mcp_write_tools": [],
        "desktop_routes": DESKTOP_ROUTES,
        "filter_rule": "symmetric transform, soft weights, horizon "
                       "abstain; never per-row key selection",
        "security": "close_256 chain, close16 alias only, fleet_bundle "
                    "HMAC operator key, secret_material no ternary",
        "gates_held": CANONICAL["gates_held"],
    }

def audit():
    m = alignment_matrix()
    referenced = set()
    for v in STARS_HOME_LAYERS.values():
        referenced.update(v)
    for v in GEP_GOLDEND_CHANNELS.values():
        referenced.update(v)
    unmapped = sorted(referenced - set(MODULE_MAP))
    lay = layout_agreement()
    prune = prune_exactness()
    drift = variant_drift(signal_wave("web3node"))
    bundle_unsigned = verify_bundle({"close_256": "ab" * 32},
                                    trusted=False)
    checks = {
        "registry28": REGISTRY["slots"] == 28
                      and REGISTRY["pin_live"] == 22
                      and CANONICAL["registry_slots"] == 28,
        "channel_slots_canonical": all(
            c["canonical_slot_ok"] for c in m["channels"].values()),
        "referenced_modules_mapped": not unmapped,
        "layout_router_agrees": lay["all_agree"],
        "prune_exact_zero_fn": prune["exact"]
                               and prune["false_negatives"] == 0,
        "floatmat_teacher_only": drift["star-var-floatmat"]
                                 ["teacher_only"] is True,
        "unsigned_bundle_rejected": bundle_unsigned["ok"] is False,
        "mcp_read_only": m["mcp_write_tools"] == []
                         and all(t["access"] == "read_only"
                                 for t in MCP_TOOLS),
        "flags_false": not any(v for k, v in FLAGS.items()
                               if k != "svd_removed")
                       and FLAGS.get("svd_removed") is True,
        "ecosystem_current": CANONICAL["ecosystem_modules"]
                             == len(MODULE_MAP),
    }
    return {"ok": all(checks.values()), "checks": checks,
            "unmapped_referenced": unmapped,
            "layout_agreement": {k: lay[k] for k in
                                 ("agree", "of", "all_agree")},
            "prune": prune, "variant_drift": drift,
            "matrix": m}

def inference(prev="0" * 16):
    a = audit()
    note = (f"stars_home_gep align ok={a['ok']} ecosystem64 "
            f"layout {a['layout_agreement']['agree']}/"
            f"{a['layout_agreement']['of']} prune_fn "
            f"{a['prune']['false_negatives']} registry28 gates held")
    r = gaia_receipt(note, prev,
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": CANONICAL["ecosystem_modules"],
            "audit_ok": a["ok"], "checks": a["checks"],
            "layout_agreement": a["layout_agreement"],
            "prune": a["prune"], "matrix": a["matrix"],
            "watts_measured": False, "receipt": r, "close": r["close"]}

if __name__ == "__main__":
    import json, sys
    r = inference(); print(json.dumps(r, indent=1))
    sys.exit(0 if r["audit_ok"] else 1)
