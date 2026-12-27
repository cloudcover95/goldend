# SPDX-License-Identifier: MIT
"""JuniorFetch internalized offline: trit memory mesh, no fetch/network.
Parity: gaia_bridge._vec/_pack (sha256 vec dim32, absmean thr 0.5*scale,
gaia I2_S), omni_math q_mark=1-exp(-|z|*delta/base) round4, tda_mesh
etch_threshold=0.50, bit-drift search threshold 0.18 normalized ham.
MLX/QR/SVD path dropped: trit compute only, model-agnostic embedder
callable plugs in (default sha256 vec), model_pull=false."""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, junior_absmean, gaia_receipt
from .frameforge import quantize_generator_output

ETCH_THRESHOLD = 0.50
DRIFT_THRESHOLD = 0.18
DIM = 32
FETCH_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                  "flags": dict(FLAGS), "slot": 6, "plane": "notes",
                  "fetch": False, "network": False,
                  "generator": "callable(context)->floats|trits, model_pull=false"}

def vec(text, dim=DIM):
    h = hashlib.sha256(str(text).encode()).digest()
    return [((h[i % len(h)] / 255.0) * 2 - 1) for i in range(dim)]

def q_mark(z_score, delta=0.5, base=0.1, h_bar=0.01):
    safe = base if base > 0 else h_bar
    return round(1.0 - math.exp(-(abs(z_score) * (delta / safe))), 4)

class TritMesh:
    """Local doc mesh: etch if q_mark>=0.50, search by bit drift <0.18."""
    def __init__(self, capacity=100000, embedder=None):
        self.capacity = capacity
        self.embedder = embedder  # any local callable text->floats, or None
        self.rows = []  # (text, trits, q)
    def _trits(self, text):
        vals = list(self.embedder(text)) if self.embedder else vec(text)
        return junior_absmean(vals)["trits"]
    def etch(self, text, z_score=1.8):
        q = q_mark(z_score)
        if q < ETCH_THRESHOLD:
            return {"etched": False, "q_mark": q}
        trits = self._trits(text)
        self.rows.append((str(text), trits, q))
        if len(self.rows) > self.capacity:
            self.rows.pop(0)
        return {"etched": True, "q_mark": q, "i2s_hex": pack_i2s_hex(trits),
                "active": sum(1 for t in trits if t), "n": len(trits)}
    def bit_drift_search(self, query, threshold=DRIFT_THRESHOLD):
        qt = self._trits(query)
        out = []
        for i, (text, trits, q) in enumerate(self.rows):
            n = min(len(qt), len(trits))
            drift = sum(1 for a, b in zip(qt[:n], trits[:n]) if a != b) / n if n else 1.0
            if drift < threshold:
                out.append({"index": i, "text": text, "drift": drift, "q_mark": q})
        return sorted(out, key=lambda r: r["drift"])

def inference(text="JuniorFetch", prev="0" * 16):
    mesh = TritMesh()
    e = mesh.etch(text)
    hits = mesh.bit_drift_search(text)
    pack = e.get("i2s_hex", "")
    note = f"fetch etch q={e['q_mark']} hits={len(hits)} drift0={hits[0]['drift'] if hits else None} offline=true"
    return {"etch": e, "hits": hits, "i2s_hex": pack,
            "receipt": gaia_receipt(note, prev, pack)}

def generate_query(generator, prev="0" * 16):
    """Any local generator -> 8 query trits; legal gate: non-empty energy."""
    if not callable(generator): raise ValueError("generator must be a local callable")
    q = quantize_generator_output(generator({"protocol": FETCH_PROTOCOL}), n=8)
    legal = any(t != 0 for t in q["trits"])
    note = f"fetch generate trits={q['trits']} legal={legal} model_pull=false"
    return {"accepted": legal, "trits": q["trits"], "i2s_hex": q["i2s_hex"],
            "receipt": gaia_receipt(note, prev, q["i2s_hex"])}
