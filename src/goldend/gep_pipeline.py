# SPDX-License-Identifier: MIT
"""GEP channel pipeline v2: parse -> per-record trit blocks ->
block-adaptive trit-pack -> descriptive route/horizon abstain ->
scheduler lane dispatch -> GEP layout-bpw objective -> receipt.

Continues pack107 gep_channels + pack108 channel_lane_plan.
Fetch6/Drive17/MemSys5/Omega7/AGI15 registry28; MemSys/Omega clone
gates held (concepts only). Filter rule: route key descriptive only,
never per-row key selection into training/policy. Layout per block by
zero-density (hot i2s_gaia / csr z>0.85 / bitcos z>=0.40 / base243
z<=0.375 hysteresis), exact roundtrip asserted per block. Compute
dispatch T0 stdlib / T1 NumPy-optional / T2 C11-optional labelled by
availability probe only; no daemon, no network, flags false,
model_pull=false, watts_measured=false, no SVD.
"""
from __future__ import annotations
import hashlib, importlib.util, pathlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from .gep_channels import (CHANNELS, parse_channel, trit_signature,
                           channel_route, evolve, COMPUTE_STACKS)
from .stars import pack_layout, unpack_layout
from .fieldcore import tick as fieldcore_tick, status as fieldcore_status
from .stonefield import StoneField, CELLS as STONE_CELLS

DIM = 64
_C11_CANDIDATES = ("kernel/c11/stars_landsea_kernel.c",
                   "kernel/c11/tritpack_pure_dist.c")

def record_blocks(records, dim=DIM):
    """One dim-trit block per non-opaque record (fixed symmetric
    junior_absmean signature transform, same both sides)."""
    blocks = []
    for rec in records:
        if rec.get("opaque"):
            continue
        blocks.append(trit_signature([rec], dim=dim)["trits"])
    return blocks

def pack_blocks(blocks, hot=False):
    """Block-adaptive packing vs each single-layout total, exact."""
    use = "hot" if hot else "cold"
    packed = [pack_layout(b, use_case=use) for b in blocks]
    for b, p in zip(blocks, packed):
        assert unpack_layout(p) == b
    hist = {}
    for p in packed:
        hist[p["format"]] = hist.get(p["format"], 0) + 1
    singles = {}
    for fmt in ("i2s_gaia", "base243", "bitcos", "csr_ternary"):
        singles[fmt] = sum(pack_layout(b, fmt=fmt)["bytes"]
                           for b in blocks)
    adaptive = sum(p["bytes"] for p in packed)
    best_single = min(singles.values()) if singles else 0
    n_trits = sum(len(b) for b in blocks)
    return {"blocks": len(blocks), "dim": len(blocks[0]) if blocks else 0,
            "n_trits": n_trits, "layout_hist": hist,
            "adaptive_bytes": adaptive,
            "adaptive_bpw": round(adaptive * 8 / max(1, n_trits), 4),
            "single_layout_bytes": singles,
            "best_single_bytes": best_single,
            "saving_vs_best_single_frac": round(
                1 - adaptive / best_single, 4) if best_single else 0.0,
            "roundtrip_exact": True,
            "mean_zero_density": round(
                sum(p["zero_fraction"] for p in packed)
                / max(1, len(packed)), 4)}

def compute_dispatch(n_trits, hot=False):
    """Labelled stack pick by workload size; availability probed,
    never assumed. T2 source presence != built/measured here."""
    numpy_ok = importlib.util.find_spec("numpy") is not None
    root = pathlib.Path(__file__).resolve().parents[2]
    c11_src = [c for c in _C11_CANDIDATES if (root / c).exists()
               or (root / "repos/JuniorHome" / c).exists()]
    if hot and n_trits >= 65536:
        pick = "T2_c11_optional" if c11_src else "T1_numpy_optional"
    elif n_trits >= 8192:
        pick = "T1_numpy_optional" if numpy_ok else "T0_stdlib"
    else:
        pick = "T0_stdlib"
    return {"pick": pick, "numpy_available": numpy_ok,
            "c11_sources_present": c11_src,
            "stacks": COMPUTE_STACKS,
            "note": "availability probe only; watts_measured=false"}

def gep_bpw_objective(blocks):
    """GEP evolves bpw(z, energy_frac) on measured block points;
    synthetic-labelled objective, not a learned-model claim."""
    samples = []
    for b in blocks:
        z = sum(1 for t in b if t == 0) / len(b)
        e = sum(1 for t in b if t) / len(b)
        bpw = pack_layout(b)["actual_bpw"]
        samples.append((round(z, 4), round(e, 4), bpw))
    if len(samples) < 4:  # deterministic layout-curve fallback points
        samples += [(z / 10, 1 - z / 10, 2 - z / 10)
                    for z in range(0, 11, 2)]
    gep = evolve(samples, pop=48, gens=40)
    identity_mse = sum((x - t) ** 2 for x, y, t in samples) / len(samples)
    return {"samples": len(samples), "gep": gep,
            "identity_baseline_fitness": round(-identity_mse, 6),
            "label": "synthetic layout-bpw objective, trit constants"}

