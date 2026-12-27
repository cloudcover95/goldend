# Registry modules UI/CDN/desktop alignment (pack58 slice)

Protocol `goldend-osai-omega/1`, rate 0.05, loopback 127.0.0.1 only,
flags mint/socket/fetch/model_pull/ue5_launch/ml_kem all false.
No commits (JuniorHome HEAD `e8da99c` pinned). Pack57 verified sent,
close `cbd94a717ec16f64`; this slice chains pack58 prev that close.

## Implemented

- `GET /api/registry/modules` in JuniorHome `kernel/ui/desktop_server.py`:
  dynamic audit of all 25 cloudcover95 registry modules from
  `catalog/repos.json` + sibling dirs (present/missing labelled, never
  fabricated): slot/plane/role/pin/visibility, licence + README presence,
  HTML count, external script/link/img assets vs external anchors,
  JuniorOS (os plane) / JuniorMCE (filters/temporals/actives) / MCP
  (loopback POST /api/mcp) / Blender-headless mapping per module.
- Desktop `ui/desktop.html`: `eng-modules` button + `modules-grid`,
  live fetch, offline-labelled fallback, zero external/CDN in desktop.
- Pack-chain stale refs fixed: server/desktop/tests 56 -> 57 verified
  `cbd94a717ec16f64`; 13 module-page offline fallbacks 55 -> 57.

## Measured (this workspace)

- Modules 25, pin:live 19, planes os8/vault4/notes4/media3/cad3/stock3,
  present_local 25/25, README 25/25.
- Licence files 21/25; missing: JuniorPiPython, JuniorPiThon
  (pin:cooling), JuniorCloud (profile-do-not-build), JuniorSolana
  (archived-do-not-build). No licence invented for them.
- JuniorHome desktop/module UI: 15 pages, external_assets 0, CDN false,
  desktop nav 15/15.
- Sibling CDN debt (external script assets, anchors excluded):
  live 24, non-live 1. Hosts: cdn.tailwindcss.com (12 live),
  cdnjs.cloudflare.com Three.js (5), cdn.plot.ly (4), unpkg PeerJS (1
  live + 1 gated FrameForge), sdk.minepi.com Pi SDK (1), cdn.ethers.io (1).
  Modules with debt: FrameForge2D, JuniorCoach, JuniorStock,
  JuniorQuant, stocksnode, web3node (17 of the live 24), FrameForge gated.
- Policy: surface debt on desktop; vendor locally before stripping.
  Removing Tailwind/Three/Plotly/ethers/PeerJS/Pi-SDK with no local
  replacement breaks those UIs; downloads not authorised
  (fetch/model_pull false). Desktop itself stays zero-CDN.

## Verify

- Desktop panel tests 10/10 (new `test_registry_modules`).
- Transient 127.0.0.1:8899: 15/15 module pages + `/` 200;
  registry/modules, ui, panels, blender, features, inference 200,
  all pack_chain 57/`cbd94a717ec16f64`; server killed, port dead.
- Alignment gate rc0 pre-pack (aligned/scaling_ok/ecosystem_ok,
  pack_chain pack57 close matches, HEAD pinned).

## Next

- Vendor-or-replace order by debt: web3node Tailwind/Plotly/Three (17),
  then Coach/Stock Tailwind, Quant Three, stocksnode Plotly,
  FrameForge2D PeerJS/Pi-SDK (network features; gate, do not fake local).
- Licence decision for the 4 missing (cooling/profile/archived pins).
