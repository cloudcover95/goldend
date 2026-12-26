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
