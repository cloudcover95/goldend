# STE + JEPA formation 2 — SIGReg gradient + lambda sweep + continuous cosine
Fixes pack45 formation-1 gaps: SIGReg measured-only (rose
0.1239->0.1313) and STE cosine restarting per chunk.
- Analytic SIGReg gradient goldend.jepa.sigreg_grad (sketched
  Epps-Pulley ECF, factor-t derivative; central-FD err 1e-12,
  descent verified), numpy twin parity <1e-10. Backpropped into
  JEPA head latent + context tok_emb rows:
  loss = cosine_distance + lam*SIGReg(pred), 32 proj, seed ste-jepa.
- Continuous STE cosine: trainer train_loop step_offset/opt
  (additive, defaults preserve prior behaviour); chunks share
  schedule_steps=80, step_offset 0/40, persistent AdamW
  (opt_step_num 40->80, lr_at_eval 4.93e-4 -> 8e-5 = min_lr).
- Lambda sweep, fresh checkpoint+head per lam, same seeds/eval,
  2 rounds x (JEPA 300 + STE 40). Init grad-norm ratio
  cos:sigreg = 15.0, so lam spans 0 / nominal / 0.1x / 1x / 10x
  equal-norm. Final (init ppl 51.87, cos 0.0917, persistence
  0.5236, sigreg 0.12393):
  | lam | ppl | jepa_cos | sigreg_pred | lam-grad ratio |
  |---|---|---|---|---|
  | 0 (control) | 52.55 | 0.5675 | 0.130686 | 0 |
  | 0.05 | 52.49 | 0.5677 | 0.129492 | 0.006-0.009 |
  | 1.5 | 52.46 | 0.5456 | 0.080920 | 0.18-0.30 |
  | 15 | 52.55 | 0.4062 | 0.004366 | 2.2-2.8 |
  | 150 | 52.40 | 0.3531 | 0.006976 | 24-30 |
- Selection rule (labelled): min sigreg s.t. cos>=control-0.01
  and ppl<=control+0.5 -> best_lambda=0.05. Honest reading:
  nominal lam is grad-negligible (ratio <0.01, sigreg -0.9%);
  lam=1.5 is the real tradeoff point (sigreg -38% vs control,
  cos -0.022, still >persistence +0.023); lam>=15 isotropizes
  (sigreg ~0.005) but destroys prediction (cos < persistence).
  Next formation: lam in [0.3, 1.5] fine sweep / cos-constrained.
- Continuous cosine honest negative on ppl: control 52.55 vs
  formation-1 restarted 52.15 — restart's second decay acted as
  extra annealing at this 80-step scale; continuous schedule is
  correct-by-construction (single cosine, persistent AdamW) but
  no ppl gain claimed. STE tok/s ~300 this run (VM contention;
  formation-1 ~840 uncontended, not a code regression claim).
- Goldend 145/145 (was 144, +sigreg_grad FD/descent), bench
  test_ste_jepa 4/4 (numpy parity, continuous-cosine monotone).
Seal close 17bf284ffc93d3dd. Data
results/ste_jepa_sigreg/ste_jepa_sigreg_summary.json
