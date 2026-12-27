# Desktop inference panel + Land/Sea trit-pack interconnect (pack55)

End goal: 4B local in-house model; all goals end at JuniorHome UI x engine
interconnectivity.

## GET /api/inference/status (kernel/ui/desktop_server.py)
- target_4b: 3,322,088,448 params, TQ2 1.0316 GiB, i2s 0.75 GiB, residency
  ctx32k 3.6566 GiB, BW ceiling 108.33 tok/s (derived 120 GB/s), 32.21
  GOPS@10tok, wall=GOPS not residency, scale_proven=false.
  tok/s at measured T1 0.55 GOPS = 0.1707; at unmeasured T2 82.8 = 25.705
  (labelled unmeasured claim).
- scaling_flip: 6M 0.0029GiB/37993.92/0.06, 4B 1.0316/108.33/32.21,
  12B 3.4857/32.06/121.11, 24B+ 6.6739/16.75/239.23 (GiB/BWceil/GOPS@10).
- trained_proxy: 426,624 params, is_4b=false, ppl 1042.21->85.31->51.87->
  48.25->42.66.
- jepa_ste formation 6: 12 rounds const lambda=0.75, ppl 42.66 vs control
  42.50, cos 0.5848 vs 0.6015, SIGReg 0.064167 (-51.8%), strict=false,
  tradeoff=true, no ppl-gain claim. Next const 0.5 @12 rounds.
- engine_interconnectivity: desktop endpoints incl. inference + land-sea
  tritpack, juniorllm flip_scale, goldend scaling flip, web3node rail.
- blockers: JuniorLLM overlay absent, sqlite3.h absent, NEON/watts
  unmeasured x86, 4B unproven throughput binding.
- Panel: ui/desktop.html eng-inference + inference-grid, live fetch,
  offline-labelled fallback, zero https/CDN.

## Land vs Sea trit-pack interconnect
bench/landsea/tritpack_interconnect.py: SCRIPT 600 ticks (throttle,steer)
trits, steer +1=A=left both craft, dt=1/60, sea current (0.3,-0.1).
Sample every 30 ticks: 8-channel normalized state -> junior_absmean ->
160 trits, z=0.46875, layout BITCOS 1.5312bpw (crossover z=0.40),
bytes i2s 40 / base243 32 / bitcos 31, all roundtrips bit-exact,
landsea pack_trits == goldend gaia pack. Receipts 21 entries Flagstaff
6/6 verify=true tip 495b2b1a7a8882e9. Baselines land 484/513.1583,
sea 561/427.9377, tournament land 9/9 coop 9/9.
Tool: coord_tritpack_interconnect (TOOL_SCHEMA 12, mcp_tools.json synced).
Desktop: GET/POST /api/mce/land-sea/tritpack executes bench module live
(sibling layout); bench absent -> offline-labelled pinned summary.
