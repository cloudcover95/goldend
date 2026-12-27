# SPDX-License-Identifier: MIT
"""stocksnode internalized: financial tensor q_mark, ticker hunt, telemetry.
Parity: src/stocksnode/core/financial_tensor.py (pure-python rows, no
numpy), engines/ticker_hunter.py thresholds, config/node_config.py
TICKER_NET/Q_THRESHOLD, telemetry/global_registry.py buffers+restricted
gate. Dropped: yfinance fetch, FastAPI, parquet/pandas (fetch/socket
flags false; caller supplies local rows). Paper/local only.
Model-agnostic generator, legal-gated by hunt signal presence."""
from __future__ import annotations
import math
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output

TICKER_NET = ["BTC-USD", "ETH-USD", "SOL-USD", "SPY", "QQQ", "TSLA", "NVDA", "MSTR"]
Q_THRESHOLD = 0.82
H_BAR_MKT = 0.01
RESTRICTED = {"01_Legal", "02_Assets"}
STOCKSNODE_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                       "flags": dict(FLAGS), "slot": 12, "plane": "stock",
                       "paper_only": True,
                       "generator": "callable(context)->floats|trits, model_pull=false"}

def _mean(xs): return sum(xs) / len(xs)
def _std(xs):
    m = _mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs))

def process_manifold(C, H, L, h_bar_mkt=H_BAR_MKT):
    """Rows = tickers, cols = time. Exact source formulas, stdlib only."""
    if C and not isinstance(C[0], (list, tuple)): C, H, L = [C], [H], [L]
    spot, z_score, q_mark, turtle = [], [], [], []
    for c, h, l in zip(C, H, L):
        c = [float(v) for v in c]; T = len(c)
        mean, std = _mean(c), max(_std(c), 1e-8)
        z = (c[-1] - mean) / std
        rets = [(c[i + 1] - c[i]) / max(c[i], 1e-8) for i in range(T - 1)]
        base_vol = _std(rets) if rets else 0.0
        recent = _std(rets[-10:]) if T > 10 else base_vol
        q = 1.0 - math.exp(-abs(z) * (recent / max(base_vol, h_bar_mkt)))
        spot.append(c[-1]); z_score.append(z); q_mark.append(q)
        turtle.append((c[-1] - l[-1]) / (h[-1] - l[-1] + 1e-8))
    return {"spot": spot, "z_score": z_score, "q_mark": q_mark,
            "turtle_alignment": turtle}

class DeltaQ:
    """Source compute_delta_q state: first call zeros, then diff."""
    def __init__(self): self._prev_q = None
    def compute(self, current_q):
        if self._prev_q is None:
            self._prev_q = list(current_q)
            return [0.0] * len(current_q)
        delta = [a - b for a, b in zip(current_q, self._prev_q)]
        self._prev_q = list(current_q)
        return delta

def hunt(metrics, active_tickers, delta_q, q_threshold=Q_THRESHOLD):
    """Signal iff q > threshold or |delta_q| > 0.10 (source hunter)."""
    hits = []
    for i, ticker in enumerate(active_tickers):
        q = metrics["q_mark"][i]
        if q > q_threshold or abs(delta_q[i]) > 0.10:
            hits.append({"ticker": ticker, "q_mark": q,
                         "spot": metrics["spot"][i],
                         "turtle_alignment": metrics["turtle_alignment"][i],
                         "delta_q": delta_q[i]})
    return {"signals_found": len(hits), "hits": hits}

class TelemetryRegistry:
    """In-memory buffers; restricted zones rejected, no parquet write."""
    def __init__(self):
        self.buffers = {"WEB3_FINANCE": [], "HUNTER_SIGNALS": [], "LLM_REPORTS": []}
    def ingest(self, node_id, data, source="local"):
        if any(z in str(source).split("/") for z in RESTRICTED):
            return False
        self.buffers.setdefault(node_id, []).append(dict(data))
        return True
    def tail(self, node_id, limit=100):
        return list(self.buffers.get(node_id, [])[-limit:])
    def flush(self, node_id):
        self.buffers[node_id] = []

def _demo_rows():
    base = [100.0 + i * 0.5 + (3.0 if i % 7 == 0 else 0.0) for i in range(60)]
    return [base], [[v + 1.0 for v in base]], [[v - 1.0 for v in base]]

def inference(C=None, H=None, L=None, tickers=None, prev="0" * 16):
    if C is None: C, H, L = _demo_rows()
    tickers = tickers or TICKER_NET[:len(C)]
    m = process_manifold(C, H, L)
    dq = DeltaQ().compute(m["q_mark"])
    h = hunt(m, tickers, dq)
    trits = [1 if m["q_mark"][0] > Q_THRESHOLD else 0,
             1 if m["z_score"][0] > 0 else -1, 1, 0]
    pack = pack_i2s_hex(trits)
    note = f"stocksnode q={m['q_mark'][0]:.4f} z={m['z_score'][0]:.4f} signals={h['signals_found']} paper=true"
    return {"metrics": m, "delta_q": dq, "hunt": h, "i2s_hex": pack,
            "receipt": gaia_receipt(note, prev, pack)}

def generate_hunt(generator, C=None, H=None, L=None, tickers=None, prev="0" * 16):
    """Any local generator -> 4 trits (hunt, size, hedge, hold);
    legal gate: hunt +1 requires >=1 hunt signal, never repaired."""
    if not callable(generator): raise ValueError("generator must be a local callable")
    r = inference(C, H, L, tickers, prev)
    q = quantize_generator_output(
        generator({"metrics": r["metrics"], "signals": r["hunt"]["signals_found"],
                   "protocol": STOCKSNODE_PROTOCOL}), n=4)
    t = q["trits"]
    legal = not (t[0] == 1 and r["hunt"]["signals_found"] == 0)
    note = f"stocksnode generate trits={t} legal={legal} paper=true model_pull=false"
    return {"accepted": legal, "trits": t, "i2s_hex": q["i2s_hex"],
            "receipt": gaia_receipt(note, prev, q["i2s_hex"])}
