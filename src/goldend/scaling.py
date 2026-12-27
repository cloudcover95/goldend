# SPDX-License-Identifier: MIT
"""Scaling flip: 6M / 4B-class / 12B / 24B+ ternary budgets + claim audit.

Exact param arithmetic mirrors JuniorHome ports/brain/brain_4b.py
architecture_budget (tied emb, attn 2d^2+2*kv*d, SwiGLU 3*ff*d,
TQ2_0 0.28125 B/param = 4 trits/B + scale/128, emb+norm FP16,
KV q8_0 1.0625 B/elem, +0.5 GiB runtime). I2_S stored = 0.25 B/trit.
Ceilings are bounds, not predictions: bandwidth ceiling assumes every
model byte is read per token; ops ceiling assumes 1 add/sub op per
ternary param per token. Measured anchors (this ecosystem, x86):
NumPy T1 GEMV ~0.34-0.55 GOPS, T1 ctypes 0.0623 ms vs T0 SWAR
1.6505 ms at 1024-wide (26.5x), STE train 843 tok/s at 0.427M params.
Notebook T2 82.8 GOPS / NEON / MLX figures are UNMEASURED on this host.
32KB = tile/compiler working-set constraint (assumption stated, X post
content pending): tile is a streaming window, never whole-model
residency above 6M. Trit compute only, no SVD, model_pull=false,
model-agnostic generator legal-gated rejected-not-repaired."""
from __future__ import annotations
import math
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output

TILE_BYTES = 32768
TQ2_BPP = 0.28125          # bytes/param stored, scales included
I2S_BPP = 0.25              # 2 bits/trit stored
THEORY_BITS = math.log2(3)  # 1.585 bits/trit entropy bound, not stored
RUNTIME_GIB = 0.5
# label: vocab, dim, layers, heads, kv_heads, ffn
CONFIGS = {
    "6M":  {"vocab": 4096,  "dim": 192,  "layers": 12, "heads": 6,  "kv_heads": 2, "ffn": 640},
    "4B":  {"vocab": 32768, "dim": 3072, "layers": 32, "heads": 24, "kv_heads": 8, "ffn": 8192},
    "12B": {"vocab": 32768, "dim": 5120, "layers": 44, "heads": 40, "kv_heads": 8, "ffn": 13824},
    "24B+": {"vocab": 32768, "dim": 6656, "layers": 52, "heads": 52, "kv_heads": 8, "ffn": 17920},
}
SCALING_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                    "flags": dict(FLAGS), "tile_bytes": TILE_BYTES,
                    "generator": "callable(context)->floats|trits, model_pull=false"}

