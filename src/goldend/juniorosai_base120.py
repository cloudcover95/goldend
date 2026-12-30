# SPDX-License-Identifier: MIT
"""juniorosai_base120 — disposition of the unslotted active
toggles found in JuniorHome .trit/mcp.toml (lines 98-109):
juniorastra, juniornavmesh, juniorxr, junioros, osai,
juniorstonefield. None holds a registry slot; mcp.toml marked
them active anyway. This module is the base juniorosai
function/core registry that gives each name an honest home:

- osai: the protocol core itself (goldend-osai-omega/1) — base
  function, not a module slot.
- junioros: OS-plane base (JuniorOS29 family in ecosystem
  accounting) — base core, slot held by JuniorHome.
- juniorstonefield: COMPONENT of SceneForge/Omega (StoneField
  12x8 cold anchor) — never a slot; surfaces via sceneforge.
- juniorastra / juniornavmesh / juniorxr: spatial functions
  applied as INFERENCE in web3node (terrain binning, navmesh
  pathing, sensing frames) — pin:probe-only until parity +
  Cloud approval, per mcp.toml registry_slot_for_peers=false.

Ports (numeric surfaces, from the Links tab table):
F16 comparison surface only, never storage; F32 accumulator /
scale side only; F64 audit/reference only, never in the
scoring path; base dims: dim64 canonical route space, I2_S
2 bits/trit, base243 5 trits/byte. star-var-floatmat stays an
isolated teacher reference (Web3Node exception), F32-class,
barred from scoring.
"""
from __future__ import annotations

BASES = {
    "osai": ("base_core", "protocol core goldend-osai-omega/1; gates + Flagstaff"),
    "junioros": ("base_core", "OS plane base; JuniorOS family, slot held by JuniorHome"),
    "juniorstonefield": ("component", "StoneField 12x8 cold anchor inside SceneForge/Omega"),
    "juniorastra": ("web3node_inference", "DEM/terrain rail -> StoneField binning; usgs_fetch=false"),
    "juniornavmesh": ("web3node_inference", "deterministic navmesh pathing over trit cost grid"),
    "juniorxr": ("web3node_inference", "spatial sensing frames -> junior_absmean trit filter"),
}
PORTS = {
    "F16": "comparison_only", "F32": "accumulator_only",
    "F64": "audit_reference_only", "dim": 64,
    "i2s_bits_per_trit": 2, "base243_trits_per_byte": 5,
    "floatmat_teacher": "isolated_reference_never_scoring",
}

def disposition(name):
    return BASES.get(name, ("unknown", "not a juniorosai base name"))

def juniorosai_base120_status(prev="7d3188c2d017928f"):
    return {"slice": "juniorosai_base120", "prev_pack_close": prev,
            "bases": {k: v[0] for k, v in BASES.items()},
            "ports": PORTS, "registry_slots_granted": 0,
            "flags": {"usgs_fetch": False, "fetch": False, "train": False}}
