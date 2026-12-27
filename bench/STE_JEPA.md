# STE + JEPA combined training — pack45 slice
Alternating joint training on in-tree ternary STE model
(426,624 params, from ste_depth best val ppl 51.87):
JEPA phase W1.58A8 head (junior_absmean ternary rows parity-exact,
int8 activations, unit-latent ctx mean tok_emb[0:32] -> tgt
mean tok_emb[32:64] stop-grad, cosine loss, STE grad to head
latent lr1.0 + context tok_emb rows lr2e-5 clipped; SIGReg
measured not backpropped) x300 steps, STE phase train_loop CE
x40 steps schedule pinned, 2 rounds. No SVD/pull/commits.
- init: ppl 51.87, jepa_cos 0.0917, persistence 0.5236
- jepa1: ppl 51.89 (emb grad ~neutral CE), cos 0.5376 > persistence
- ste1: ppl 55.06 end-of-chunk (best 51.89 = init; LR restart
  warmup artifact, not JEPA), cos 0.5377 (CE drift ~neutral JEPA)
- jepa2: cos 0.5683; ste2: ppl 52.15, cos 0.5689, persistence 0.5229
- SIGReg pred 0.1239 -> 0.1313 (slight rise, anti-collapse not
  enforced in loss — next formation: SIGReg grad or lam sweep)
- head zero_fraction 0.3078 -> 0.3174 (base243 side of z=0.40)
Verdict: JEPA head beats persistence +0.046 cos with CE-neutral
embedding gradient; combined objective viable, STE chunk schedule
needs continuous cosine across rounds to claim ppl gain.
Seal close 97e55a256a46e5d3. Data results/ste_jepa/ste_jepa_summary.json
