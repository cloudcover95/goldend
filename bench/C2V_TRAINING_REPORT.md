# Shattering the C2V Wall, Locally: Training the In-House Model on Web3Node Inference, Goldend Protocol, and the JuniorCloud Ecosystem

Phoenix report, 2026-12-26. In the likeness of the NotebookLM C2V digest
(94 sources), pointed at measured local state. Claims separated from
measurements throughout. No git commits; milestone zip only.

## 1. The wall, restated with local numbers

Compute-to-Volume: dense FP16 weights make memory bandwidth, not FLOPs,
the binding constraint at the edge. 70B FP16 = 140 GB; ternary theoretical
log2(3)=1.585 bits/weight = 13.9 GB; I2_S stored at 2 bits/trit = 17.5 GB
(8x density, not 10x). At M4-class 120 GB/s that is a ~6.9 tok/s
single-stream ceiling before KV/activations. The notebook's 28 GB figure
for 70B does not fit its own 24 GB node; corrected here.
45W vs 700W = 15.6x power ratio; a true 20x J/inference claim still needs
~1.29x useful work at 45W. Watts measured=false on this x86 host.

## 2. What actually exists to train on (measured)

- ports/train/trainer.py: real NumPy BitNet b1.58 STE trainer — fp32
  latent weights, absmean ternary forward, int8 per-token absmax
  activations, manual backprop, RMSNorm, RoPE, AdamW, cosine LR,
  checkpointing, gaia_receipt bridge. Protocol goldend-osai-omega/1.
- ports/tok (BPE + C fast path), ports/fwd (ref + C engine), ports/pack
  (eval + GGUF), web3node/ste_tape.py, web3node/gguf_i2s.py.
- web3node inference: mce_node (ticks=3, votes 6/6), inference_viewports
  (5 viewports, composite 0.6156), stellation vault smash (10 stellations,
  TOP3 triad), tri_pack_bridge chains 1f86d3bc2b246c2f / 34f42bcc77e6cc8b.
- Ecosystem: 25-repo registry, 19 pin:live, Flagstaff 6/6, compile
  3741/3741, tests 70/5/0 baseline; VM suite image HTTP 40/0/0,
  Goldend conformance unanimous, 0 flag violations.

## 3. Measured training smoke (this host, 2026-12-26)

Config: vocab 512, dim 128, 4 layers, 4 heads/2 KV, ffn 352,
params 803,968. Structured motif corpus, batch 4, seq 128, 60 steps.
- val loss 6.2093 -> 1.9043, val ppl 497.36 -> 6.71
- train loss 1.9265 at step 60, gnorm 3.256 -> 0.785
- 30,720 tokens in 120.5 s = 255 train tok/s (NumPy T1, x86, swarm load)
Verdict: STE ternary training learns; throughput is the wall at T1.
Packer parity gaia vs BitNet-mlx: 254/256 Gaussian, 192/256 (75%)
outlier — canonical packer choice still open. Trit dot T1 0.34-0.55
GOPS vs notebook C/NEON 82.8 GOPS claim: native T2 evidence required.

## 4. Training plan on web3node inference + Goldend

Phase A (now, T0/T1): train small (<=10M) on ecosystem corpus — registry,
receipts, code, landsea traces — every checkpoint sealed with
canonical_close(prev, i2s_hex, note), rate 0.05, flags false. Eval =
val ppl + pack parity + ham_pq retrieval (1.01-1.34 ms/query @1k docs,
O(N), needs index).
Phase B (T2): C11/NEON trit_mcp + fwd.c inference, GGUF I2_S export via
gguf_i2s, i2sd 127.0.0.1:8767 serving when JuniorLLM overlay present.
Phase C (scale): STE/QAT from scratch at 1-4B (post-hoc Winsor packing
of FP models does NOT inherit the negligible-gap claim), Apple Silicon
measurement: same model/quant/prompt, tok/s + wall watts + accuracy.
Gates: Flagstaff 6-vote per checkpoint, deck_port/temporal/thermal
bugfixes landed, thermal governor hermetic, no cloud, no model pull.

## 5. Open measurements that decide the thesis

1. ARM64 NEON GOPS vs 25 GOPS bar and 82.8 claim.
2. M1/M4 tok/s + wall watts, fixed 500-token run.
3. Accuracy delta ternary-STE vs FP16 same config, named task.
4. ham_pq index scaling beyond 1k docs.
Until 1-3 exist, 45W/20x remain claims, not results.
