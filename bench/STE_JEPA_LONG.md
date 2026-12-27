# STE + JEPA longer depth lambda=1.0 (formation 4)
Formation 3 (pack47) strict pick lam=1.0 over 2 rounds
(JEPA300+STE40)x2=80 STE steps: sigreg -21.5% vs control,
cos -0.0081, ppl flat ~52.5, no gain claim. Open: longer rounds,
sigreg keeps falling without cos decay? Deeper STE beats init 51.87?
Formation 4: 6 rounds x (JEPA300+STE40) = 240 STE steps (3x depth),
1800 JEPA steps, lam [0 control, 1.0], fresh checkpoint+head per lam,
same seeds/eval, continuous cosine schedule_steps=240, persistent
AdamW. Init ppl 51.87 cos 0.0917 persistence 0.5236 sigreg 0.12393.
  | lam | final ppl | jepa_cos | sigreg | cos vs ctrl | sigreg vs ctrl |
  |---|---|---|---|---|---|
  | 0 | 48.04 | 0.5916 | 0.130770 | — | — |
  | 1.0 | 48.02 | 0.5703 | 0.062259 | -0.0213 | -52.4% |
- Depth drives ppl: both arms 51.87 -> ~48.0 (-3.85 lam1.0);
  lam1.0 vs control -0.02 = JEPA/SIGReg CE-neutral at depth too.
  No JEPA ppl-gain claim; gain is STE depth (240 vs 80 steps).
- Sigreg lam1.0 monotone falling every JEPA phase
  0.112924 -> 0.102699 -> 0.090394 -> 0.079753 -> 0.070795 ->
  0.062146 (-45.0% first-to-last JEPA phase); control flat/rising
  0.127044 -> 0.130723. No sigreg floor hit yet at 6 rounds.
- Cos lam1.0 plateaus ~0.570 from round 3 (0.5674/0.5683/0.5708/
  0.5704) while control keeps climbing to 0.5916: cos gap widens
  -0.0081 (2 rounds) -> -0.0213 (6 rounds). Strict rule
  (cos>=ctrl-0.01) FAILS at depth; tradeoff (cos>=ctrl-0.02)
  marginally fails too. Cos still +0.0499 over persistence 0.5204.
- Reading: lam=1.0 buys -52.4% sigreg at -0.0213 cos at 3x depth;
  operating point judgement, not dominance. Next: lam 0.5-0.75 at
  6 rounds (strict may hold), or lam decay after round 3.
- STE ~318-324 tok/s (VM contention, labelled; uncontended ~840).
  Elapsed 906.0s both arms.
Seal close 85dc7d09894e10e8. Data
results/ste_jepa_long/ste_jepa_long_summary.json
Script ste_jepa_long.py (reuses ste_jepa_sigreg.run_lam).
