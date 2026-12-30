# SPDX-License-Identifier: MIT
"""pointstream121 — end-user point data streams for the
goldend protocol. Generic by design: a point is
(stream_id, t, values) from any end-user source
(device, app, sensor, UI) — no domain naming, no
vertical logic in the protocol layer.

Mechanics:
  push() buffers points per stream; each full window
  (default 16 points) is packed through gamma
  (junior_absmean): the window embedding is the
  per-dimension mean vector, quantized to trits with
  its gamma scale and gaia I2_S hex.
  Every window seals a gaia receipt chained per stream
  (prev close -> close), so a stream is a tamper-
  evident sequence of window packs.
  flush() seals a partial window, labelled partial.
  query() runs the scorer gate (11*dot - 9*ham_L1,
  dim-scaled -320) over sealed windows — the same
  horizon discipline as the rest of the stack:
  below-gate windows are not returned, ever.
Protocol: goldend-osai-omega/1, rate 0.05 surfaced on
every seal; loopback only; nothing is fetched, pulled,
or written anywhere by this module.
"""
from __future__ import annotations

from .core import PROTOCOL, RATE, junior_absmean, gaia_receipt
from .gamma_scale121 import gamma_of

GATE = -320
WINDOW = 16


class PointStream:
    def __init__(self, window=WINDOW):
        self.window = int(window)
        self._buf = {}
        self._prev = {}
        self.sealed = []  # [{stream, pack, receipt}]

    def push(self, stream_id, t, values):
        buf = self._buf.setdefault(stream_id, [])
        buf.append((t, [float(v) for v in values]))
        if len(buf) >= self.window:
            return self._seal(stream_id, partial=False)
        return None

    def flush(self, stream_id):
        if self._buf.get(stream_id):
            return self._seal(stream_id, partial=True)
        return None

    def _seal(self, stream_id, partial):
        pts = self._buf.pop(stream_id)
        dim = len(pts[0][1])
        mean = [sum(p[1][d] for p in pts) / len(pts)
                for d in range(dim)]
        g = gamma_of(mean)
        prev = self._prev.get(stream_id, "0" * 16)
        receipt = gaia_receipt(
            f"pointstream {stream_id} n={len(pts)} "
            f"partial={partial}", prev, g["i2s_hex"])
        self._prev[stream_id] = receipt["close"]
        rec = {"stream": stream_id, "n": len(pts),
               "partial": partial, "gamma": g["gamma"],
               "trits": g["trits"], "i2s_hex": g["i2s_hex"],
               "t_first": pts[0][0], "t_last": pts[-1][0],
               "receipt": receipt, "rate": RATE}
        self.sealed.append(rec)
        return rec


def _score(a, b):
    return (11 * sum(x * y for x, y in zip(a, b))
            - 9 * sum(abs(x - y) for x, y in zip(a, b)))


def query(sealed, probe_values, top=3):
    """Gate scan over sealed window packs. The probe is
    quantized with its own gamma; below-gate windows
    abstain (not returned)."""
    g = gamma_of([float(v) for v in probe_values])
    q = g["trits"]
    gate = GATE * len(q) // 64 if len(q) > 64 else GATE // max(1, 64 // max(len(q), 1))
    hits = []
    for rec in sealed:
        tr = rec["trits"]
        if len(tr) != len(q):
            continue
        s = _score(q, tr)
        if s >= gate:
            hits.append((rec["stream"], s, rec["receipt"]["close"]))
    hits.sort(key=lambda kv: -kv[1])
    return hits[:top]


def pointstream121_status():
    return {"module": "pointstream121", "protocol": PROTOCOL,
            "rate": RATE, "window_default": WINDOW,
            "gate": GATE, "domain_naming": "none (generic)",
            "fetch": False, "model_pull": False}
