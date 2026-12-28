# Signed Ternary Tanimoto — Bench Roadmap (Ghostty)

Protocol: `goldend-osai-omega/1`  
Rate 0.05 · model_pull false · bind 127.0.0.1  
Reference external: [kent-tokyo/chematic#1956](https://github.com/kent-tokyo/chematic/pull/1956) (merged 2026-12-12)

## 1. Domain map (do not conflate)

| | Chematic (binary FP) | Goldend / JuniorHome (trit) |
|--|----------------------|-----------------------------|
| Alphabet | `{0,1}` bits | `{-1,0,+1}` trits |
| Similarity | Classical Jaccard/Tanimoto `a/(a+b+c)` | **Signed Ternary Tanimoto** `J=(a-d)/U` |
| Counts | `a`=both-on, `b`/`c`=one-on | `a`=same nonzero, `d`=opposite nonzero, `E`=energy |
| Screen | `parity_fold_128` Hamming lower bound | Energy prune + dual-parity popcount (same two popcounts) |
| Rank | f64 score + ID order | Cross-multiply `dot1·U2 > dot2·U1` (exact integer) |
| Hot path | Rust FP index, 2048-bit Morgan | C11 SWAR/NEON bitplanes + T0 Python |

Chematic validates **exact Tanimoto search acceleration** with parity-fold bounds.  
We reuse the **validation methodology** (boundary vectors, fold/collision cases, ID/rank identity, high-threshold path split) on **signed ternary** vectors — not binary fingerprints.

## 2. What we take from chematic#1956

1. **Boundary score fixtures** — vectors engineered so `J` lands exactly on a threshold (their 0.7 boundary test).
2. **Fold / collision cases** — pairs with identical coarse screen but different full scores (their fold collision + rejected path).
3. **Exact match acceptance** — IDs, ranks, and score bit patterns identical across lanes (published vs candidate).
4. **Threshold path split** — high threshold uses bound screen; low threshold full scan; exact-1.0 short path.
5. **Lean formal claims** (inspirational only) — `fold_dist_le`, `keep_iff`, `population_sound` style soundness; we keep proofs as executable self-tests, not Lean.

We do **not** port binary Morgan fingerprints, ChEMBL corpora, or Rust index code.

## 3. Ghostty execution contract

Ghostty is a terminal emulator. All benches must:

- Run with **stdlib Python 3.10+** only on the T0 path (`python3 benchmarks/...`).
- Emit **JSON lines or a single JSON object** to stdout (no TUI, no curses, no mouse).
- Exit `0` on PASS, `1` on FAIL.
- Avoid network, model pull, and any bind outside `127.0.0.1`.
- Optional T1/T2: load local `.so` if present; otherwise report `c11_loaded: false` and still PASS T0.

```bash
# From goldend repo root, inside Ghostty:
python3 benchmarks/test_tanimoto_signed_ternary.py
python3 benchmarks/test_tanimoto_signed_ternary.py --bench
python3 benchmarks/bench_goldend_tiers.py --selftest
```

## 4. Test matrix (roadmap)

### Phase A — Exact integer Tanimoto (now)

| ID | Fixture | Expect |
|----|---------|--------|
| A1 | Identity `q==r` | `J == 1.0`, `dot == E`, `U == E` |
| A2 | Opposite `r = -q` (nonzero only) | `J == -1.0` |
| A3 | Orthogonal support (no overlapping nonzero) | `J == 0.0` if both have energy |
| A4 | Partial same-sign overlap | Known exact fraction from counts |
| A5 | Rank order 3 candidates | Identity > partial > opposite |
| A6 | Cross-multiply vs float rank | Same order; no float needed on hot path |
| A7 | Reject non-trit | ValueError / reject-not-repair |
| A8 | Unequal length | ValueError |

### Phase B — Chematic-style boundary & screen (next)

| ID | Fixture | Expect |
|----|---------|--------|
| B1 | Boundary vector with exact `J = 0.5` (or chosen threshold) | Score matches formula from counts |
| B2 | Energy-prune screen: `U` / energy bound skips impossible high-`J` | Zero false negatives vs full scan |
| B3 | Coarse collision: same energy + same coarse key, different `J` | Full score distinguishes; rank stable |
| B4 | High-threshold path vs full scan | Same ID set and order for all survivors |
| B5 | Legacy key vs Tanimoto rank on same set | Document divergence cases (sparse false positive of legacy) |

### Phase C — Kernel parity & Ghostty bench (with native lib)

| ID | Fixture | Expect |
|----|---------|--------|
| C1 | T0 vs T1 vs T2 GEMV scores | `s0 == s1 == s2` |
| C2 | dim64 scan microbench | Report µs; compare to locked M4 fact only when on M4 |
| C3 | Warm-round stability | 32 rounds, median/p95 in JSON |
| C4 | Close hash stability | Same inputs → same `close` |

### Phase D — Optional external corpus (later, local only)

- Synthetic trit corpora only (no ChEMBL download in-tree).
- Optional offline export of chematic **binary** scores for a **mapped** experiment: map `{0,1}`→`{0,+1}` and compare classical Jaccard to our formula on the same supports (labelled **modelled**, not proof of chem equivalence).

## 5. Acceptance rules

- Phase A must PASS on any host with Python 3.10+ (Ghostty default).
- Phase B/C fail soft if native lib missing (`c11_loaded: false`), hard if loaded and parity breaks.
- Never claim M4 17.4 µs / 21.5 GOPS unless receipt is from that device.
- Fact vs modelled labelled in every JSON report.

## 6. Files

| Path | Role |
|------|------|
| `benchmarks/test_tanimoto_signed_ternary.py` | Phase A (+ thin B1) Ghostty runner |
| `benchmarks/bench_goldend_tiers.py` | Existing T0/T1/T2 + swarm harness |
| `benchmarks/BENCH_RESULTS_AND_PROOF_TRACK.md` | Locked M4 facts + proof status |
| `benchmarks/TANIMOTO_BENCH_ROADMAP.md` | This roadmap |

## 7. Protocol invariants

Reject-not-repair · rate 0.05 · no model pull · loopback only · additive only · packed trits never crypto keys.
