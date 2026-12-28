# Goldend Benchmark Results & Proof Track

Protocol: `goldend-osai-omega/1`  
Rate 0.05 · mint false · socket false · model_pull false · bind 127.0.0.1  
Date lock: 2026-12-28

## 1. What the current harness proves

`benchmarks/bench_goldend_tiers.py` exercises:

| Tier | Path | What is checked |
|------|------|-----------------|
| **T0** | Pure Python skip-zero GEMV | Portable baseline, parity reference |
| **T1** | Python bitplane (`PackedBitplaneMatrix`) | 2-bit I2_S packing, same scores as T0 |
| **T2 / auto** | C11 + optional ARM64 NEON (when `ensure_native_lib` loads) | Native acceleration, warm-round µs fidelity |
| Forward | `run_forward_inference_pipeline` (STE steps) | Local forward + loss before/after |
| Swarm | `EqualSwarmRouter().run_consensus_round` | Peer ham_pq, consensus close |

Parity assertion: `s0 == s1 == s2`. Memory report includes FP32 vs I2_S compression. Close hash is canonical (`prev || pack || note`).

Run:
```bash
python benchmarks/bench_goldend_tiers.py --selftest
python benchmarks/bench_goldend_tiers.py --rows 1024 --cols 256
```

## 2. Locked measured substrate (JuniorHome M4 / dim64 path)

These numbers are **fact** (device measured, worktree 5c93869+), not modelled:

| Metric | Value |
|--------|-------|
| Full scan 5 445 × 64 | **17.4 µs** (77.8× vs L0) |
| argmax | **13.6 µs** (68×) |
| Sustained 60 s battery | **335.9 M rows/s**, **21.5 ternary GOPS** |
| Throttle ratio (battery) | 0.9886 |
| Peak RSS | 23.8 MiB |
| Block-adaptive bpw | **1.3947** (−30.26 % vs I2_S) |
| Dict-marshaling tax inside `scan_horizon` | ≈10.6× |

Dim64 Tanimoto / dual-parity / energy-prune proofs hold (exact integer form, zero-FN energy window, NEON/SWAR parity vs scalar).

## 3. Preferred distance (canonical for ranking)

**Signed Ternary Tanimoto** (exact integer, same two popcounts):

$$
J = \frac{a - d}{E_q + E_r - a - d} \in [-1, 1]
$$

Rank by cross-multiply (`dot1·U2 > dot2·U1`). Scale-invariant. Removes sparse-disjoint false positives and energy bias of the legacy key.

Legacy key (`11·dot − 9·ham`, gate −320 @ dim64) is retained **only** for receipt back-compat.

Surfaces: `JuniorLLM/ports/goldend_trit_protocol.py`, `JuniorHome/web3node/goldend_trit_protocol.py`.

## 4. Training vs proof status

| Track | Status | Notes |
|-------|--------|-------|
| Dim64 distance / pack / energy / NEON parity | **Proven** | Holds under reject-not-repair |
| Memory compression (1.58-bit / I2_S) | **Proven** | ~16× vs FP32, ~8× vs FP16 |
| Scan / argmax / sustained GOPS on M4 | **Proven** | Numbers above |
| T0/T1/T2 GEMV parity in this harness | **Proven** | Asserted in `bench_goldend_tiers` |
| **Untrained / post-hoc stellations** | **Not proven** | Converting ordinary float weights → ternary yields material error (≈0.5 in earlier vault runs). Distance math is correct; representation is lossy |
| Full swarm ranking quality at production note volume | **Open** | Needs true-ternary weights + controlled A/B |
| Native kernel beating FP32 matvec on *true* ternary weights at large N | **Conditional** | Wins only when C11/NEON/Triton path is used; pure numpy is slower |

**Conclusion:** Infrastructure and dim64 proofs are on a solid track. Accuracy maximums require weights trained (or tightly constrained) under the ternary rule. Untrained stellations do not currently deliver a clean accuracy track.

## 5. Outstanding inefficiencies (pass blockers)

1. **Dict-marshaling tax** (~10.6× inside `scan_horizon`) — still the dominant cost after the raw gate. Keep zero-dict / pre-packed paths on the hot ranking loop.
2. **Post-hoc conversion error** — any swarm agent that feeds float→trit weights without training constraint will degrade Tanimoto usefulness.
3. **T0 pure-Python GEMV** — correct but not the speed path; promote T1/T2 only when bench shows win on actual note lengths.
4. **Watts measured** — still `false` on many receipts (optional powermetrics). Do not claim power numbers until measured.
5. **Swarm-scale A/B missing** — no locked close-hash comparison yet of Tanimoto vs legacy key on a real multi-agent note stream with true-ternary weights.

## 6. Path to next maximums (local only)

1. Keep Tanimoto as the only ranking primitive for new goldend / Flagstaff / production_cycle work.
2. Prefer true ternary (or AbsMean+Winsor in the training loop) over post-hoc conversion.
3. Measure T0 vs T1 vs T2 on the *actual* note lengths agents emit; promote kernel only when µs + error both improve.
4. Run one controlled swarm A/B (same notes, Tanimoto vs legacy, true-ternary vs post-hoc) and lock the close hashes.
5. Leave pure guards product-free; builders ship at most one additive self-testing file per window.

## 7. Protocol invariants (do not regress)

- Protocol `goldend-osai-omega/1`, rate 0.05
- mint / socket / model_pull / ue5_launch = false
- bind 127.0.0.1 only
- Reject-not-repair on non-trit / non-finite / corrupt payload
- Packed trits are never a crypto key, address, or nonce
- Additive only; never delete; never force-push
- Fact vs modelled must stay labelled

---

*This document is the bench results + proof-track summary for `benchmarks/`. Re-run `bench_goldend_tiers.py` to refresh live numbers; update the M4 table only from device receipts.*
