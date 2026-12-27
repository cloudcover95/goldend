# Roadmap direction update 2026-12-26 (pack37)
- Transport: pack_milestone delta+xz9+manifest, ship packs as they fill/size
  allows, automated packed email no prompting (zip-wrap, verify Zip magic).
  NO git commits/pushes; JuniorHome HEAD pinned e8da99c, dirty by design.
- Protocol: goldend-osai-omega/1, rate 0.05, loopback 127.0.0.1 only, flags
  mint/socket/fetch/model_pull/ue5_launch/ml_kem false. GaIA I2_S internal
  (0->0,+1->1,-1->2, LSB), labelled MS export at boundary. No silent flip.
- Compute: trit only, NO SVD logic. Integer scorer 11*dot-9*ham>=-320,
  strat cap64/plane dedupe ham<=20 TOP3 trit-majority, ham_index exact.
  Scaling flip: 6M/4B/12B/24B+ budgets pinned, wall=GOPS not residency,
  base-243 capacity 15M@3MB vs INT4 6M. Model-agnostic local generator,
  rejected-not-repaired, model_pull=false everywhere.
- Production full-stack JuniorAGI (this direction): legacy AGI_SDK (slot15)
  + JuniorAGI_SDK (slot16) route/ports, JuniorOmega (slot7, cad) jobs
  dash-viewport/gaia-spine/terrain-obj/agi-capsule dry-run + freq/hysteresis/
  token-bucket/Page-Hinkley exact parity, JuniorStock (slot10) inference
  maths + blackboxes (Hadamard/sparse-route/manifold/graph, Freedman vs
  Flagstaff chi2=57 p=2.57e-12, perceptron acc 1.0), web3node (slot13)
  inference q_mark/side_commit chain locked. Composed as goldend
  junioragi.py 5-stage receipt chain; desktop manifest 21 modules.
  Goldend 102/102 tests, Flagstaff 6/6.
- Pending approval (named, not waived): JuniorOmega + JuniorMemSys-Suite
  repo edits (execute_pipeline SVD stub/fabricated 0.95, playground FAISS
  2.6-3.0x claim) — goldend-side parity only until Cloud approves.
- Next slices: parity reconcile deferred19 (memsys_palace/osai-mce/
  activepieces/temporal), NEON/M4 tok/s+wall watts measured, STE depth
  training (LR cosine fixed), i2sd JuniorLLM overlay, ham index at corpus
  scale, image lean/full/suite gate, UI adroit-equal all modules.
- Forbidden: fake multipliers, SVD/TDA-SVD, parquet/02_Assets defaults,
  0.0.0.0, unsolicited pulls, ue5_launch, I2_S hex as address/KEM,
  renaming junior_absmean, GitHub Actions requirement, Docker default.

## Roadmap focus update 2026-12-26 (pack55)
- End goal, stated plainly: 4B local in-house model, with all goals ending
  at JuniorHome UI x engine interconnectivity. Pin-driven git seal commits
  (Grok automations) are passive layering, not architecture: 14 advance_*
  seal files +2809 lines, no executable gain; bench/goldend slices with
  tests + Flagstaff are the development path. NO commits/pushes by Phoenix.
- 4B target pinned: 3,322,088,448 params, TQ2 1.0316 GiB, residency ctx32k
  3.6566 GiB (fits 16 GiB), BW ceiling 108.33 tok/s derived at 120 GB/s,
  32.21 GOPS for 10 tok/s. Wall = GOPS not residency. Measured T1
  0.55 GOPS -> 0.1707 tok/s at 4B; T2 82.8 GOPS -> 25.705 tok/s is an
  unmeasured claim, labelled as such everywhere it appears.
- Trained proxy is 426,624 params, NOT 4B: val ppl 1042.21 -> 85.31 ->
  51.87 -> 42.66 (12 rounds const lambda=0.75 JEPA/STE, SIGReg -51.8%,
  cos -0.0167, strict fails/tradeoff holds, no ppl-gain claim). 4B is
  7787x proxy params; CPU NumPy throughput binding (~843 tok/s train).
- Desktop interconnectivity slice: GET /api/inference/status (scaling
  flip 6M/4B/12B/24B+, JEPA/STE formation 6, engine map, blockers) +
  inference panel in ui/desktop.html, offline-labelled fallback, zero CDN.
- Land vs Sea trit-pack interconnect: bench/landsea/tritpack_interconnect.py
  same trit script drives JuniorLand Touring + SeaCraft 600 ticks, sampled
  state junior_absmean -> gaia I2_S/MS + base243/BITCOS (z=0.46875 ->
  BITCOS 1.5312 bpw, 31B vs I2_S 40B), receipt-chained Flagstaff 6/6,
  tool coord_tritpack_interconnect (12 tools), desktop
  GET/POST /api/mce/land-sea/tritpack executed live from bench codebase,
  offline-labelled pinned summary when bench tree absent.
- Next: const lambda=0.5 at 12 rounds (strict pick), NEON/M4 measured
  GOPS+wall watts, i2sd JuniorLLM overlay, sqlite3.h for trit_mcpd.