MCP_TOOLS = [
 {"name": "gep_channel_pipeline", "access": "read_only",
  "transport": "stdio", "bind": "127.0.0.1"},
 {"name": "gep_all_channels", "access": "read_only",
  "transport": "stdio", "bind": "127.0.0.1"},
 {"name": "fieldcore_tick", "access": "read_only",
  "transport": "stdio", "bind": "127.0.0.1"},
 {"name": "stonefield_pack", "access": "read_only",
  "transport": "stdio", "bind": "127.0.0.1"},
 {"name": "scheduler_channel_lanes", "access": "read_only",
  "transport": "stdio", "bind": "127.0.0.1"},
]

def mce_mcp_surface(sig_trits, blocks, channel="fetch", prev="0" * 16):
    """JuniorMCE (Mesh x Compute x Envelope) + MCP stdio registry +
    FieldCore tick + StoneField96 seeded from channel signature.
    Read-only, loopback, socket=false, no daemon started."""
    energies = [sum(1 for t in b if t) / max(1, len(b)) for b in blocks]
    fc = fieldcore_tick(energies or [0.0], runtime="os",
                        pin=f"gep:{channel}", prev=prev)
    sf = StoneField()
    cells = list(sig_trits) + [sig_trits[i % len(sig_trits)]
                               for i in range(STONE_CELLS - len(sig_trits))]
    for i, t in enumerate(cells[:STONE_CELLS]):
        sf.set(i, t)
    return {
        "junior_mce": {"mesh": "channel_lane_plan 22 lanes guard-first",
                       "compute": "T0/T1/T2 dispatch labelled",
                       "envelope": "land L0+L1 sea L0+L1-optional trit L3"},
        "mcp": {"transport": "stdio", "bind": "127.0.0.1",
                "socket": False, "tools": MCP_TOOLS,
                "write_tools": []},
        "fieldcore": {"status": fieldcore_status(), "tick": fc},
        "stonefield": {"cells": STONE_CELLS, **sf.pack()},
    }

def channel_pipeline(channel="fetch", fmt="text",
                     payload="juniorhome trit pack\nfetch drive memsys omega agi",
                     hot=False, prev="0" * 16):
    from .scheduler_design import CHANNEL_LANES, LANES
    recs = parse_channel(channel, fmt, payload)
    blocks = record_blocks(recs)
    if not blocks:
        raise ValueError("no non-opaque records to pack")
    packing = pack_blocks(blocks, hot=hot)
    sig = trit_signature(recs)
    route = channel_route(sig["trits"])
    lanes = CHANNEL_LANES[channel]
    note = (f"gep_pipeline {channel}/{fmt} blocks={packing['blocks']} "
            f"adaptive={packing['adaptive_bytes']}B "
            f"bpw={packing['adaptive_bpw']} lanes={','.join(lanes)} "
            f"gates held")
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "channel": channel,
            "channel_meta": CHANNELS[channel], "records": len(recs),
            "packing": packing, "signature": sig, "route": route,
            "lanes": lanes, "lane_times": [LANES[n][0] for n in lanes],
            "compute": compute_dispatch(packing["n_trits"], hot=hot),
            "mce_mcp": mce_mcp_surface(sig["trits"], blocks, channel, prev),
            "gep_bpw": gep_bpw_objective(blocks),
            "memsys_gate": "concepts only, clone not read/processed/edited",
            "omega_gate": "concepts only, repo not read/processed/edited",
            "watts_measured": False,
            "receipt": gaia_receipt(note, prev, sig["i2s_hex"])}

def all_channels(prev="0" * 16):
    """Deterministic per-channel smoke payloads in allowed formats."""
    payloads = {
        "fetch": ("jsonl", '{"text":"trit mesh fetch","q":1.8}\n'
                           '{"text":"offline gaia bridge","q":0.4}'),
        "drive": ("csv", "x,y,speed\n0,5,1.0\n1,5.1,0.5\n2,4.9,-0.5"),
        "memsys": ("jsonl", '{"wing":"notes","ham":12}\n'
                            '{"wing":"notes","ham":30}'),
        "omega": ("json", '[{"job":"dash-viewport","dry":true},'
                          '{"job":"gaia-spine","dry":true}]'),
        "agi": ("json", '[{"port":"companion","pull":false},'
                        '{"port":"stock","pull":false}]'),
    }
    out = {ch: channel_pipeline(ch, fmt, pay, prev=prev)
           for ch, (fmt, pay) in payloads.items()}
    total_adaptive = sum(v["packing"]["adaptive_bytes"]
                         for v in out.values())
    total_best = sum(v["packing"]["best_single_bytes"]
                     for v in out.values())
    return {"channels": out, "total_adaptive_bytes": total_adaptive,
            "total_best_single_bytes": total_best,
            "all_roundtrip_exact": all(
                v["packing"]["roundtrip_exact"] for v in out.values()),
            "gates_held": ["memsys_clone", "omega_repo"]}

def inference(prev="0" * 16):
    return channel_pipeline(prev=prev)
