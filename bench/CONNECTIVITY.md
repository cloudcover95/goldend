# JuniorCloud cross-repo import graph — audit A, 2026-12-26

Protocol goldend-osai-omega/1, rate 0.05, mint/fetch flags false, loopback only.
Method: AST parse of all Python under ~/workspace/juniorcloud/repos (25 repos);
cross-repo edge = absolute import whose top-level module is uniquely provided
(root/src/lib package/module or repo slug) by another repo, plus special-cased
web3node/juniorhome (provided in multiple trees). Stdlib/generic names
(math/kernel/ports/ledger/utils/config/core/main/jc_omni/...) excluded —
jc_omni/math etc. are vendored/stdlib, not sibling edges. Guarded = in try/except.
Sibling-like missing = junior*/trit*/gaia*/bitnet*/frameforge*/web3node/
stocksnode/crispy* provided by no repo, rechecked vs every in-tree stem.
Re-run of 2026-12-25 audit: edges unchanged, surfaces improved (see below).

## Numbers
- Repos 25 · .py files 3793 (was 3755) · parse failures 0 · import statements 15299
- Cross-repo edges: 12 distinct (src,dst,module), 10 repo pairs, 69 occurrences
- Guarded 37/69 (54%); unguarded 32/69
- Sources 6/25, targets 6/25, isolated 14/25: AGI_SDK, FrameForge, FrameForge2D,
  JuniorCloud, JuniorCoach, JuniorDrive, JuniorEngrTools, JuniorFetch,
  JuniorOmega, JuniorPiPython, JuniorPiThon, JuniorPython-Suite, JuniorSOL,
  JuniorSolana (JuniorCloud/JuniorSolana profile/archived, 0 .py — expected)
- Sibling-like missing unguarded: 175 occ, 171 intra-repo stem (sys.path-style,
  not broken), 4 truly absent. Guarded: 20 occ, 4 intra, 16 truly absent.
- Dynamic/path refs to sibling names (sys.path/Path/subprocess/importlib): 329,
  mostly JuniorHome->web3node 237, JuniorHome->JuniorCloud 79 (in-tree trees).

## Matrix (occurrences; . = none)
Legend: R1=AGI_SDK, R2=BitNet-mlx, R3=FrameForge, R4=FrameForge2D, R5=JuniorAGI_SDK, R6=JuniorClimbs, R7=JuniorCloud, R8=JuniorCoach, R9=JuniorDrive, R10=JuniorEngrTools, R11=JuniorFetch, R12=JuniorHome, R13=JuniorMemSys-Suite, R14=JuniorOmega, R15=JuniorPiPython, R16=JuniorPiThon, R17=JuniorPoker, R18=JuniorPython-Suite, R19=JuniorQuant, R20=JuniorSOL, R21=JuniorSolana, R22=JuniorStock, R23=crispy-mouse, R24=stocksnode, R25=web3node

| src\dst | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 | R9 | R10 | R11 | R12 | R13 | R14 | R15 | R16 | R17 | R18 | R19 | R20 | R21 | R22 | R23 | R24 | R25 | out |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 AGI_SDK | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R2 BitNet-mlx | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R3 FrameForge | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R4 FrameForge2D | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R5 JuniorAGI_SDK | . | . | . | . | . | . | . | . | . | . | . | . | 6 | . | . | . | . | . | . | . | . | . | . | . | . | 6 |
| R6 JuniorClimbs | . | . | . | . | . | . | . | . | . | . | . | 2 | . | . | . | . | . | . | . | . | . | . | . | . | . | 2 |
| R7 JuniorCloud | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R8 JuniorCoach | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R9 JuniorDrive | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R10 JuniorEngrTools | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R11 JuniorFetch | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R12 JuniorHome | . | 10 | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 6 | . | 2 | . | . | . | . | . | 20 | 38 |
| R13 JuniorMemSys-Suite | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R14 JuniorOmega | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R15 JuniorPiPython | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R16 JuniorPiThon | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R17 JuniorPoker | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R18 JuniorPython-Suite | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R19 JuniorQuant | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R20 JuniorSOL | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R21 JuniorSolana | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| R22 JuniorStock | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 11 | . | . | . | . | . | 2 | 13 |
| R23 crispy-mouse | . | 1 | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 1 |
| R24 stocksnode | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 9 | . | . | . | . | . | . | 9 |
| R25 web3node | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | . | 0 |
| **in** | 0 | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 6 | 0 | 0 | 0 | 6 | 0 | 22 | 0 | 0 | 0 | 0 | 0 | 22 | 69 |

