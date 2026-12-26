---

### C. `# goldend/README.md`

```markdown
# goldend

**Sovereign 1.58-Bit Ternary Inference Kernel, GGUF v3 `TQ2_0` Engine & Durable Swarm Bus**  
Core ternary compute and agent-bus engine of the [JuniorCloud LLC (`cloudcover95`)](https://github.com/cloudcover95) federation (`goldend-osai-omega/1`).

[![Protocol](https://img.shields.io/badge/protocol-goldend--osai--omega%2F1-8b1d3b.svg)](#protocol-invariants)
[![License: MIT](https://img.shields.io/badge/License-MIT-d4af37.svg)](LICENSE)
[![C11 + NEON](https://img.shields.io/badge/kernel-C11%20%7C%20ARM64%20NEON%20%7C%20SWAR64-0f766e.svg)](#verified-test--benchmark-data-apple-silicon-m4-air)
[![Python](https://img.shields.io/badge/python-3.11%2B%20stdlib-2b6cb0.svg)](#quickstart)
[![Zero Pulls](https://img.shields.io/badge/weights-local%20GGUF%20v3%20%7C%20model__pull%3Dfalse-4a5568.svg)](#protocol-invariants)

> **Tags:** `proto:goldend-osai-omega-1` · `math:winsor-p95-trit-i2s` · `tier:t0-t1-t2` · `net:loopback-127-0-0-1` · `mesh:gaia-jsonl` · `pq:hashlib-now-mlkem-false` · `iface:linux618-cli-mcp`

---

## Overview

`goldend` delivers the standalone, zero-cloud ternary inference and durable swarm messaging plane for `JuniorCloud`. It spans three execution tiers—pure Python stdlib (`T0`), pre-packed bit-plane (`T1`), and compiled C11 + ARM64 NEON / SWAR64 (`T2`)—combining Winsor-P95 `junior_absmean` 2-bit `I2_S` GEMV, lossless byte-level BPE + BitNet b1.58 Straight-Through Estimator (STE) local adaptation, pure-stdlib GGUF v3 `TQ2_0` serialization, a 5-peer `EqualSwarmRouter` with `T67` `16C1R` kinship, a SQLite WAL `DurableTritBus`, and a 6-tool stdio MCP server.

---

## Architecture

```mermaid
graph TD
    subgraph Kernel["Ternary Compute Plane (T0 -> T1 -> T2)"]
        TP["trit_pack.py<br/>Winsor-P95 -> junior_absmean<br/>PackedBitplaneMatrix (I2_S)"]
        CK["csrc/goldend_trit.c<br/>C11 + ARM64 NEON / SWAR64<br/>Multiplier-Free GEMV"]
        FI["forward_infer.py<br/>Byte BPE · BitNet b1.58 STE<br/>Pure-Stdlib GGUF v3 TQ2_0"]
    end

    subgraph Bus["Durable Swarm & Control Plane"]
        SB["agent_swarm_bus.py<br/>5-Peer EqualSwarmRouter<br/>T67 16C1R · SQLite WAL DurableTritBus"]
        MCP["mcp_stdio.py<br/>6-Tool Loopback MCP"]
    end

    TP --> CK
    TP --> FI
    CK --> FI
    FI --> SB
    SB --> MCP
    MCP <-->|"127.0.0.1 / stdio"| JH["JuniorHome · JuniorLand · JuniorSea · BitNet-mlx"]
