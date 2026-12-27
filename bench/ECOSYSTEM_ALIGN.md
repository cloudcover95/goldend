# Ecosystem alignment — JuniorOS / JuniorMCE / goldend (2026-12-26)

Source of truth: `goldend/goldend/ecosystem.py` MODULE_MAP + audit().
Alignment gate (`bench/alignment_gate.py`) now requires ecosystem_ok
pre/post swarm, alongside cron/scaling/pack/HEAD/blocklist/UI/mint/I2_S.

## Mapping (40 modules on disk, 40 mapped, 0 unmapped, 0 missing)

- JuniorOS (6): core, alignment_gate, fieldcore, stonefield, scaling, jepa
  — protocol goldend-osai-omega/1, rate 0.05, loopback 127.0.0.1,
  flags false, gaia I2_S internal (0->00,+1->01,-1->10), MS export labelled.
- JuniorMCE (16, Mesh x Compute x Envelope): indexing, stellation,
  juniorjepa, blackbox, junioragi, live_rails, deferred, filters,
  temporals, actives, rails, harness, pipelines, packers, converters,
  ecosystem.
- Plane modules (18): agi/pythonsuite (os); coach/sol/web3node (vault);
  climbs/fetch/poker (notes); koirig/deck/frameforge/crispy (media);
  drive/engrtools/omega (cad); quant/stock/stocksnode (stock).
- Planes: os 23, media 5, vault 3, notes 3, cad 3, stock 3 (module
  count, not registry pins; registry pins os8/vault4/notes4/media3/
  cad3/stock3 = 25, checked in rails smoke).
- Desktop manifest `bench/goldend_modules.py`: 25 inference rows
  (added juniorjepa media + ecosystem os), close 9a6eee484ca21311.
  Infra (core/fieldcore/filters/temporals/actives/rails/harness/
  pipelines/packers/converters/indexing/stellation/stonefield/koirig/
  alignment_gate) mapped here, not desktop rows — no silent omission.

## filters / temporals / actives smoke (in audit, all pass)

- filters: gamma_filter [-1,0,1], winsor clip, drift_stop ham.
- temporals: durable step retry + receipt chain (temporal_trit_durable).
- actives: quant lock 07:05-09:05 ET strict HH:MM, flow blocked in lock
  (activepieces_trit_flows parity).
- rails loopback-only (wildcard rejected), planes total 25; harness
  alignment->work->verify; pipelines fieldcore->pack->receipt chain
  valid; packers dual gaia 24 / MS 49; converters roundtrip 24.
- Forbidden-token scan over goldend package: parquet import, SVD call,
  wildcard bind, model_pull=true — 0 hits.

## JuniorJEPA cloned fork (goldend/goldend/juniorjepa.py)

One W1.58A8 predictor cloned bit-identical (hash 5c5a3c84f3580ba9),
forked land/sea, identical trit action scripts, koirig exact physics
(A left, dt 1/60), latent dim16 pose/hydro, horizon 30 ticks (0.5 s),
630 samples/branch, 80 STE steps, combined cosine + 4*MSE gradient,
SIGReg anti-collapse, blackbox manifold/blind/graph + Friedman gate,
receipt chain clone->land->sea->blackbox Flagstaff 6/6 each,
close e2de41aad98515d7.

| branch | cos | persistence cos | shared-clone cos | latent MSE | SIGReg pred/tgt | decoded pos err m | persistence pos m |
|---|---|---|---|---|---|---|---|
| land | 0.8185 | 0.6890 | 0.7717 | 0.1081 | 0.2199/0.1765 | 2.134 | 2.041 |
| sea | 0.8042 | 0.6776 | 0.7258 | 0.1086 | 0.2170/0.1874 | 6.627 | 0.885 |

Friedman treatments persistence/shared/fork rank sums 36/24/12,
chi2=24.0 df2 p=6e-6 Kendall W=1.0: fork > shared > persistence in
latent MSE every episode block. Honest limit: latent cosine wins,
decoded physical position does NOT beat persistence (sea pos err
6.63 m vs 0.89 m; x/z features /50 scale, linear predictor) — next
formation: residual/delta head or per-axis scale, not claimed solved.
Deterministic sim only, not hardware/CFD. Goldend tests 127/127.
