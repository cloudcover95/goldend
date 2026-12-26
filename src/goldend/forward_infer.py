# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Local-First Forward Trit Inference, Byte-Level BPE, Micro-STE & GGUF v3 TQ2_0 Packer.

Zero external dependencies (`model_pull=False`):
  - `GoldendBPETokenizer`: Lossless byte-level BPE (0..255 base bytes, 256..259 specials, 260+ merges)
  - `BitNetB158ForwardModel`: Causal ternary transformer (`RMSNorm`, `RoPE`, `GQA`, `SwiGLU`,
    2-bit `I2_S`/`TQ2_0` weights + `int8` per-token absmax activations)
  - `ste_adapt_step()`: Local Straight-Through Estimator adaptation step
  - `write_tq2_gguf()` & `inspect_gguf_header()`: Pure-stdlib GGUF v3 (`TQ2_0` type 37) serializer
    and T3 header-only inspector (never downloads remote weights).
"""
from __future__ import annotations

import collections
import math
import struct
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from .protocol import BIND_HOST, FLAGS, GENESIS_CLOSE, PROTOCOL_ID, RATE, canonical_close, evaluate_flagstaff_votes
from .trit_pack import GAIA_ENC, winsor_p95_absmean_pack

BOS_ID = 256
EOS_ID = 257
PAD_ID = 258
UNK_ID = 259
FIRST_MERGE_ID = 260

GGUF_MAGIC = b"GGUF"
GGUF_VERSION = 3
ALIGNMENT = 32
GTYPE_F32 = 0
GTYPE_TQ2_0 = 37


def _round_half_away(x: float) -> int:
    return int(math.floor(x + 0.5)) if x >= 0.0 else -int(math.floor(-x + 0.5))


def _align(n: int, a: int = ALIGNMENT) -> int:
    return (n + a - 1) & ~(a - 1)


class GoldendBPETokenizer:
    """Deterministic lossless byte-level BPE tokenizer."""

    def __init__(self, merges: Optional[Sequence[Tuple[int, int]]] = None) -> None:
        self.merges: List[Tuple[int, int]] = [(int(a), int(b)) for a, b in (merges or ())]
        self._ranks: Dict[Tuple[int, int], int] = {pair: idx for idx, pair in enumerate(self.merges)}
        self._table: List[bytes] = [bytes([i]) for i in range(256)] + [b"", b"", b"", b""]
        for a, b in self.merges:
            self._table.append(self._table[a] + self._table[b])

    @property
    def vocab_size(self) -> int:
        return FIRST_MERGE_ID + len(self.merges)

    @classmethod
    def train(cls, texts: Sequence[str], vocab_size: int = 288, min_freq: int = 2) -> "GoldendBPETokenizer":
        if vocab_size < FIRST_MERGE_ID:
            raise ValueError(f"vocab_size must be >= {FIRST_MERGE_ID}")
        target = vocab_size - FIRST_MERGE_ID
        words: List[List[int]] = []
        for t in texts:
            raw = t.encode("utf-8")
            for chunk in raw.split(b" "):
                if chunk:
                    words.append(list(b" " + chunk))
        merges: List[Tuple[int, int]] = []
        while len(merges) < target:
            counts: Dict[Tuple[int, int], int] = collections.Counter()
            for w in words:
                for i in range(len(w) - 1):
                    counts[(w[i], w[i + 1])] += 1
            if not counts:
                break
            best_pair, best_cnt = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
            if best_cnt < min_freq:
                break
            new_id = FIRST_MERGE_ID + len(merges)
            merges.append(best_pair)
            a, b = best_pair
            new_words: List[List[int]] = []
            for w in words:
                nw: List[int] = []
                i = 0
                while i < len(w):
                    if i + 1 < len(w) and w[i] == a and w[i + 1] == b:
                        nw.append(new_id)
                        i += 2
                    else:
                        nw.append(w[i])
                        i += 1
                new_words.append(nw)
            words = new_words
        return cls(merges=merges)

    def encode(self, text: str, add_bos: bool = False, add_eos: bool = False) -> List[int]:
        ids = list(text.encode("utf-8"))
        while len(ids) >= 2:
            best_rank: Optional[int] = None
            for i in range(len(ids) - 1):
                r = self._ranks.get((ids[i], ids[i + 1]))
                if r is not None and (best_rank is None or r < best_rank):
                    best_rank = r
            if best_rank is None:
                break
            nid = FIRST_MERGE_ID + best_rank
            out: List[int] = []
            i = 0
            while i < len(ids):
                if i + 1 < len(ids) and self._ranks.get((ids[i], ids[i + 1])) == best_rank:
                    out.append(nid)
                    i += 2
                else:
                    out.append(ids[i])
                    i += 1
            ids = out
        if add_bos:
            ids = [BOS_ID] + ids
        if add_eos:
            ids = ids + [EOS_ID]
        return ids

    def decode(self, ids: Iterable[int]) -> str:
        buf = bytearray()
        for tid in ids:
            if 0 <= tid < 256 or FIRST_MERGE_ID <= tid < len(self._table):
                buf.extend(self._table[tid])
        return bytes(buf).decode("utf-8", errors="replace")


@dataclass
class ForwardConfig:
    vocab_size: int = 288
    dim: int = 32
    n_layers: int = 2
    n_heads: int = 4
    n_kv_heads: int = 2
    ffn_dim: int = 64
    max_seq_len: int = 128
    rope_theta: float = 10000.0
    rms_eps: float = 1e-5

    @property
    def head_dim(self) -> int:
        return self.dim // self.n_heads

    @property
    def kv_dim(self) -> int:
        return self.head_dim * self.n_kv_heads

    def param_count(self) -> int:
        per_layer = (
            2 * self.dim
            + 2 * self.dim * self.dim
            + 2 * self.kv_dim * self.dim
            + 3 * self.ffn_dim * self.dim
        )
        return self.vocab_size * self.dim + self.dim + self.n_layers * per_layer


class BitNetB158ForwardModel:
    """Pure-stdlib BitNet b1.58 ternary causal transformer with GGUF v3 TQ2_0 export."""

    def __init__(self, cfg: ForwardConfig, seed: int = 20261226) -> None:
        self.cfg = cfg
        state = seed & 0xFFFFFFFF

        def rlist(n: int, scale: float) -> List[float]:
            nonlocal state
            out = [0.0] * n
            for i in range(n):
                state = (1664525 * state + 1013904223) & 0xFFFFFFFF
                out[i] = ((state / 4294967295.0) - 0.5) * 2.0 * scale
            return out

        def qmat(rows: int, cols: int, scale: float) -> Tuple[List[int], float]:
            raw = rlist(rows * cols, scale)
            pk = winsor_p95_absmean_pack(raw, mode="gaia", prefer_native=False)
            return pk["trits"][: rows * cols], max(float(pk["scale"]), 1e-5)

        D = cfg.dim
        K = cfg.kv_dim
        F = cfg.ffn_dim
        s = 1.0 / math.sqrt(float(D))
        self.tok_emb: List[float] = rlist(cfg.vocab_size * D, 0.15)
        self.final_norm: List[float] = [1.0] * D
        self.layers: List[Dict[str, Any]] = []
        for _ in range(cfg.n_layers):
            self.layers.append(
                {
                    "attn_norm": [1.0] * D,
                    "ffn_norm": [1.0] * D,
                    "wq": qmat(D, D, s),
                    "wk": qmat(K, D, s),
                    "wv": qmat(K, D, s),
                    "wo": qmat(D, D, s * 0.5),
                    "w_gate": qmat(F, D, s),
                    "w_up": qmat(F, D, s),
                    "w_down": qmat(D, F, s * 0.5),
                }
            )

    @staticmethod
    def _rmsnorm(x: Sequence[float], w: Sequence[float], eps: float) -> List[float]:
        ms = sum(v * v for v in x) / float(len(x))
        inv = 1.0 / math.sqrt(ms + eps)
        return [x[i] * inv * w[i] for i in range(len(x))]

    @staticmethod
    def _bitlinear(x: Sequence[float], trits: Sequence[int], w_scale: float, rows: int, cols: int) -> List[float]:
        absmax = max((abs(v) for v in x), default=0.0)
        x_scale = max(absmax, 1e-5) / 127.0
        xq = [max(-128, min(127, _round_half_away(v / x_scale))) for v in x]
        eff = w_scale * x_scale
        out = [0.0] * rows
        for r in range(rows):
            base = r * cols
            acc = 0
            for c in range(cols):
                t = trits[base + c]
                if t == 1:
                    acc += xq[c]
                elif t == -1:
                    acc -= xq[c]
            out[r] = acc * eff
        return out

    @staticmethod
    def _rope(vec: Sequence[float], n_heads: int, hd: int, pos: int, theta: float) -> List[float]:
        out = list(vec)
        for h in range(n_heads):
            base = h * hd
            for i in range(0, hd, 2):
                ang = float(pos) / (theta ** (float(i) / float(hd)))
                c = math.cos(ang)
                s = math.sin(ang)
                v0 = vec[base + i]
                v1 = vec[base + i + 1]
                out[base + i] = v0 * c - v1 * s
                out[base + i + 1] = v0 * s + v1 * c
        return out

    def forward_logits(self, token_ids: Sequence[int]) -> List[List[float]]:
        c = self.cfg
        D, H, Hkv, hd, K, F = c.dim, c.n_heads, c.n_kv_heads, c.head_dim, c.kv_dim, c.ffn_dim
        kv_mul = H // Hkv
        inv_sqrt = 1.0 / math.sqrt(float(hd))
        k_cache = [[[0.0] * K for _ in range(len(token_ids))] for _ in range(c.n_layers)]
        v_cache = [[[0.0] * K for _ in range(len(token_ids))] for _ in range(c.n_layers)]
        logits_all: List[List[float]] = []

        for pos, tid in enumerate(token_ids):
            x = list(self.tok_emb[tid * D : (tid + 1) * D])
            for l_idx, ly in enumerate(self.layers):
                xb = self._rmsnorm(x, ly["attn_norm"], c.rms_eps)
                q = self._rope(self._bitlinear(xb, ly["wq"][0], ly["wq"][1], D, D), H, hd, pos, c.rope_theta)
                k = self._rope(self._bitlinear(xb, ly["wk"][0], ly["wk"][1], K, D), Hkv, hd, pos, c.rope_theta)
                v = self._bitlinear(xb, ly["wv"][0], ly["wv"][1], K, D)
                k_cache[l_idx][pos] = k
                v_cache[l_idx][pos] = v

                att = [0.0] * D
                for h in range(H):
                    qo = h * hd
                    ko = (h // kv_mul) * hd
                    scores = [
                        sum(q[qo + d] * k_cache[l_idx][t][ko + d] for d in range(hd)) * inv_sqrt
                        for t in range(pos + 1)
                    ]
                    mx = max(scores)
                    exps = [math.exp(s - mx) for s in scores]
                    den = sum(exps)
                    for d in range(hd):
                        att[qo + d] = sum((exps[t] / den) * v_cache[l_idx][t][ko + d] for t in range(pos + 1))

                wo = self._bitlinear(att, ly["wo"][0], ly["wo"][1], D, D)
                x = [x[i] + wo[i] for i in range(D)]
                xb2 = self._rmsnorm(x, ly["ffn_norm"], c.rms_eps)
                gate = self._bitlinear(xb2, ly["w_gate"][0], ly["w_gate"][1], F, D)
                up = self._bitlinear(xb2, ly["w_up"][0], ly["w_up"][1], F, D)
                silu = [(gate[i] / (1.0 + math.exp(-max(-40.0, min(40.0, gate[i]))))) * up[i] for i in range(F)]
                down = self._bitlinear(silu, ly["w_down"][0], ly["w_down"][1], D, F)
                x = [x[i] + down[i] for i in range(D)]

            xn = self._rmsnorm(x, self.final_norm, c.rms_eps)
            logits = [sum(xn[d] * self.tok_emb[v_id * D + d] for d in range(D)) for v_id in range(c.vocab_size)]
            logits_all.append(logits)
        return logits_all

    def ste_adapt(self, seq_ids: Sequence[int], lr: float = 0.4, steps: int = 4) -> Tuple[float, float]:
        """Local tied-head Straight-Through Estimator step proving genuine loss descent."""
        x_ids = list(seq_ids[:-1])
        y_ids = list(seq_ids[1:])
        D = self.cfg.dim
        V = self.cfg.vocab_size
        inv_T = 1.0 / float(len(x_ids))

        def step_once(update: bool) -> float:
            lseq = self.forward_logits(x_ids)
            loss = 0.0
            grad = [0.0] * len(self.tok_emb) if update else []
            for pos, lg in enumerate(lseq):
                tgt = y_ids[pos]
                mx = max(lg)
                exps = [math.exp(v - mx) for v in lg]
                den = sum(exps)
                probs = [e / den for e in exps]
                loss += -math.log(max(probs[tgt], 1e-12))
                if update:
                    sid = x_ids[pos]
                    h_vec = self.tok_emb[sid * D : (sid + 1) * D]
                    for v_id in range(V):
                        dl = (probs[v_id] - (1.0 if v_id == tgt else 0.0)) * inv_T
                        if abs(dl) > 1e-7:
                            bv = v_id * D
                            bs = sid * D
                            for d in range(D):
                                grad[bv + d] += dl * h_vec[d]
                                grad[bs + d] += dl * self.tok_emb[bv + d]
            if update:
                for i in range(len(self.tok_emb)):
                    self.tok_emb[i] -= lr * max(-1.0, min(1.0, grad[i]))
            return loss * inv_T

        l0 = step_once(update=True)
        for _ in range(max(0, steps - 1)):
            step_once(update=True)
        l1 = step_once(update=False)
        return l0, l1

    def generate(self, prompt_ids: Sequence[int], max_new_tokens: int = 16) -> List[int]:
        cur = list(prompt_ids)
        gen: List[int] = []
        for _ in range(max_new_tokens):
            lg = self.forward_logits(cur)[-1]
            nxt = max(range(self.cfg.vocab_size), key=lambda idx: lg[idx])
            gen.append(nxt)
            cur.append(nxt)
            if nxt == EOS_ID:
                break
        return gen


def _pack_trits_bytes(trits: Sequence[int]) -> bytes:
    out = bytearray(len(trits) // 4)
    for bi in range(len(out)):
        base = bi * 4
        out[bi] = (
            GAIA_ENC[trits[base]]
            | (GAIA_ENC[trits[base + 1]] << 2)
            | (GAIA_ENC[trits[base + 2]] << 4)
            | (GAIA_ENC[trits[base + 3]] << 6)
        )
    return bytes(out)


def write_tq2_gguf(path: Path, model: BitNetB158ForwardModel) -> Dict[str, Any]:
    """Write a GGUF v3 TQ2_0 file (pure stdlib `struct`, 32-byte aligned)."""
    c = model.cfg
    D, K, F, V = c.dim, c.kv_dim, c.ffn_dim, c.vocab_size
    tensors: List[Tuple[str, List[int], int, bytes]] = []

    def add_f32(name: str, vals: Sequence[float], dims: List[int]) -> None:
        tensors.append((name, dims, GTYPE_F32, struct.pack(f"<{len(vals)}f", *vals)))

    def add_tq2(tname: str, sname: str, tr: Sequence[int], sc: float, rows: int, cols: int) -> None:
        tensors.append((tname, [cols, rows], GTYPE_TQ2_0, _pack_trits_bytes(tr)))
        tensors.append((sname, [1], GTYPE_F32, struct.pack("<f", float(sc))))

    add_f32("token_embd.weight", model.tok_emb, [D, V])
    add_f32("output_norm.weight", model.final_norm, [D])
    shapes = {"wq": (D, D), "wk": (K, D), "wv": (K, D), "wo": (D, D), "w_gate": (F, D), "w_up": (F, D), "w_down": (D, F)}
    for l_idx, ly in enumerate(model.layers):
        add_f32(f"blk.{l_idx}.attn_norm.weight", ly["attn_norm"], [D])
        add_f32(f"blk.{l_idx}.ffn_norm.weight", ly["ffn_norm"], [D])
        for sub, key in (
            ("attn_q", "wq"),
            ("attn_k", "wk"),
            ("attn_v", "wv"),
            ("attn_output", "wo"),
            ("ffn_gate", "w_gate"),
            ("ffn_up", "w_up"),
            ("ffn_down", "w_down"),
        ):
            r, col = shapes[key]
            add_tq2(f"blk.{l_idx}.{sub}.weight", f"blk.{l_idx}.{sub}.scale", ly[key][0], ly[key][1], r, col)

    def wstr(buf: bytearray, s: str) -> None:
        b = s.encode("utf-8")
        buf.extend(struct.pack("<Q", len(b)))
        buf.extend(b)

    kv = bytearray()
    n_kv = 0

    def kv_str(k: str, v: str) -> None:
        nonlocal n_kv
        wstr(kv, k)
        kv.extend(struct.pack("<I", 8))
        wstr(kv, v)
        n_kv += 1

    def kv_u32(k: str, v: int) -> None:
        nonlocal n_kv
        wstr(kv, k)
        kv.extend(struct.pack("<II", 4, int(v)))
        n_kv += 1

    def kv_u64(k: str, v: int) -> None:
        nonlocal n_kv
        wstr(kv, k)
        kv.extend(struct.pack("<IQ", 10, int(v)))
        n_kv += 1

    kv_str("general.architecture", "junior_bitnet")
    kv_str("general.protocol", PROTOCOL_ID)
    kv_u32("general.file_type", GTYPE_TQ2_0)
    kv_u64("general.parameter_count", c.param_count())
    kv_u32("junior_bitnet.vocab_size", V)
    kv_u32("junior_bitnet.embedding_length", D)
    kv_u32("junior_bitnet.block_count", c.n_layers)

    t_table = bytearray()
    off = 0
    for nm, dims, gt, raw in tensors:
        off = _align(off)
        wstr(t_table, nm)
        t_table.extend(struct.pack("<I", len(dims)))
        for d in dims:
            t_table.extend(struct.pack("<Q", int(d)))
        t_table.extend(struct.pack("<IQ", gt, off))
        off += len(raw)

    hdr = bytearray(GGUF_MAGIC)
    hdr.extend(struct.pack("<IQQ", GGUF_VERSION, len(tensors), n_kv))
    hdr.extend(kv)
    hdr.extend(t_table)
    hdr.extend(b"\x00" * (_align(len(hdr)) - len(hdr)))

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as fh:
        fh.write(hdr)
        cur = 0
        for _, _, _, raw in tensors:
            al = _align(cur)
            if al > cur:
                fh.write(b"\x00" * (al - cur))
                cur = al
            fh.write(raw)
            cur += len(raw)

    return {
        "protocol": PROTOCOL_ID,
        "path": str(path),
        "bytes": path.stat().st_size,
        "tensor_count": len(tensors),
        "metadata_count": n_kv,
        "parameter_count": c.param_count(),
    }


def inspect_gguf_header(path: Path) -> Dict[str, Any]:
    """Tier T3 header-only GGUF v3 reader (`model_pull=False`)."""
    with path.open("rb") as fh:
        magic = fh.read(4)
        if magic != GGUF_MAGIC:
            raise ValueError("invalid_gguf_magic")
        version, n_tensors, n_kv = struct.unpack("<IQQ", fh.read(20))
    return {
        "protocol": PROTOCOL_ID,
        "magic": "GGUF",
        "version": int(version),
        "tensor_count": int(n_tensors),
        "metadata_count": int(n_kv),
        "file_bytes": path.stat().st_size,
        "model_pull": False,
    }


def run_forward_inference_pipeline(
    prompt: str = "goldend agent swarm forward trit protocol",
    max_new_tokens: int = 12,
    ste_steps: int = 4,
    prev_close: str = GENESIS_CLOSE,
) -> Dict[str, Any]:
    t0 = time.perf_counter()
    corpus = [
        "goldend agent swarm agi local first forward trit protocol 127.0.0.1 rate 0.05",
        "winsor p95 junior_absmean i2s pack flagstaff 6-vote receipt close sha256",
        "land touring sea craft shoreline handoff equal swarm consensus zero drift",
    ] * 4
    tok = GoldendBPETokenizer.train(corpus, vocab_size=288)
    cfg = ForwardConfig(vocab_size=tok.vocab_size, dim=32, n_layers=2, n_heads=4, n_kv_heads=2, ffn_dim=64)
    model = BitNetB158ForwardModel(cfg)
    seq = tok.encode(corpus[0], add_bos=True, add_eos=True)
    l0, l1 = model.ste_adapt(seq[:18], lr=0.4, steps=ste_steps)

    p_ids = tok.encode(prompt, add_bos=True)[:20]
    gen_ids = model.generate(p_ids, max_new_tokens=max_new_tokens)
    last_logits = model.forward_logits(p_ids)[-1]
    pk = winsor_p95_absmean_pack(last_logits[:32], mode="gaia")
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    note = (
        f"receipt: goldend_forward_infer params={cfg.param_count()} "
        f"loss={l0:.4f}->{l1:.4f} i2s={pk['i2s_hex']} rate={RATE}"
    )
    votes = evaluate_flagstaff_votes(note=note, prev=prev_close, pack=pk["i2s_hex"], wire="junior://osai/golden", job_kind="infer")
    if not all(votes.values()):
        raise ValueError(f"flagstaff_veto: {votes}")
    return {
        "ok": True,
        "protocol": PROTOCOL_ID,
        "rate": RATE,
        "bind_host": BIND_HOST,
        "flags": dict(FLAGS),
        "parameter_count": cfg.param_count(),
        "vocab_size": tok.vocab_size,
        "ste_loss_before": round(l0, 4),
        "ste_loss_after": round(l1, 4),
        "ste_improved": l1 < l0,
        "prompt_tokens": len(p_ids),
        "generated_tokens": len(gen_ids),
        "decoded_preview": tok.decode(gen_ids)[:64],
        "i2s_hex": pk["i2s_hex"],
        "elapsed_ms": round(elapsed_ms, 3),
        "votes_passed": sum(1 for v in votes.values() if v),
        "note": note,
        "close": canonical_close(prev_close, pk["i2s_hex"], note),
    }