Core ModulesPathResponsibilityLocked Boundarycsrc/goldend_trit.cCompiled C11 + ARM64 NEON / SWAR64 2-bit I2_S ternary GEMV (T2)Zero heap allocations in hot loop; JUNIOR_SVD=0src/goldend/trit_pack.pyPackedBitplaneMatrix, Winsor-P95 → junior_absmean → {-1, 0, +1} → 2-bit I2_S (4 trits/byte)junior_absmean symbol locked; dual canonical map paritysrc/goldend/forward_infer.pyLossless byte-level BPE, BitNet b1.58 STE local adaptation, pure-stdlib GGUF v3 TQ2_0 writer/reader, causal forward & autoregressive decodemodel_pull=false; zero remote Hugging Face / Ollama pullssrc/goldend/agent_swarm_bus.py5-peer EqualSwarmRouter, T67 16C1R header-only kinship filter, crash-resumable SQLite WAL DurableTritBusparquet=false; fetch=false; zero-drift WAL replaysrc/goldend/mcp_stdio.py6-tool JSON-RPC MCP stdio serverStrictly 127.0.0.1 / stdio (socket=false)Verified Test & Benchmark Data (Apple Silicon M4 Air)All figures are observed wall-clock measurements ($0/mo local-first, zero synthetic multipliers):CommitBenchmark / GateTier / BackendObserved M4 Air ResultCanonical Closebcf8d02Pre-packed GEMV (1,024 × 256 trits)T0 Python stdlib4.4378 ms (baseline)f980bb1f4c5bcd01bcf8d02Pre-packed GEMV (1,024 × 256 trits)T1 Bit-plane0.5549 ms (8.00x vs T0)f980bb1f4c5bcd01bcf8d02Pre-packed GEMV (1,024 × 256 trits)T2 C11 + ARM64 NEON (ctypes)0.0505 ms (87.81x vs T0)f980bb1f4c5bcd013dd3e65make gate full regression (Touring-aligned corpus)T2 C11/NEON vs T067.91x speedup (PASS)2fd5e4191db057f43dd3e65BitNet b1.58 STE local adaptationforward_infer.py (TQ2_0)Loss 5.6474 -> 5.2038 (PASS)2fd5e4191db057f40ddea98JuniorHome goldend_local_infer C99/NEON bridgeT2 fwd.c (TQ2_0)23,471.91 tok/s, 1e-6 max FP32 logit diff93b2e0a6ded198703dd3e65MCP stdio contract6 tools6/6 tools PASS2fd5e4191db057f4Protocol InvariantsProtocol: goldend-osai-omega/1 · Math: Winsor-P95 → junior_absmean → {-1, 0, +1} → 2-bit I2_S (4 trits/byte)SVD Policy: JUNIOR_SVD=0 default (zero SVD on hot paths)Weights & Network: Local GGUF v3 read/write only (model_pull=false), 127.0.0.1 / stdio only (0.0.0.0 rejected, socket=false)Receipts & Storage: SQLite WAL + .jsonl (parquet=false), rate=0.05, ml_kem=false in core goldens, ue5_launch=false.QuickstartBashgit clone [https://github.com/cloudcover95/goldend.git](https://github.com/cloudcover95/goldend.git)
cd goldend
make gate
Roadmap[x] v0.1 (bcf8d02): C11 + ARM64 NEON / SWAR64 I2_S GEMV (87.81x T2 speedup), PackedBitplaneMatrix, lossless byte BPE + BitNet b1.58 STE + pure-stdlib GGUF v3 TQ2_0 engine, 5-peer EqualSwarmRouter, T67 16C1R, SQLite WAL DurableTritBus, 6-tool MCP.[x] v0.2 (3dd3e65): Trademark-clean Touring corpus & seed alignment across forward_infer.py and trit_pack.py; wired into JuniorHome 71-gate standalone Linux 6.18 overlay image.[ ] v0.3 — Frozen-Ternary QAT LoRA & Zero-SVD Spectral Gap TDA: Integrate low-rank residual adapters (alpha * A(Bx)) with clipped STE shadow updates and Power-Iteration $\Delta\lambda$ / $\beta_{\text{TDA}}$ variance compensation, exporting trained adapters directly to GGUF v3 TQ2_0.[ ] v0.4 — BitNet-mlx Gate #4 CoreML / ANE Bridge: Optional macOS M4 dispatch to BitNet-mlx coreml_ane_ternary_gate.py (1.5714x block cut, max_rel <= 1e-6) with lossless dual-map ms_i2s ↔ gaia_i2s parity (max_diff = 0.0).[ ] v0.5 — Live Pin Registry & Iterative Delta Pack Manifest: Add .trit/pin_core.toml + MCP 2026-07-28 Streamable HTTP Origin/405/202 guards for live JuniorHome pin-driven orchestration.
---

# goldend (`goldend-osai-omega/1`)

**Local-First Multi-Agent × Equal-Swarm × AGI Forward Trit-Efficient Data & Inference Protocol.**

`goldend` is the open-source MIT reference protocol and forward ternary execution SDK for the JuniorCloud sovereign local-first stack (`JuniorHome`, `JuniorLand`, `JuniorSea`). It runs on zero external Python dependencies (`Python 3.9–3.15` stdlib) with an auto-compiled `C11 + ARM64 NEON / SWAR64` kernel (`csrc/goldend_trit.c`) for 2-bit `I2_S` packing and bitplane matrix-vector scoring.

## Architecture & Wire Invariants

- **Protocol ID:** `goldend-osai-omega/1` (`rate = 0.05`, loopback `127.0.0.1` only, `16.0x` memory compression vs `FP32`).
- **Wire Schemas:** `junior://osai/gaia.system`, `junior://osai/golden`, `junior://omega/job` (`dash-viewport`, `gaia-spine`, `terrain-obj`, `agi-capsule`).
- **Canonical Packing (`Winsor-P95 -> junior_absmean -> 2-bit I2_S`):**
  - `gaia` rail (protocol/MCP default): `0 -> 00`, `+1 -> 01`, `-1 -> 10` (4 trits/byte, LSB-first).
  - `ms` rail (`BitNet` / `TQ2_0` interop): `-1 -> 00`, `0 -> 01`, `+1 -> 10`, bridged losslessly via `translate_i2s_rails()`.
- **Flagstaff 6-Vote Gate & Tamper-Evident Receipts:** Every protocol mutation verifies 6 derived votes (`protocol/schema`, `rate=0.05`, locked safety flags `mint=socket=fetch=layer_one=model_pull=ue5_launch=ml_kem=train=False`, `127.0.0.1` loopback, valid `I2_S` pack, structured note) before sealing `close = sha256(prev || pack || note)[:16]`.
- **Capable Local Forward Inference (`goldend.forward_infer`):** Byte-level lossless BPE tokenizer, causal BitNet b1.58 ternary transformer (`RMSNorm`, `RoPE`, `GQA`, `SwiGLU`, `TQ2_0` 2-bit weights + `int8` per-token activations), Straight-Through Estimator (STE) local adaptation, and pure-stdlib GGUF v3 (`TQ2_0`) writer + T3 header inspector (`model_pull=False`).
- **Agent × Equal-Swarm × AGI Durable Bus (`goldend.agent_swarm_bus` & `goldend.mcp_stdio`):**
  - `T67` `16C1R` header-only kinship filter (*Never body. Never fetch.*).
  - 5-peer equal-weight consensus router (`ham_pq` bitplane convergence).
  - Decoupled in-RAM `I2_S` compute ring + SQLite WAL durable zero-drift replay & LIFO saga compensation (`parquet=False`), exposed over JSON-RPC 2.0 MCP stdio (`goldend-mcp`).

## Quickstart

```bash
make gate      # Run CLI selftest, MCP stdio selftest, unit suite, and T0/T1/T2 parity bench
make bench     # Run tiered T0 Python vs T1 Bitplane vs T2 C11/ARM64 NEON benchmark
PYTHONPATH=src python3 -m goldend.cli --pack "shoreline handoff land to sea"
PYTHONPATH=src python3 -m goldend.cli --infer "goldend agent swarm forward trit"
PYTHONPATH=src python3 -m goldend.cli --swarm "arbitrate land vs sea waypoint"
```

## License

MIT License — Copyright (c) 2026 JuniorCloud LLC (`cloudcover95`).
