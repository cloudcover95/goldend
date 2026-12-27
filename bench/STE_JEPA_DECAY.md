# STE + JEPA lambda decay / 0.5-0.75 long (formation 5)
Formation 4 (pack48): 6 rounds lam1.0 sigreg -52.4% vs ctrl,
cos -0.0213, strict fails at depth, cos plateaus round 3.
Formation 5: 6 rounds x (JEPA300+STE40)=240 STE, fresh ckpt+head,
same seeds/eval, continuous cosine, persistent AdamW; ctrl/lam1.0
finals reused from formation 4 (same protocol), not rerun.
Arms: const0.5, const0.75, decay [1,1,1,0.5,0.25,0.125].
Init ppl 51.87 cos 0.0917 persistence 0.5236 sigreg 0.12393.
Ctrl final ppl 48.04 cos 0.5916 sigreg 0.130770;
lam1.0 ppl 48.02 cos 0.5703 sigreg 0.062259.
  | arm | ppl | cos | sigreg | cos vs ctrl | sigreg vs ctrl | strict |
  |---|---|---|---|---|---|---|
  | const0.5 | 48.01 | 0.5888 | 0.105645 | -0.0028 | -19.2% | yes |
  | const0.75 | 48.25 | 0.5821 | 0.085740 | -0.0095 | -34.4% | yes |
  | decay1.0 | 48.00 | 0.5908 | 0.115348 | -0.0008 | -11.8% | yes |
- All three hold strict at depth (lam1.0 did not). Best strict by
  sigreg: const0.75 (-34.4% at cos -0.0095, ppl +0.21 vs ctrl).
  Const0.5 is the cos-conservative point (-19.2% at -0.0028).
- Decay verdict: cos fully recovers (0.5908, -0.0008 vs ctrl,
  +0.0205 vs lam1.0) but banked sigreg does NOT retain: JEPA-phase
  sigreg 0.090394 (round 3) rebounds 0.098712 -> 0.108389 ->
  0.115243 as lam decays. Sigreg is a maintained pressure, not a
  stored state; decay trades it back for cos ~1:1 along the same
  Pareto front, ending worse on sigreg than const0.5 at similar cos.
- Ppl flat across arms 48.00-48.25 vs ctrl 48.04: CE-neutral,
  no JEPA ppl-gain claim. Cos all > persistence 0.5204 by >=0.062.
- Operating pick: const0.75 long (strict, -34.4% sigreg);
  const0.5 if cos margin matters. Decay schedule not adopted.
  Next: const0.75 deeper (12 rounds) sigreg floor / cos gap trend.
- STE ~807-834 tok/s. Elapsed 541.5s three arms.
Seal close 9b6075833ad19cad. Data
results/ste_jepa_decay/ste_jepa_decay_summary.json
Script ste_jepa_decay.py (reuses ste_jepa_sigreg.jepa_phase_lam).
