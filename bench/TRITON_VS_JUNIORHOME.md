# Live JuniorHome optimizations/benchmarks vs Triton (2026-12-26)

Protocol goldend-osai-omega/1 rate0.05 loopback flags false. No commits.
No GPU claim: no GPU kernel was run; Triton figures are public-repo
stage facts, JuniorHome figures are local measured/bound as labelled.

## Triton current stage (public audit, github.com/triton-lang/triton)

- HEAD 7b35e54a, 7,697 commits, 20,824 stars, 3,556 forks, MIT,
  8 releases / 35 tags (repo page, crawled 2026-12-26).
- Language+compiler for custom DL primitives: Python `@triton.jit`
  tile/block kernels, compiler owns scheduling/shared-memory/layout;
  MLIR dialects -> LLVM -> PTX (NVIDIA) / GCN (AMD).
- Compatibility (README): Linux; NVIDIA CC 8.0+, AMD ROCm 6.2+,
  CPU backend under development; wheels CPython 3.10-3.14.
- Release line (search-indexed release notes): 3.6.0 Jan 2026
  (gfx1250/RDNA4, dot_scaled MXFP, Gluon tcgen05/TMEM Blackwell,
  initial 2CTA), 3.7.0 May 2026 (Gluon layout, scaled BMM, 2CTA
  end-to-end, gfx1250 mixed-precision scaled dot), 3.7.1 Jun 2026;
  3.8/3.9 on PyTorch-aligned cadence (Aug/Dec 2026 tentative).
- Core levers: constexpr BLOCK tiles, program grid, `@autotune`
  config search (BLOCK/num_warps/num_stages, keyed retune, cached),
  tl.dot -> tensor-core MMA, TMA/descriptors, warp specialization,
  fused kernels (FlashAttention class), interpreter mode no-GPU debug.

## JuniorHome/goldend current stage (local, measured vs bound)

- Live JuniorHome 5dea595 (local pinned e8da99c, 1 ahead/18 behind,
  delta = seal sprawl, no port; fetched-content approval pending).
- goldend public bcf8d02: C11 NEON/SWAR64 I2_S kernel + MCP stdio;
  87.81x claim rejected as NEON evidence (asymmetric T0-Python vs
  warm T2; implied 3.76 GOPS plausible C/SWAR, NEON unproven x86).
- Measured x86 anchors: T0 scalar skip-zero 0.0428 GOPS, T1 bitplane
  0.324 GOPS (1024x256), NumPy GEMV 0.34-0.55 GOPS, STE train
  843 tok/s @0.427M params, JEPA residual land 0.883m/sea 0.366m.
- Unmeasured: notebook T2 82.8 GOPS, NEON/MLX/Metal tok/s + wall
  watts (watts_measured=false). Scaling wall = GOPS not residency:
  4B needs 32.21 GOPS@10tok, 12B 121.11, 24B+ 239.23.
- Optimizations present: ternary I2_S 16x stored vs FP32 (8x vs
  FP16), base-243 1.6bpw, BITCOS crossover z=0.40, integer scorer
  11dot-9ham, strat cap64 dedupe, ham_index exact 5.46x, SIGReg
  JEPA W1.58A8, Flagstaff 6-vote receipts, 32KB tile streaming model.

## Head-to-head

| axis | Triton | JuniorHome/goldend |
|---|---|---|
| target | NVIDIA/AMD GPU, tensor cores | CPU/NEON/MLX edge, ~45W, loopback |
| dtype centre | FP16/BF16/FP8/MXFP dot_scaled | ternary {-1,0,1} I2_S/base-243/BITCOS |
| compiler | MLIR/LLVM production, autotune cache | none; T0/T1 Python/NumPy, T2 C11 local |
| tile model | shared-mem staged BLOCK_M/N/K, warps | 32KB streaming window (assumption) |
| decode N=1 | GEMV lane waste, tl.dot shape floors | same waste, now modelled (below) |
| maturity | 7,697 commits, PyTorch/vLLM substrate | 27 public repos, bench Flagstaff 6/6 |
| verification | GPU test suites, interpreter | bit-exact goldens, receipts, 138 tests |
| watts | datacenter GPU envelope | watts_measured=false, 45W target |

Verdict: not competitors. Triton is the mature GPU tile compiler;
goldend is a ternary edge protocol whose kernel layer is pre-T2.
Borrowable now: autotune discipline (config space, prune by tile
budget, shape-keyed cache), staged K-loop, masked-tail accounting.
Not borrowable without GPU: MMA/TMA/warp-specialize performance.
CPU backend in Triton is under development - watch, do not depend.

## Implemented: goldend/triton_tile.py (bound model + CPU reference)

- 1,280 configs (BLOCK_M/N/K x warps x stages), prune staged tile
  bytes <= 32KB, roofline bound (peak GOPS/BW = stated assumptions,
  default measured T1 0.55 GOPS + 120 GB/s bound), lane/wave
  efficiency, sync overhead, shape-keyed autotune cache.
- Density buys legal tiles (prefill 3072x128x3072): fp16 548/1280
  legal, i2s 960/1280, base243 968/1280. Exact stored ratio fp16/i2s
  = 8x; arithmetic intensity rises accordingly.
- Decode GEMV (N=1) lane waste is the finding: bound GOPS collapses
  6M 0.0053 / 4B 0.0635 / 12B 0.1018 / 24B+ 0.1324 vs prefill N=128
  0.5415 - tile GEMM machinery does not transfer to batch-1 decode;
  GEMV-specific kernel (bitplane popcount) remains the lever.
- Exact tiled trit GEMV reference bit-exact vs scalar incl. tails;
  measured local CPU 1024x256 best BM128_BK256 ~12.8ms ~0.041 GOPS
  (T0-class Python, run variance; labelled not GPU/NEON/MLX).
- inference close 83033f2f4c5900a1, gpu_claim=false, Flagstaff 6/6.
  Desktop manifest 26 modules close 081a8150089de74a.
  Data: bench/results/triton_tile.json.

## Next formation

1. Same-host ARM NEON scalar-C vs NEON baseline (kills 87.81x ambiguity).
2. MLX/Metal M4 tok/s + wall watts fixed model/prompt.
3. Autotune cache persisted jsonl keyed shape+format+host (Triton-style).
4. Watch Triton CPU backend; re-audit at 3.9 stable.
