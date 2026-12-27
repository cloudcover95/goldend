# JuniorCloud naming conventions (registry-adjacent)

Source of truth: JuniorHome/catalog/repos.json + config/pin_registry.toml +
.trit/mcp.toml + .trit/pin_core.toml, protocol goldend-osai-omega/1.

## Registry entry shape
slot (int, 1..25) · name · role · runtime · image · pin_status · visibility · dir
- runtime: os | vault | notes | media | cad | stock (Flagstaff planes)
- image: lean (6) | full (17) | meta (1) | archive (1)
- pin_status: pin:live (19) | pin:cooling (2) | pin:probe-only (1) |
  pin:gated (1) | pin:profile-do-not-build | pin:archived-do-not-build
- core_tags: proto:goldend-osai-omega-1, math:winsor-p95-trit-i2s,
  tier:t0-t1-t2, net:loopback-127-0-0-1, mesh:gaia-jsonl,
  pq:hashlib-now-mlkem-false, iface:linux618-cli-mcp, git:additive-no-actions

## Repo slugs
Default Junior<PascalCase>: JuniorHome, JuniorOmega, JuniorMemSys-Suite,
JuniorPython-Suite, JuniorAGI_SDK. Sanctioned exceptions: BitNet-mlx,
FrameForge2D, FrameForge, AGI_SDK, JuniorSOL, lowercase node services
(web3node, stocksnode), kebab input layer (crispy-mouse).
Candidate slot 26: JuniorLandSea (media, pin:probe-only) — not bold-summit-wood-quiet.

## Files (JuniorHome, 2624 .py measured)
snake_case modules (1155) · advance_* seals/probes (1134, do not add) ·
scripts/*_prod.py gates (314) · test_*.py / *_test.py (19) ·
docs/UPPER_SNAKE.md · config/snake_case.toml · .trit/{mcp,pin_core}.toml ·
ledgers ~/.juniorhome/gaia_mesh/*_ledger.jsonl, receipts *_receipts.jsonl

## JuniorMCE / Temporal / Activepieces (ports/)
- JuniorMCE = Mesh x Compute x Envelope. brain/mce_contract.py,
  ports/osai/mce.py bridge, web3node/mce_node.py, native/jhapp/mce_screen.py.
  MCP server name: juniormce_tripack (127.0.0.1:8765/api/mcp, streamable-http).
  MCE votes V1_mesh_*..V6_*; emitter votes v1_protocol_id..v6_structured_note
  (casing differs between the two — known inconsistency, do not copy blindly).
- Temporal: ports/workflows/temporal_trit_durable.py; tables
  workflow_executions / workflow_events / workflow_signals; RetryPolicy,
  NonDeterministicWorkflowError; loopback 127.0.0.1:7233 gRPC, :8233 UI;
  ledger temporal_durable_ledger.jsonl. Workflow ids kebab: osai-tripack-4b.
- Activepieces: ports/workflows/activepieces_trit_flows.py; pieces
  piece:junior-mce, piece:trit-pack, piece:temporal-durable,
  piece:subagent-swarm, piece:calc-fastpath, piece:obsidian-vault;
  triggers webhook_loopback | schedule_et | ledger_event | mcp_tool_call;
  flow ids snake: 4b_trit_automation; MCP tools ap_flow_<id>,
  ap_piece_<name> (snake_case, no dots); port 8080 loopback;
  quant-window lock 07:05-09:05 America/Indiana/Indianapolis.
- Tri-Pack: ports/workflows/tri_pack_orchestrator.py (Temporal + Activepieces
  + MCE). Node ids snake: osai_w3n_mce.

## Applied to Land & Sea
- Tools renamed dotted -> snake: land_move, land_get_pose, sea_throttle,
  sea_get_hydro_state, coord_handoff, coord_receipts (dotted kept as alias).
- Server candidate: juniormce_landsea. Pieces: piece:land-nav,
  piece:sea-pilot, piece:coord-handoff. Flow: landsea_trit_automation.
  Workflow: osai-landsea-handoff. Ledger: landsea_receipts.jsonl.
- Registry candidate entry: landsea/registry_entry.json (slot 26).