def budget(label, bandwidth_gbs=120.0):
    c = CONFIGS[label]; v, d, nl = c["vocab"], c["dim"], c["layers"]
    kv_dim = c["kv_heads"] * (d // c["heads"])
    emb = v * d
    per_layer = (2 * d * d + 2 * kv_dim * d) + 3 * c["ffn"] * d
    tern = nl * per_layer; norm = (2 * nl + 1) * d; total = emb + tern + norm
    tq2 = tern * TQ2_BPP; i2s = tern * I2S_BPP; emb_b = (emb + norm) * 2
    model_b = tq2 + emb_b
    kv = {ctx: 2 * nl * kv_dim * ctx * 1.0625 for ctx in (4096, 16384, 32768)}
    gib = lambda b: round(b / 2**30, 4)
    return {"label": label, "config": dict(c), "total_params": total,
            "ternary_params": tern, "emb_params": emb, "kv_dim": kv_dim,
            "tq2_gib": gib(tq2), "i2s_gib": gib(i2s), "emb_fp16_gib": gib(emb_b),
            "model_tq2_gib": gib(model_b),
            "kv_q8_gib": {str(k): gib(x) for k, x in kv.items()},
            "residency_gib": {str(k): round(gib(model_b + x) + RUNTIME_GIB, 4)
                              for k, x in kv.items()},
            "fits_gib": {str(m): gib(model_b + kv[32768]) + RUNTIME_GIB <= m
                         for m in (8, 16, 24, 32, 64)},
            # bounds only, labelled: full model read / token
            "bw_ceiling_tok_s": round(bandwidth_gbs * 1e9 / model_b, 2),
            "bw_ceiling_basis": f"{bandwidth_gbs} GB/s / model bytes, upper bound",
            "gops_for_10_tok_s": round(tern * 10 / 1e9, 2),
            "tok_s_at_measured_t1_0p55_gops": round(0.55e9 / tern, 4),
            "tok_s_at_unmeasured_t2_82p8_gops": round(82.8e9 / tern, 3),
            "per_layer_ternary_params": per_layer,
            "per_layer_i2s_tiles_32kb": math.ceil(per_layer * I2S_BPP / TILE_BYTES),
            "kv_bytes_per_token_layer": 2 * kv_dim * 1.0625}

def tile_32kb(label):
    """Compiler tile working set: I2_S weight rows + int8 activation vec."""
    c = CONFIGS[label]; d = c["dim"]; row_b = d * I2S_BPP
    rows = int((TILE_BYTES - d) // row_b)  # activation d bytes int8 resident
    b = budget(label)
    return {"label": label, "tile_bytes": TILE_BYTES,
            "capacity": {"fp32_params": TILE_BYTES // 4, "fp16_params": TILE_BYTES // 2,
                         "i2s_trits": TILE_BYTES * 4,
                         "tq2_params": int(TILE_BYTES / TQ2_BPP)},
            "gemv_rows_per_tile": rows, "row_bytes_i2s": row_b,
            "activation_bytes_int8": d,
            "weight_tiles_full_pass": math.ceil(b["ternary_params"] * I2S_BPP
                                                / max(1, rows * row_b)),
            "layers": c["layers"],
            "verdict": "streaming window; whole layer exceeds tile"
                       if b["per_layer_i2s_tiles_32kb"] > 1 else "layer fits tile"}

def memsys_fetch_tile(docs=5290, dim=32):
    """Fetch/MemSys trit index vs 32KB: dim32 pack = 8 B/doc I2_S.
    Text/KG residency is separate and dominates; trit index is not it."""
    per_doc = dim // 4
    return {"dim": dim, "bytes_per_doc_i2s": per_doc,
            "docs_per_32kb_tile": TILE_BYTES // per_doc,
            "corpus_docs": docs, "corpus_index_bytes": docs * per_doc,
            "corpus_tiles": math.ceil(docs * per_doc / TILE_BYTES),
            "strat384_index_bytes": 384 * per_doc, "strat384_fits_tile": 384 * per_doc <= TILE_BYTES,
            "fetch_capacity_rows_default": 100000,
            "fetch_index_bytes_at_capacity": 100000 * per_doc,
            "note": "etch q>=0.50 / drift<0.18 thresholds scale-invariant; "
                    "brute drift search O(N*dim), ham_index exact for N>1000"}

def sorting_1080p(width=1920, height=1080, bytes_per_elem=8, bandwidth_gbs=120.0):
    n = width * height
    radix_traffic = 4 * 2 * n * bytes_per_elem  # 4 passes, read+write
    return {"pixels": n, "elem_bytes_key_index": bytes_per_elem,
            "buffer_mb": round(n * bytes_per_elem / 1e6, 3),
            "tiles_32kb": math.ceil(n * bytes_per_elem / TILE_BYTES),
            "comparison_sort_comparisons": int(n * math.log2(n)),
            "radix4_traffic_mb": round(radix_traffic / 1e6, 2),
            "radix4_ms_at_bandwidth": round(radix_traffic / (bandwidth_gbs * 1e9) * 1000, 3),
            "frame_ms_60hz": 16.667,
            "verdict": "cheap as radix/streaming (~7% of frame at BW bound); "
                       "not cheap as in-tile comparison sort: buffer is "
                       f"{math.ceil(n * bytes_per_elem / TILE_BYTES)} tiles"}

def claim_audit():
    """Grok-post claims as relayed by Cloud; X content itself pending.
    Every multiplier derived or marked unmeasured. No invented source."""
    dens_theory = 32 / THEORY_BITS; dens_i2s = 32 / 2; dens_tq2 = 32 / (TQ2_BPP * 8)
    b4 = budget("4B")
    eff_4b = (b4["total_params"] * 4) / (b4["model_tq2_gib"] * 2**30)
    return [
        {"claim": "array+compute sort scales past ~8 layers vs imageblock "
                  "tile mem ~32KB hard limit",
         "verdict": "partially_derived",
         "derivation": "32KB holds 131072 I2_S trits / 8192 FP32. One 4B-class "
                       f"layer = {b4['per_layer_i2s_tiles_32kb']} tiles I2_S, "
                       f"KV/token/layer {b4['kv_bytes_per_token_layer']:.0f} B "
                       f"(ctx4096 = {b4['kv_bytes_per_token_layer']*4096/32768:.0f} tiles/layer). "
                       "Past-8-layer scaling is therefore tiling/scheduling over a "
                       "streaming window, not tile residency; no layer-count cliff "
                       "at 8 follows from 32KB alone. 6M config here is 12 layers, "
                       f"{budget('6M')['per_layer_i2s_tiles_32kb']} tiles/layer."},
        {"claim": "ternary + I2_S 64-layer state ~20x denser than FP32",
         "verdict": "overstated_as_stored",
         "derivation": f"20x = entropy bound only: 32/log2(3)={dens_theory:.2f}x. "
                       f"Stored I2_S 2 bits/trit = {dens_i2s:.0f}x; TQ2_0 2.25 bits "
                       f"= {dens_tq2:.2f}x; 4B-class whole model incl FP16 emb = "
                       f"{eff_4b:.2f}x vs FP32-all. Layer count cancels: density is "
                       "per-param, 64 layers multiplies numerator and denominator."},
        {"claim": "NEON/MLX packed kernels 87x GEMV T2",
         "verdict": "unmeasured",
         "derivation": "No NEON/MLX on this x86 host; watts_measured=false. Local "
                       "anchors: T1 ctypes vs T0 SWAR 1.6505/0.0623=26.5x; NumPy vs "
                       "scalar 27.7x; notebook 82.8 GOPS vs measured NumPy "
                       "0.34-0.55 GOPS would be 151-244x kernel-only. 87x sits "
                       "between incompatible baselines; accept only with same-shape "
                       "same-host T0/T2 timing on ARM."},
        {"claim": "full-screen sorting cheap", **sorting_1080p(),
         "verdict": "derived_with_method_caveat"},
        {"claim": "array 10-80x efficient",
         "verdict": "not_derivable_as_stated",
         "derivation": "Range spans 8x with no workload, baseline, or unit "
                       "(tok/s? J/op? sort ms?). Bounded pieces: density 14.2-16x "
                       "stored, measured kernel step 26.5x T0->T1, radix sort "
                       "1.11 ms BW-bound at 1080p. A single 10-80x efficiency "
                       "number is not a measurement."},
    ]

def flip(label="4B", generator=None, prev="0" * 16):
    """Inject scale config into inference rails. Any local generator may
    propose 4 trits (scale, tile, sort, chain); chain +1 never legal,
    illegal rejected-not-repaired. Config itself is deterministic."""
    if label not in CONFIGS: raise ValueError(f"unknown scale {label!r}")
    b, t = budget(label), tile_32kb(label)
    accepted, trits = True, [1, 1, 1, -1]
    if generator is not None:
        if not callable(generator): raise ValueError("generator must be a local callable")
        q = quantize_generator_output(
            generator({"protocol": SCALING_PROTOCOL, "scale": label}), n=4)
        trits = q["trits"]; accepted = trits[3] != 1
    pack = pack_i2s_hex(trits)
    note = (f"scaling flip {label} params={b['total_params']} layers={b['config']['layers']} "
            f"model_gib={b['model_tq2_gib']} tiles_layer={b['per_layer_i2s_tiles_32kb']} "
            f"accepted={accepted} model_pull=false")
    return {"accepted": accepted, "label": label, "budget": b, "tile": t,
            "trits": trits, "i2s_hex": pack, "receipt": gaia_receipt(note, prev, pack)}

def inference(label="4B", prev="0" * 16):
    f = flip(label, prev=prev)
    return {"label": label, "budget": f["budget"], "tile": f["tile"],
            "memsys_fetch": memsys_fetch_tile(), "sorting": sorting_1080p(),
            "claims": claim_audit(), "i2s_hex": f["i2s_hex"],
            "receipt": f["receipt"]}

if __name__ == "__main__":
    import json
    print(json.dumps({k: budget(k) for k in CONFIGS}, indent=1))

# --- FPGA kev-gpt KV260 context (relayed figures, audited not sourced) ---
def pack_trits5(trits):
    """Base-243 packing: 5 trits/byte (3^5=243<256) = 1.6 bits/weight.
    This, not I2_S 2bpw, is what makes ternary 2.5x vs INT4 4bpw.
    Exact integer codec, golden roundtrip bit-exact."""
    vals = [int(t) + 1 for t in trits]
    if any(v not in (0, 1, 2) for v in vals): raise ValueError("trit must be -1,0,1")
    out = bytearray()
    for i in range(0, len(vals), 5):
        chunk = vals[i:i + 5] + [1] * (5 - len(vals[i:i + 5]))
        acc = 0
        for v in chunk: acc = acc * 3 + v
        out.append(acc)
    return bytes(out)

def unpack_trits5(data, n):
    out = []
    for b in data:
        if b > 242: raise ValueError("base243 byte >242: corrupt/reserved")
        chunk = []
        for _ in range(5):
            chunk.append(b % 3 - 1); b //= 3
        out.extend(reversed(chunk))
    return out[:n]

def fpga_kev_audit(params=3_160_000, on_chip_mb=3.0):
    """Audit relayed KV260 kev-gpt figures by derivation only."""
    w_mb = params * 0.5 / 1e6  # INT4
    return {"params": params, "int4_weight_mb": round(w_mb, 4),
            "agg_tok_s_n16": 59965, "per_stream_tok_s": round(59965 / 16, 2),
            "single_tok_s_t128": 19242, "agg_over_single": round(59965 / 19242, 3),
            "agg_gops_implied": round(params * 59965 / 1e9, 2),
            "single_gops_implied": round(params * 19242 / 1e9, 2),
            "weight_traffic_gbs_if_reread_per_token": round(w_mb * 1e6 * 59965 / 1e9, 2),
            "weight_traffic_gbs_batch_shared": round(w_mb * 1e6 * 59965 / 16 / 1e9, 3),
            "cliff_params_int4_at_on_chip": int(on_chip_mb * 1e6 / 0.5),
            "cliff_6p3m_int4_mb": 6.3e6 * 0.5 / 1e6,
            "ddr_arm_tok_s": 11, "ddr_weight_traffic_mb_s": round(3.15e6 * 11 / 1e6, 2),
            "ddr_arm_mops_implied": round(6.3e6 * 11 / 1e6, 2),
            "cliff_ratio_single": round(19242 / 11, 1),
            "ternary_1p6bpw_mb": {"6M": 6e6 * 1.6 / 8 / 1e6, "10M": 10e6 * 1.6 / 8 / 1e6},
            "capacity_params_at_on_chip": {
                "int4_4bpw": int(on_chip_mb * 1e6 * 8 / 4),
                "ternary_base243_1p6bpw": int(on_chip_mb * 1e6 * 8 / 1.6),
                "ternary_i2s_2bpw": int(on_chip_mb * 1e6 * 8 / 2),
                "ternary_tq2_2p25bpw": int(on_chip_mb * 1e6 * 8 / 2.25)},
            "extension_vs_int4": 4 / 1.6,
            "verdict": "arithmetic exact; cliff is residency (6M INT4=3.0MB "
                       "boundary, 6.3M=3.15MB spills), DDR/Arm 11 tok/s is "
                       "compute-bound (34.7 MB/s traffic, 69 Mops/s), not DDR-BW. "
                       "1.6bpw requires base-243 codec; I2_S stored gives 12M "
                       "not 15M capacity. Char-token vocab/KV not in figures: "
                       "emb+KV residency unaccounted, goldens bit-exact "
                       "consistent with integer codec + deterministic receipts."}

def compiler_bound(params, bpw, on_chip_mb=3.0, batch=16,
                   ops_per_cycle=1024, clock_mhz=200, sram_gbs=100.0,
                   ddr_gbs=10.0):
    """Bench clone of compiler-accelerator bound vs trit-pack formats.
    tok/s = min(compute, weight-traffic) bound; residency flips traffic
    source SRAM->DDR. Assumptions explicit, not measured silicon."""
    w_b = params * bpw / 8; resident = w_b <= on_chip_mb * 1e6
    compute_tok_s = ops_per_cycle * clock_mhz * 1e6 * batch / params / batch
    bw = sram_gbs if resident else ddr_gbs
    traffic_tok_s = bw * 1e9 / w_b * batch  # weights shared across batch step
    return {"params": params, "bpw": bpw, "weight_mb": round(w_b / 1e6, 4),
            "resident_on_chip": resident, "batch": batch,
            "compute_bound_tok_s": round(compute_tok_s, 1),
            "traffic_bound_tok_s": round(traffic_tok_s, 1),
            "bound_tok_s": round(min(compute_tok_s, traffic_tok_s), 1),
            "assumptions": f"{ops_per_cycle} ops/cyc @{clock_mhz}MHz, "
                           f"{'SRAM' if resident else 'DDR'} {bw} GB/s, batch-shared weights"}
