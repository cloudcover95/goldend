# Scaling flip audit — 32KB tile, 6M/4B/12B/24B+ ternary

X post content pending; claims below audited as relayed by Cloud, source
not invented. Code: `goldend/goldend/scaling.py`, injected into
`ports/osai/juniorllm/engine.py:flip_scale` + `goldend/web3node.py:scaling_rail`
(model-agnostic generator, chain trit rejected-not-repaired, model_pull=false).
Data: `bench/results/scaling_flip.json`. No commits, HEAD e8da99c.

## Exact budgets (brain_4b formula parity at 4B: 3,322,088,448 params)

| scale | layers | params | model TQ2 GiB | residency ctx32k GiB | BW ceiling tok/s @120GB/s | GOPS for 10 tok/s | tok/s @82.8GOPS* | GEMV rows/32KB tile | tiles/layer |
|---|---|---|---|---|---|---|---|---|---|
| 6M | 12 | 6,394,560 | 0.0029 | 0.5527 | 37,994 | 0.06 | 14,777 | 678 | 4 |
| 4B | 32 | 3,322,088,448 | 1.0316 | 3.6566 | 108.33 | 32.21 | 25.71 | 38 | 768 |
| 12B | 44 | 12,279,280,640 | 3.4857 | 6.9075 | 32.06 | 121.11 | 6.84 | 21 | 2,100 |
| 24B+ | 52 | 24,142,064,128 | 6.6739 | 10.627 | 16.75 | 239.23 | 3.46 | 15 | 3,510 |

\*82.8 GOPS = notebook T2 kernel figure, UNMEASURED on this x86 host.
Ceilings are bounds: BW assumes full model read/token; ops assumes
1 add/sub per ternary param/token. Binding constraint flips by scale:
6M compute-trivial; 4B needs 32 GOPS for 10 tok/s (measured T1 0.55 GOPS
=> 0.17 tok/s, T2 required); 12B/24B+ residency fits 16 GiB at ctx32k
(6.91/10.63) but 10 tok/s needs 121/239 GOPS — beyond even the
unmeasured 82.8 claim. Residency is not the wall; packed-kernel GOPS is.

## Claim audit (multipliers derived or rejected)

1. **Array+compute sort past ~8 layers vs 32KB tile** — partially derived.
   32KB = 131,072 I2_S trits / 8,192 FP32. One 4B layer = 768 tiles;
   KV ctx4096 = 272 tiles/layer. Past-8 scaling is tiling/scheduling
   over a streaming window; no 8-layer cliff follows from 32KB alone.
2. **~20x denser than FP32** — overstated as stored. 20.19x is the
   entropy bound 32/log2(3). Stored I2_S = 16x, TQ2_0 = 14.22x,
   whole 4B model incl FP16 emb = 12.0x. Layer count cancels.
3. **87x GEMV T2 NEON/MLX** — unmeasured. Local anchors 26.5x
   (T1 ctypes vs T0 SWAR), 27.7x (NumPy vs scalar); 82.8 vs measured
   0.34–0.55 GOPS = 151–244x kernel-only. 87x mixes baselines.
   Accept only same-shape same-host ARM T0/T2 timing.
4. **Full-screen sorting cheap** — derived with caveat. 1080p key+index
   buffer 16.59 MB = 507 tiles; radix-4 traffic 132.7 MB = 1.11 ms
   BW-bound (~7% of 60Hz frame). Cheap as radix/streaming, not as
   in-tile comparison sort (43.5M comparisons).
5. **Array 10–80x efficient** — not derivable as stated: 8x-wide range,
   no workload/baseline/unit. Bounded pieces: 14.2–16x density,
   26.5x measured kernel step, 1.11 ms radix bound.

## MemSys / JuniorFetch vs tile

Dim32 trit pack = 8 B/doc; 4,096 docs/tile; corpus 5,290 docs = 2 tiles;
strat384 index 3,072 B fits one tile; Fetch capacity 100k rows = 800 KB
index (text residency separate, dominates). Etch q>=0.50 / drift<0.18
thresholds scale-invariant; brute drift O(N·dim), ham_index exact N>1000.
Retrieval index is never the scaling wall; model GOPS is.