## Edges (src -> dst, module, occ, guarded, verdict)
| src | dst | module | occ | guarded | verdict |
|---|---|---|---|---|---|
| JuniorHome | web3node | web3node | 19 | 3 | SHADOW: in-tree JuniorHome/web3node/, not sibling checkout |
| JuniorHome | BitNet-mlx | bitnet_mlx | 10 | 10 | BROKEN-GUARDED: core.trit_pack_4b, templates.recipe_engine, quantization.manifold_quantizer, inference.ternary_pipeline, compute.tri_state_router absent under src/bitnet_mlx/ (has core/trit_pack_front.py, inference/engine.py, inference/mcp_server.py, core/gaia_receipt.py). HOME=/tmp import FAIL verified |
| JuniorStock | JuniorQuant | trit_side_commit | 11 | 11 | VENDORED: quant/forecasting/ copy, md5 differs from JuniorQuant/src/ (drift) |
| stocksnode | JuniorQuant | trit_side_commit | 9 | 9 | VENDORED: src/stocksnode/core/ copy, md5 differs from both others (3-way drift) |
| JuniorHome | JuniorPoker | juniorpoker | 6 | 0 | RESOLVES: sys.path probe ../JuniorPoker; HOME=/tmp juniorpoker.table OK |
| JuniorAGI_SDK | JuniorMemSys-Suite | junior_memsys_suite | 6 | 0 | TARGET EXISTS (junior_memsys_suite/core/palace.py at repo root, not src/), unguarded, no path probe; fails unless MemSys root on path/installed |
| JuniorClimbs | JuniorHome | juniorhome | 2 | 2 | TARGET EXISTS (src/juniorhome/smart_llm_router.py), guarded; HOME=/tmp fails on missing pyarrow (env) |
| JuniorHome | web3node | web3_receipt | 1 | 0 | SHADOW/intra |
| JuniorHome | JuniorQuant | winsor_clip | 1 | 0 | RESOLVES with JuniorQuant/src on path; HOME=/tmp OK verified |
| JuniorHome | JuniorQuant | juniorquant | 1 | 1 | BROKEN-GUARDED: no juniorquant pkg (src/jc_quant); import FAIL verified |
| JuniorStock | web3node | web3node | 2 | 0 | BROKEN unguarded: web3node.tda_mesh / rsvd_metal provided nowhere at that path |
| crispy-mouse | BitNet-mlx | bitnet_mlx | 1 | 1 | BROKEN-GUARDED: inference.ternary_pipeline absent from package |

Net: genuinely resolving sibling = juniorpoker 6 (+winsor_clip 1 path-helped);
target-exists env/path-blocked 8; vendored 20; in-tree shadow 20;
broken-guarded 12; broken-unguarded 2. Connectivity is copy/shadow, not import.

## Truly absent
- Unguarded (4): junior_bitnet.* (JuniorLLM overlay, absent by design)
  JuniorHome/scripts/winsor_prod.py:13, trit_bench_prod.py:7,
  trit_research_prod.py:7; junior_agi_sdk.core JuniorPiPython/integration/agi_sdk.py:3
  (no such package; JuniorAGI_SDK provides src/junioragi — stale name).
- Guarded (16): junior_bitnet.* x9 (JuniorEngrTools 5, JuniorMemSys-Suite 3,
  JuniorOmega 1, JuniorHome osai_prod 1 — recount 10 incl. above classes),
  junior_agi_sdk.* x3 JuniorPiPython bridges, triton/triton.language x2
  (third-party, fine), bitnet_pq.chain x1. Safe degradation by design.
- bitnet.* in JuniorPiPython resolves intra-repo (namespace pkg, no __init__).

