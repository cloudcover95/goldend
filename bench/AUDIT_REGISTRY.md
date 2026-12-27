# JuniorHome live modules vs registry — audit 2026-12-25

Protocol goldend-osai-omega/1. Registry: catalog/repos.json, 25 public +
JuniorLLM private companion overlay (engine-overlay, not cloned).

## Counts
- pin:live 19 · cooling 2 (JuniorPiPython, JuniorPiThon) · probe-only 1
  (crispy-mouse) · gated 1 (FrameForge) · do-not-build 2
  (JuniorCloud profile, JuniorSolana archived)
- Live with in-tree JuniorHome binding file: 16/19
- Remainder live (keyword/sibling-only binding): BitNet-mlx
  (dir = sibling src/bitnet_mlx/core/trit_pack_front.py), JuniorEngrTools
  (fea calculators bom inventory), JuniorPoker (127.0.0.1 sha3-256 holdem)
- Core: JuniorHome, BitNet-mlx, FrameForge2D, JuniorCoach,
  JuniorMemSys-Suite, JuniorFetch, JuniorLLM

## In-tree trees (py files / advance_* seals)
web3node 810/344 · scripts 1021/610 · ports 148 · src 145 · kernel 84 ·
packs 39 · native 33 · brain 9 · junioros 4 · trit_mcp 3 (duplicate of
kernel/trit_mcp) · BitNet-Intel 2 · catalog 2 · app/cad/surfaces/blender_ext 1
Non-registry trees: app, blender_ext, cad, catalog, junioros, native,
packs, surfaces, trit_mcp. Advance seals are 954/2624 py files (36%).

## Bridge built
ports/workflows/tri_pack_bridge.py (JuniorHome, branch phoenix/prod-20261225):
audit_registry() + bridge_remainder() — each remainder module gets
text_to_fieldcore_vec -> Winsor-P95 junior_absmean I2_S pack -> stellation
vault smash (10 stellations, TOP3 triad) -> web3node viewports -> Goldend
hash-seal receipt close (mint flag stays false; sealing only, no chain).
Selftest: live 19, bound 16, remainder 3 bridged, chain_tip
1f86d3bc2b246c2f, chain_verified true, deterministic tip. Tests 3/3.
