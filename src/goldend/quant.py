# SPDX-License-Identifier: MIT
"""JuniorQuant internalized: Wilder RSI trits, Winsor gammas, quant error.
Parity: src/trit_rsi_commit.py, src/trit_series.py, src/winsor_clip.py.
Note source pack() is MSB-first i2s (0->0,1->1,-1->2), kept as msb_pack;
gaia receipt pack is LSB-first pack_i2s_hex, labelled, never conflated.
Paper/local only. Model-agnostic generator, legal-gated by RSI band."""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output

PORTS = ("Home", "OSai", "FieldCore", "Flagstaff", "JuniorLLM")
GENESIS = "0" * 16
EPS = 1e-8
QUANT_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                  "flags": dict(FLAGS), "slot": 11, "plane": "stock",
                  "paper_only": True,
                  "generator": "callable(context)->floats|trits, model_pull=false"}

def center(xs):
    if not xs: return []
    mu = sum(xs) / float(len(xs))
    return [x - mu for x in xs]

def delta(xs):
    if not xs: return []
    return [0.0] + [xs[i] - xs[i - 1] for i in range(1, len(xs))]

def rsi(xs, period):
    if period < 1: raise ValueError("period must be >= 1")
    out = [50.0] * len(xs)
    if len(xs) <= period: return out
    d = [xs[i] - xs[i - 1] for i in range(1, len(xs))]
    up = sum(max(v, 0.0) for v in d[:period]) / period
    dn = sum(max(-v, 0.0) for v in d[:period]) / period
    def val(u, w):
        if u == 0 and w == 0: return 50.0
        return 100.0 if w == 0 else 100.0 - 100.0 / (1.0 + u / w)
    out[period] = val(up, dn)
    for i in range(period, len(d)):
        up = (up * (period - 1) + max(d[i], 0.0)) / period
        dn = (dn * (period - 1) + max(-d[i], 0.0)) / period
        out[i + 1] = val(up, dn)
    return out

def rsi_trits(xs, period=14, lo=30.0, hi=70.0):
    if not 0.0 <= lo < hi <= 100.0: raise ValueError("need 0 <= lo < hi <= 100")
    return [1 if r > hi else (-1 if r < lo else 0) for r in rsi(xs, period)]

_ENC = {0: 0, 1: 1, -1: 2}
_DEC = {0: 0, 1: 1, 2: -1}

def msb_pack(trits):
    """Source layout: 2-bit i2s codes MSB-first, zero-padded (not gaia LSB)."""
    acc = bits = 0; out = bytearray()
    for t in trits:
        if t not in _ENC: raise ValueError("trit must be -1, 0 or 1")
        acc = (acc << 2) | _ENC[t]; bits += 2
        if bits == 8: out.append(acc); acc = bits = 0
    if bits: out.append(acc << (8 - bits))
    return bytes(out)

def msb_unpack(data, n):
    out = []
    for b in data:
        for s in (6, 4, 2, 0): out.append(_DEC[(b >> s) & 3])
    return out[:n]

def side_commit(prev, pk, text):
    return hashlib.sha256(prev.encode() + pk + text.encode()).hexdigest()[:16]

def percentile(xs, q):
    s = sorted(xs)
    if not s: raise ValueError("empty")
    k = (len(s) - 1) * q / 100.0
    lo, hi = math.floor(k), math.ceil(k)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)

def winsor_clip(w, lo_q=5.0, hi_q=95.0):
    lo, hi = percentile(w, lo_q), percentile(w, hi_q)
    return [min(max(x, lo), hi) for x in w]

def gamma_absmean(w): return sum(abs(x) for x in w) / len(w)

def gamma_drop(w):
    a = sorted(abs(x) for x in w)
    keep = a[:len(a) - len(a) // 16] or a
    return sum(keep) / len(keep)

def gamma_clip(w, q=95.0):
    a = [abs(x) for x in w]; p = percentile(a, q)
    return sum(min(x, p) for x in a) / len(a)

GAMMAS = {"absmean": gamma_absmean, "drop": gamma_drop, "clip": gamma_clip}

def ternarize(w, gamma):
    g = gamma + EPS
    return [max(-1, min(1, round(x / g))) for x in w]

def int4(w):
    s = max(abs(x) for x in w) / 7.0 or 1.0
    return [max(-7, min(7, round(x / s))) * s for x in w]

def rel_l2(w, q):
    num = math.sqrt(sum((a - b) ** 2 for a, b in zip(w, q)))
    den = math.sqrt(sum(a * a for a in w)) or 1.0
    return num / den

def trit_error(w, gamma_name="absmean"):
    g = GAMMAS[gamma_name](w); t = ternarize(w, g)
    return {"gamma": gamma_name, "scale": g, "trits": t,
            "rel_l2": rel_l2(w, [x * g for x in t])}

def error_bound(w, text="winsor|0.05", prev=GENESIS):
    trit = {k: trit_error(w, k) for k in GAMMAS}
    best = min(trit.values(), key=lambda r: r["rel_l2"])
    return {"ok": True, "rate": RATE,
            "trit_rel_l2": {k: round(v["rel_l2"], 4) for k, v in trit.items()},
            "int4_rel_l2": round(rel_l2(w, int4(w)), 4),
            "best": best["gamma"],
            "close": side_commit(prev, msb_pack(best["trits"]), text)}

def inference(xs=None, period=3, prev=GENESIS):
    xs = xs or [10.0, 11.0, 12.0, 13.0, 14.0, 13.0, 11.0, 9.0, 7.0, 5.0]
    tr = rsi_trits(xs, period)
    eb = error_bound(center(xs))
    pack = pack_i2s_hex(tr)
    note = f"quant rsi_last={rsi(xs, period)[-1]:.2f} trit={tr[-1]} best={eb['best']} paper=true"
    return {"rsi": rsi(xs, period), "trits": tr, "error_bound": eb,
            "msb_pack_hex": msb_pack(tr).hex(), "i2s_hex": pack,
            "receipt": gaia_receipt(note, prev, pack)}

def generate_signal(generator, xs=None, period=3, prev=GENESIS):
    """Any local generator -> 4 trits (long, short, size, hold);
    legal gate: long +1 requires last RSI trit != +1 (not overbought)."""
    if not callable(generator): raise ValueError("generator must be a local callable")
    xs = xs or [10.0, 11.0, 12.0, 13.0, 14.0, 13.0, 11.0, 9.0, 7.0, 5.0]
    q = quantize_generator_output(
        generator({"xs": xs, "rsi": rsi(xs, period),
                   "protocol": QUANT_PROTOCOL}), n=4)
    t = q["trits"]
    legal = not (t[0] == 1 and rsi_trits(xs, period)[-1] == 1)
    note = f"quant generate trits={t} legal={legal} paper=true model_pull=false"
    return {"accepted": legal, "trits": t, "i2s_hex": q["i2s_hex"],
            "receipt": gaia_receipt(note, prev, q["i2s_hex"])}