## Surfaces per repo (files containing pattern)
| repo | mcp | receipt/close | pin_status | lean_read | gaia_receipt | 127.0.0.1 | 0.0.0.0 | CORS* | hardcoded /Users|/home |
|---|---|---|---|---|---|---|---|---|---|
| AGI_SDK | 0 | 1 | 1 | Y | Y | 11 | 0 | 0 | 0 |
| BitNet-mlx | 2 | 1 | 1 | Y | Y | 35 | 2 | 0 | 1 |
| FrameForge | 0 | 0 | 0 | - | - | 3 | 0 | 0 | 0 |
| FrameForge2D | 0 | 1 | 2 | - | - | 3 | 0 | 0 | 0 |
| JuniorAGI_SDK | 0 | 1 | 1 | Y | Y | 13 | 2 | 0 | 3 |
| JuniorClimbs | 0 | 0 | 0 | Y | - | 1 | 2 | 2 | 0 |
| JuniorCloud | 0 | 0 | 0 | - | - | 0 | 0 | 0 | 0 |
| JuniorCoach | 0 | 1 | 1 | Y | Y | 4 | 1 | 0 | 0 |
| JuniorDrive | 0 | 1 | 2 | Y | Y | 1 | 0 | 0 | 0 |
| JuniorEngrTools | 0 | 1 | 4 | Y | Y | 7 | 1 | 0 | 0 |
| JuniorFetch | 0 | 0 | 0 | Y | - | 0 | 0 | 0 | 0 |
| JuniorHome | 31 | 66 | 10 | Y | Y* | 1366 | 183 | 1 | 7 |
| JuniorMemSys-Suite | 1 | 0 | 0 | Y | - | 10 | 1 | 0 | 0 |
| JuniorOmega | 0 | 1 | 3 | Y | Y | 2 | 1 | 1 | 0 |
| JuniorPiPython | 0 | 0 | 0 | Y | - | 1 | 0 | 0 | 0 |
| JuniorPiThon | 0 | 0 | 0 | Y | - | 1 | 1 | 0 | 0 |
| JuniorPoker | 0 | 0 | 0 | Y | - | 3 | 0 | 0 | 0 |
| JuniorPython-Suite | 0 | 1 | 1 | Y | Y | 3 | 2 | 0 | 0 |
| JuniorQuant | 0 | 2 | 1 | Y | Y | 18 | 0 | 0 | 0 |
| JuniorSOL | 0 | 1 | 1 | Y | Y | 3 | 0 | 0 | 0 |
| JuniorSolana | 0 | 0 | 0 | - | - | 0 | 0 | 0 | 0 |
| JuniorStock | 1 | 3 | 1 | Y | Y | 20 | 0 | 0 | 0 |
| crispy-mouse | 0 | 0 | 0 | - | - | 11 | 0 | 0 | 0 |
| stocksnode | 0 | 5 | 1 | Y | Y | 16 | 7 | 0 | 1 |
| web3node | 1 | 2 | 1 | Y | Y | 25 | 5 | 2 | 1 |

*JuniorHome gaia = kernel/trit_mcp/gaia_receipt_emitter.py.
- Registry binding: only JuniorHome has .trit/{mcp,pin_core}.toml +
  catalog/repos.json + config/pin_registry.toml (verified). pin_status text
  now in 15/25 repos (was 7).
- MCP: JuniorHome 31, BitNet-mlx 2, JuniorMemSys-Suite/JuniorStock/web3node 1
  each; 20/25 none.
- gaia_receipt*.py: 14/25 (was 5). Absent: FrameForge, FrameForge2D,
  JuniorClimbs, JuniorCloud, JuniorFetch, JuniorMemSys-Suite, JuniorPiPython,
  JuniorPiThon, JuniorPoker, JuniorSolana, crispy-mouse.
- lean_read.py: 20/25 (was 18). Absent FrameForge, FrameForge2D, JuniorCloud,
  JuniorSolana, crispy-mouse (2 do-not-build, 3 live gaps).
- Selftest/test files: absent JuniorCloud, JuniorPiPython, JuniorPiThon,
  JuniorSolana, crispy-mouse (by name pattern).

## Security / bind notes (locations only, no values)
- 0.0.0.0: JuniorHome 183 files (mostly advance_* seals asserting rejection,
  not live binds). Executable-looking elsewhere: JuniorClimbs main/backend,
  JuniorAGI_SDK ui servers, JuniorEngrTools legacy_desk, stocksnode 7 files,
  web3node 5. JuniorStock now 0, JuniorQuant 0.
- CORS wildcard: JuniorOmega/omega_orchestrator.py:11, JuniorClimbs/main.py:61
  + backend/main.py:74, web3node/JuniorCloud_Omni/run_amr_m4.py:77,
  run_jcllc_node.py:289,292. stocksnode/run_node.py:14 now loopback-restricted
  origins (fixed since 2026-12-25).
- Hardcoded home paths: JuniorAGI_SDK 3 files, JuniorHome 7, BitNet-mlx 1,
  stocksnode 1, web3node 1 (locations in prior audit; unchanged class).
- Secrets (location only): JuniorCoach/backend/auth.py hardcoded credential
  comparison; JuniorClimbs/test_posGemini.py + tests/ copy basic-auth tuple.
  Regex api_key/secret/password literal assignment: 0 hits elsewhere.

## Verification / breaks
HOME=/tmp: juniorpoker.table OK, winsor_clip OK (PYTHONPATH=JuniorQuant/src);
bitnet_mlx.core.trit_pack_4b FAIL, juniorquant FAIL (absent);
juniorhome.smart_llm_router FAIL pyarrow (env).
Breaks to fix (not fixed — audit-only + containment, no commits): 
1) bitnet_mlx submodule names stale in 11 guarded call sites — add bridge
   modules or rename imports to trit_pack_front/engine.
2) JuniorStock->web3node.tda_mesh/rsvd_metal unguarded broken — guard or vendor.
3) junior_bitnet unguarded x3 + junior_agi_sdk.core unguarded x1 — wrap in try.
4) trit_side_commit 3-way drift — single source + hash check.
5) lean_read/gaia_receipt gaps in FrameForge/FrameForge2D/crispy-mouse.
Audit-only: only this file written. No commit/push/network/installs.
