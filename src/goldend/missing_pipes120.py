# SPDX-License-Identifier: MIT
"""missing_pipes120 — the ecosystem pipe map and its gaps.

A pipe = a declared connection between a registry module and
a surface (MCP, GEP, UI status endpoint, in-tree binding,
variant pipe file). Audited 2026-12-30 against the JuniorHome
clone pin_registry.toml (28 slots, interfaces + bindings),
the live endpoint census (50 /api routes), mcp.toml, and the
goldend GEP/MCP surfaces. Gaps found:

1. config/variant_pipes.toml — mcp.toml [registry] declares
   variant_pipes_path; the file does not exist. Declared
   pipe, absent target.
2. Per-module status endpoints — the desktop pair fetches
   /api/<slug>/status for all 28 modules; the live surface
   exposes ZERO per-module endpoints (subsystem endpoints
   only: /api/mce/status, /api/registry/modules, ...). All
   28 module Refresh pipes are unbacked; compiled fallback
   covers them, now labelled in the UI pipe map.
3. MCP interface declared on 3/28 registry modules
   (JuniorHome, BitNet-mlx, JuniorCoach). GEP pipes five
   modules (Fetch6 MemSys5 Omega7 Drive17 AGI15) that the
   registry does not declare an mcp interface for — the
   declaration lags the pipe. JuniorMCE stdio serves
   FieldCore/StoneField components (no slot) read-only.
4. Binding collisions: kernel/engines/omni_svd_tda.py is
   the in_tree_binding for BOTH slot2 BitNet-mlx and slot5
   JuniorMemSys (a legacy SVD-named engine — see
   SVD_REDUNDANCY120); ports/osai/catalogue.py binds five
   slots (8, 18, 19, 21, 22); kernel/ui/envelope_parity.py
   binds three (26, 27, 28). Shared pipes, not module pipes.
5. companion_overlay = "JuniorLLM" is declared in
   pin_registry.toml; the overlay is absent (slot=None).
   A declared pipe to an absent module — labelled, never
   invented.
6. mcp.toml [active_modules] toggles six unslotted names
   (juniorosai_base120 dispositions); the toggle pipe has
   no registry target.

By-design non-gaps: JuniorCloud (slot24, profile-readme)
and JuniorSolana (slot25, archive-only) carry no
in_tree_binding — that is their registry state, not a
missing pipe.
"""
from __future__ import annotations

CLOSED = [
    ("mcp_declaration", "CLOSED 2026-12-30 (JuniorHome 53756bec): mcp interface declared on the five GEP-piped modules (JuniorMemSys5, JuniorFetch6, JuniorOmega7, AGI_SDK15, JuniorDrive17); declaration now matches the pipe, 8/28 declared"),
    ("binding_collision_svd", "CLOSED 2026-12-30 (53756bec): omni_svd_tda.py has one owner (slot2 BitNet-mlx, binding_role=owner); slot5 JuniorMemSys carries shared_binding + role, no double claim"),
    ("binding_collision_catalogue", "CLOSED 2026-12-30 (53756bec): catalogue.py owner = slot8 JuniorEngrTools; slots 18/19/21/22 carry shared_binding + role (catalogue probe surface)"),
    ("binding_collision_envelope", "CLOSED before this patch: live main registry already binds slots 26/27/28 to landsea/goldend files; the envelope_parity collision existed only in the pinned clone registry"),
    ("mcp_toggles_unslotted", "CLOSED 2026-12-30 (53756bec): the seven names left [active_modules]; [bases] section carries the juniorosai_base120 dispositions, juniorllm = companion_overlay_declared_artifact_absent; no slots granted"),
    ("variant_pipes_file", "CLOSED 2026-12-30: config/variant_pipes.toml created on JuniorHome main (STARS variants, hysteresis band, silent_default=false)"),
    ("module_status_endpoints", "CLOSED 2026-12-30: 28/28 per-module status endpoints live in kernel/ui/desktop_server.py (df1d8f13)"),
    ("companion_overlay", "SPEC CLOSED 2026-12-30: overlay121 manifest/mount/verify + UI admin panel; artifact itself still absent (slot=None) - tracked in CLOSED as spec, state absent in fullstack matrix"),
]
MISSING = []
NON_GAPS = ["JuniorCloud profile (slot24)", "JuniorSolana archive (slot25)"]

def missing_pipes120_status(prev="7d3188c2d017928f"):
    return {"slice": "missing_pipes120", "prev_pack_close": prev,
            "missing": [k for k, _ in MISSING],
            "closed": [k for k, _ in CLOSED], "non_gaps": NON_GAPS,
            "modules": 28, "mcp_declared": 8, "module_endpoints_live": 28}
