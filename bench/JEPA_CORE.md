# Core JEPA — desktop interconnect + Land/Sea formation 3

Outstanding gaps closed 2026-12-26: desktop inference JEPA was a
hardcoded summary with no live endpoint; JuniorJEPA evaluated
in-sample, full-dim loss included unpredictable future action/kind/
current dims, SIGReg measured not backpropped.

## Formation 3 (goldend/juniorjepa.py:heldout_fork)
Held-out episodes 6..9 (train 0..5, disjoint action scripts,
currents cycle repeats labelled), planned-action context (mean trit
throttle/steer over 30-tick horizon, controller script), PHYS_DIMS
masked cosine+MSE loss, SIGReg grad lam=0.75 const, residual
W1.58A8 STE head. Bench: bench/jepa_heldout.py 80 steps, seal
09bf62b1838078f5, results/jepa_heldout.json.

Held-out val: land cos persistence 0.6624 / f2 0.6858 / f3 0.8145,
pos_m 1.2925 / 1.2243 / 0.8086; sea cos 0.6645 / 0.6863 / 0.8140,
pos_m 0.5675 / 0.6011 (f2 worse than persistence held-out) / 0.3796.
Friedman 8 blocks chi2=16 df2 p=3.35e-4 Kendall W=1.0, rank sums
24/16/8. SIGReg pred f3 worse than f2 (land 0.2145 vs 0.2020,
sea 0.2230 vs 0.2138) -- reported, not hidden; win is planned-action
conditioning + masked loss, SIGReg term not isolated as cause.
Deterministic sim, not hardware/CFD.

## Desktop interconnect
GET /api/jepa/status (desktop_server.py:build_jepa_status) serves
STE formation 6 + Land/Sea formation 3 + MathForge STE/JEPA vs
persistence from bench summaries, pinned offline-labelled fallback,
zero CDN, flags false. Panel eng-jepa in ui/desktop.html.
Pack-chain refs updated 62 -> 64 verified b0fcd7fe10b7cd06.

## Formation 3 ablation (2026-12-26, pack66 slice)
bench/jepa_ablation.py 80 steps, held-out 6..9, seal f0a07dab1961cf0b,
results/jepa_ablation.json. Arms land pos_m / cos: f2 current/full
1.2243/0.6858; current/masked/lam0.75 0.8459/0.6664; planned/full/
lam0.75 0.8381/0.8146; planned/masked/lam0 0.8071/0.8145;
planned/masked/lam0.75=f3 0.8086/0.8145. Sea: 0.6011/0.6863;
0.4021/0.6655; 0.3768/0.8142; 0.3779/0.8140; 0.3796/0.8140.
Verdict: planned-action ctx is the dominant cos/MSE factor
(0.686->0.815); masked PHYS loss improves decoded pos/speed at equal
cos/MSE; SIGReg grad lam0.75 ~neutral, pos slightly worse than lam0
both branches, MSE Friedman rank best (rank sums f2/current-masked/
planned-full/lam0/f3 = 32/40/18/19/11, chi2=27.5 df4 p=1.6e-05).
SIGReg not the f3 win cause; keep lam0.75 only as STE-formation
operating pick, not Land/Sea claim. Desktop /api/jepa/status ablation.
