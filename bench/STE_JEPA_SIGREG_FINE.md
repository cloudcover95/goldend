# STE + JEPA SIGReg lambda fine sweep [0.3, 1.5] (formation 3)
Formation 2 (pack46): lam0.05 grad-negligible, lam1.5 sigreg-38%
cos-0.022, lam>=15 destroys prediction. Fine grid, control re-run
same seeds/eval (reproduced pack46 control + lam1.5 exactly),
fresh checkpoint+head per lam, 2 rounds x (JEPA300+STE40),
continuous cosine, persistent AdamW. Init ppl 51.87 cos 0.0917
persistence 0.5236 sigreg 0.12393.
  | lam | ppl | jepa_cos | sigreg | sigreg vs ctrl | cos vs ctrl |
  |---|---|---|---|---|---|
  | 0 | 52.55 | 0.5675 | 0.130686 | — | — |
  | 0.3 | 52.40 | 0.5668 | 0.122147 | -6.5% | -0.0007 |
  | 0.5 | 52.42 | 0.5662 | 0.117106 | -10.4% | -0.0013 |
  | 0.75 | 52.50 | 0.5635 | 0.111068 | -15.0% | -0.0040 |
  | 1.0 | 52.47 | 0.5594 | 0.102600 | -21.5% | -0.0081 |
  | 1.25 | 52.36 | 0.5531 | 0.092161 | -29.5% | -0.0144 |
  | 1.5 | 52.46 | 0.5456 | 0.080920 | -38.1% | -0.0219 |
- Monotone tradeoff, no cliff in [0.3,1.5]; ppl flat 52.36-52.55
  (no ppl gain claim; JEPA grad CE-neutral at this scale).
- Selection (labelled): strict min-sigreg s.t. cos>=ctrl-0.01,
  ppl<=ctrl+0.5 -> lam=1.0. Tradeoff cos>=ctrl-0.02 +
  cos>persistence -> lam=1.25 (cos +0.031 over persistence).
  Pareto (cos/sigreg/ppl): all 7 non-dominated — knee is
  judgement, not data; operating point lam=1.0 strict /
  1.25 tradeoff. Next: longer rounds at lam1.0-1.25, check
  sigreg keeps falling without cos decay.
- STE ~320 tok/s (VM contention, labelled; uncontended ~840).
Seal close 9969d9afbfb7de3a. Data
results/ste_jepa_sigreg_fine/ste_jepa_sigreg_fine_summary.json
Script ste_jepa_sigreg_fine.py (reuses ste_jepa_sigreg.run_lam).
