# MathForge — sceneforge cloned as math-inference core

`goldend/mathforge.py` clones the SceneForge architecture with the
domain swapped: analytic math fields f(x,y) instead of imported GIS.
Same machinery imported from sceneforge (parity by construction):
StoneField 12x8=96 -> junior_absmean vs JuniorDrive winsor filter
parity -> Drive LOD scaling -1/0/+1 (6x4/12x8/24x16) -> canonical
mesh + OBJ/bpy parity -> legal gate (parity/coverage/slope/horizon/
flags false), rejected never repaired. Ecosystem-mapped JuniorOS/os;
desktop manifest module 29.

## Towards JuniorLLM training data
- Families: fourier, poly, gaussian, decay, rational; coefficients
  hash-seeded deterministic, bounded/smooth.
- Record: context = family + coefficients + visible trit cells
  (deterministic ~50% mask, `?` sentinel), target = full 96-trit
  field + gaia I2_S hex; JSONL with trainable `text` field,
  receipt-chained, synthetic labelled.
- Dataset generated: `bench/results/mathforge_train.jsonl` +
  `mathforge_manifest.json` — 320 records (280 train / 40 val,
  disjoint seeds), 64/family, legal 320/320, 465,190 chars,
  ~116,297 tokens est (chars/4, not tokenizer-exact),
  jsonl_sha256 355d197cbb8beab6..., chain tip e4517e05e198383b.
- Inference: any local callable(context)->floats|trits scored exact
  accuracy / hamming / integer key 11*dot-9*ham; model_pull=false.
- Baselines (fourier seed7 val, labelled): zero acc 0.375 ham60,
  persistence acc 0.677 ham31 key40, analytic oracle acc 1.0
  (upper bound, not a model). Visible cells 43/96.

## Honest limits
- Synthetic analytic fields, not a real math corpus; value is
  structured trit-field supervision + exact scoring, not knowledge.
- Not yet trained on: next slice feeds mathforge JSONL into the
  STE/JEPA trainer alongside own-code corpus and measures val
  trit accuracy vs persistence baseline.
- Trained in-house proxy remains 426,624 params ppl42.66, is_4b=false.

## Trained: STE+JEPA field head vs persistence (2026-12-26)
`bench/mathforge_train.py` feeds the JSONL (280 train/40 val) into a
ternary W1.58A8 STE head (58,464 params, 203->[96x3]): cell CE +
JEPA cosine(expected trit field, target) + lam*SIGReg grad.
600 full-batch epochs, same init both arms, seal 1750d99ee3fa6789.
Val: persistence acc 0.6323 / masked 0.2653 / key 2912;
lam0 acc 0.7339 / masked 0.7185 / key 15563;
lam0.75 acc 0.7388 / masked 0.7232 / key 16163, val SIGReg
0.0474 vs 0.0555 control. Masked-cell completion 2.72x persistence
accuracy; overall capped by visible-cell copy fidelity. Synthetic
analytic fields, cell CE labelled not LM next-token CE, not 4B.
Desktop: GET /api/jepa/status.

## Copy-gate + masked-only CE (2026-12-26, pack66 slice)
bench/mathforge_copygate.py 600 epochs, seal f3b4b739b9d738e3,
results/mathforge_copygate.json. Copy-gate (visible cells copied exact,
head fills masked): pinned lam0.75 derived overall 0.8615 (visible
1918 + masked correct /3840, labelled derived) vs ungated 0.7388 --
adopt as inference/eval wrapper. Masked-only CE HURTS masked accuracy:
lam0 0.7014, lam0.75 0.6998 vs pinned full-CE 0.7232 (visible-cell CE
acts as field-coherence regularizer); copy-gated 0.8505/0.8497 below
pinned derived 0.8615. Masked-CE not adopted; next = full-CE head +
copy-gate, larger dataset / held-out family. Desktop mathforge_copygate.

## Held-out family LOFO (2026-12-26, pack67 slice)
bench/mathforge_heldout_family.py 300 epochs, seal 9b082e6f63d8d98d,
results/mathforge_heldout_family.json. Leave-one-family-out,
blind192 context+mask only (family/coeff features dropped --
held one-hot untrained, coeff stats transductive), full-CE +
copy-gate, train 224/val 8 per fold. Masked accuracy LOFO:
lam0 0.7008, lam0.75 0.6988, persistence 0.2653; copy-gated
0.8503/0.8492. In-family blind192 ref 0.7248/0.7206 -- gap only
0.024/0.022: field completion generalizes across analytic
families, family identity is near-irrelevant given visible cells.
Per-family lam0.75: decay 0.720, fourier 0.638 (hardest),
gaussian 0.750, poly 0.649, rational 0.744. SIGReg lam0.75
neutral-to-slightly-worse LOFO (-0.002), consistent with Land/Sea
ablation: SIGReg is not the win cause. Desktop
mathforge_heldout_family in /api/jepa/status.