## Flip verdict

Ship the flip as config, not claim: 6M now (T1-viable), 4B gated on
measured T2, 12B/24B+ residency-legal on 16 GiB but tok/s-unproven
until ARM NEON/MLX same-host numbers exist. Do not quote 20x/87x/10–80x
externally; quote 16x stored, 26.5x measured, ceilings labelled bounds.

## FPGA kev-gpt KV260 (relayed figures, derivation audit)

3.16M INT4 = 1.58 MB exact. 59,965 tok/s agg N16 = 3,748/stream,
189.5 G param-ops/s implied; single T128 19,242 tok/s = 60.8 Gops/s.
Weight traffic batch-shared 5.92 GB/s (94.7 if re-read/token): on-chip
residency + batch sharing is the mechanism, not magic. Cliff exact:
6M INT4 = 3.0 MB usable boundary, 6.3M = 3.15 MB spills. DDR/Arm
11 tok/s = 34.7 MB/s traffic / 69 Mops/s — compute-bound CPU fallback,
not DDR bandwidth (compiler-clone DDR-streaming bound at batch1 still
>1,000 tok/s); cliff ratio 1,749x single is accelerator-vs-Arm, not
residency alone. Ternary 1.6 bpw: 6M=1.2 MB, 10M=2.0 MB, 2.5x vs INT4
exact — but 1.6 bpw requires base-243 packing (3^5=243, 5 trits/byte),
now implemented `pack_trits5` golden roundtrip bit-exact. Stored I2_S
2 bpw capacity at 3 MB = 12M params, TQ2 2.25 bpw = 10.67M, base-243
= 15M. Char-token emb/KV residency unaccounted in relayed figures.
Bench clone: `compiler_bound()` min(compute, traffic) with explicit
ops/cycle/clock/SRAM/DDR assumptions — bound model, not silicon.

## Source audit: kev-gpt (MIT, HEAD de0bbc8) + blog

Cloned public to `bench/kev-gpt-upstream` (read-only text audit; upstream
code NOT executed — execution-risk gate, no build/test/import).
Corrections to relayed figures: aggregate 59,965.5 tok/s is N=16 streams
at attention window T=1 (degenerate text, honestly labelled), 53,364
cycles/16 tokens @200 MHz (arithmetic exact: 200e6/53364*16=59,965.5);
faithful single-stream full-KV 19,242 tok/s counted (10,394 cyc/token),
~21,300 live. DDR peak corrected 17 GB/s (blog text ~20). URAM ~18 Mb
(2.25 MB) + BRAM ~5 Mb (0.625 MB) = ~2.875 MB on-chip, weights URAM,
activations/KV BRAM, 4 blocks char-level, INT4 QAT loss within ~0.01
nats. DSP48E2 1,248 x 2 INT4xINT8 MAC = 499.2 GMAC/s peak @200 MHz;
implied utilisation agg 38%, single 12% — URAM port/schedule bound,
not DSP bound; N=32 needs 2,048 DSP (3-MAC pack proven impossible,
1.2M trials), ceiling 62–78k. Split-brain dual-port URAM cohorts +
wide-word GEMV = compiler/schedule levers goldend trit-pack lacks in
hardware form. Keviniser keeps 70.1% words/~67% tokens = 1.43–1.49x
effective, garnish not meal. Big Kev branch: 8B 1-bit DDR-streamed
1,064 MB/token at 11.3 tok/s = 12.0 GB/s = 99% of measured DDR ceiling
(~12.1 GB/s effective vs 17 peak) — bandwidth-bound proof at 8B scale,
directly analogous to our BW ceiling bound (labelled, not prediction).
Vs goldend: kev wins residency/schedule/bit-exact RTL gates; goldend
wins density headroom (base-243 15M vs INT4 6M on-chip capacity),
model-agnostic rails, receipts. Neither number transfers across the
residency cliff.
