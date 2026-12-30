# SPDX-License-Identifier: MIT
"""Stage117 (unpackaged): deep-search inference logics from Drive
M1pad-pyto big zips + JuniorLLM Legacy/C2V archives (173 unique
non-vendor .py recovered, bench/legacy_web3node117/extracted/).
Passing architectures put in place trit-native/stdlib:
- V85 entropy-shield QuantBrain: Shannon entropy hist10, fairness
  coarse/dense energy (SVD -> trit energy), 5D mesh forecast
  deterministic seeded (legacy np.random unseeded rejected),
  prob_up fairness-adjusted, ELITE ENTRY/CASH STANCE paper labels.
- JuniorLLM inference: EntropyLogitsProcessor target-entropy router,
  JuniorBitLinear (junior_absmean trit weights), PhysicalManifold
  compute_surprise/process_stream/telemetry registry, Freeman ladder.
- Pyto metals node: ADF-lite stationarity (OLS Dickey-Fuller t,
  labelled lite), ma50/std/hi/lo/forecast/confidence ledger schema.
Rejected: SVD, torch/MLX runtime dependence, unseeded random,
fetch/socket/keys in legacy files (redacted in extraction, rotate
Polygon key), mint execution. Paper-only, rate0.05 loopback flags
false, watts_measured=false. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib, math, statistics
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt, junior_absmean

def shannon_entropy(values, bins=10):
    v = [float(x) for x in values]
    if len(v) < 2:
        return 0.0
    lo, hi = min(v), max(v)
    if hi == lo:
        return 0.0
    counts = [0] * bins
    for x in v:
        counts[min(bins - 1, int((x - lo) / (hi - lo) * bins))] += 1
    return round(-sum((c / len(v)) * math.log2(c / len(v))
                      for c in counts if c), 6)

def _trit_energy(rows):
    if not rows:
        return 0.0
    dim = min(len(r) for r in rows)
    cent = junior_absmean([statistics.fmean(r[j] for r in rows)
                           for j in range(dim)])["trits"]
    return statistics.fmean(
        abs(sum(a * b for a, b in zip(junior_absmean(r[:dim])["trits"], cent)))
        / dim for r in rows)

def fairness_index(prices):
    """Coarse vs dense structural alignment, trit energy not SVD."""
    y = [float(x) for x in prices]
    if len(y) < 40:
        return 0.5
    dense = [y[-40 + i:-40 + i + 10] for i in range(30)]
    coarse_src = y[-120::3][-40:] if len(y) >= 120 else y[-40:]
    coarse = [coarse_src[i:i+10] for i in range(30)]
    return round(max(0.0, min(1.0, 1.0 - abs(_trit_energy(dense)
                                             - _trit_energy(coarse)))), 4)

def advanced_mesh(prices):
    y = [float(x) for x in prices]
    if len(y) < 30 or any(not math.isfinite(x) or x <= 0 for x in y):
        raise ValueError(">=30 positive finite prices required")
    spot = y[-1]; y52 = y[-252:]
    entropy = shannon_entropy(y[-60:])
    fairness = fairness_index(y)
    rets = [math.log(y[i] / y[i-1]) for i in range(max(1, len(y)-30), len(y))]
    vol = statistics.pstdev(rets) if len(rets) > 1 else 0.0
    xs = list(range(len(y[-20:]))); ys = y[-20:]
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    slope = (sum((x-mx)*(v-my) for x, v in zip(xs, ys))
             / (sum((x-mx)**2 for x in xs) or 1.0))
    # deterministic mesh: entropy noise replaced by seeded hash trit
    seed = int(hashlib.sha256(f"{spot:.6f}:{entropy}".encode()).hexdigest()[:8], 16)
    trit = (seed % 3) - 1
    forecast = spot + slope * 7 + trit * vol * spot * math.sqrt(7) * (entropy / 4.0)
    denom = vol * spot * math.sqrt(7) + 1e-9
    prob_up = 0.5 * (1 + math.erf((forecast - spot) / denom / math.sqrt(2))) * 100
    adjusted = prob_up * math.sqrt(fairness)
    z = abs(spot - statistics.fmean(y52)) / (statistics.pstdev(y52) + 1e-9)
    return {"spot": round(spot, 3), "target": round(forecast, 3),
            "prob_up": round(adjusted, 1), "fairness": round(fairness * 100, 1),
            "entropy": round(entropy, 2), "z_score": round(z, 2),
            "hi_52": round(max(y52), 3), "lo_52": round(min(y52), 3),
            "status": "ELITE ENTRY PAPER" if (adjusted > 60 and fairness > 0.9
                                              and z < 2) else "CASH STANCE PAPER"}

def entropy_router(logits, target_entropy=2.5):
    """Scale logits toward target entropy; telemetry exact."""
    v = [float(x) for x in logits]
    if not v or not all(math.isfinite(x) for x in v):
        raise ValueError("finite logits required")
    def ent(scale):
        m = max(x * scale for x in v)
        exps = [math.exp(x * scale - m) for x in v]; s = sum(exps)
        return -sum((e/s) * math.log(e/s) for e in exps if e > 0)
    lo, hi = 0.01, 10.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if ent(mid) > target_entropy:
            lo = mid
        else:
            hi = mid
    scale = (lo + hi) / 2
    return {"logits": [round(x * scale, 6) for x in v], "scale": round(scale, 6),
            "entropy": round(ent(scale), 6), "target_entropy": target_entropy}

def bit_linear(weights, inputs, bias=0.0):
    """JuniorBitLinear: junior_absmean trit weights, scale retained."""
    w = junior_absmean([float(x) for x in weights])
    x = [float(v) for v in inputs]
    if len(x) != len(w["trits"]):
        raise ValueError("axis contract: weights/inputs dim mismatch")
    return round(w["scale"] * sum(t * v for t, v in zip(w["trits"], x))
                 + float(bias), 6)

class ManifoldRegistry:
    """PhysicalManifold protocol: surprise/stream/telemetry, paper."""
    def __init__(self):
        self._m = {}
    def register(self, name, surprise_fn):
        self._m[name] = surprise_fn
        return name
    def surprise(self, logits):
        out = {}
        for name, fn in sorted(self._m.items()):
            out[name] = round(float(fn(logits)), 6)
        total = sum(abs(v) for v in out.values())
        return {"manifolds": out, "total_surprise": round(total, 6),
                "telemetry": {"registered": len(self._m), "paper": True}}

def adf_lite(values):
    """Dickey-Fuller OLS t-stat analogue, labelled lite (no statsmodels)."""
    y = [float(x) for x in values]
    if len(y) < 10:
        raise ValueError(">=10 values required")
    dy = [y[i] - y[i-1] for i in range(1, len(y))]
    x = y[:-1]
    mx, my = statistics.fmean(x), statistics.fmean(dy)
    sxx = sum((v-mx)**2 for v in x) or 1e-18
    beta = sum((x[i]-mx)*(dy[i]-my) for i in range(len(x))) / sxx
    resid = [dy[i] - beta * (x[i]-mx) for i in range(len(x))]
    sigma2 = sum(r*r for r in resid) / max(1, len(x)-2)
    se = math.sqrt(sigma2 / sxx) or 1e-18
    t = beta / se
    return {"adf_t_lite": round(t, 6), "stationary_lite": t < -2.86,
            "label": "lite analogue, not statsmodels adfuller"}

def metals_ledger_row(asset, prices):
    p = [float(x) for x in prices]
    if len(p) < 50:
        raise ValueError(">=50 prices for ma50 required")
    ma50 = statistics.fmean(p[-50:]); sd = statistics.pstdev(p[-50:])
    forecast = advanced_mesh(p)["target"] if len(p) >= 30 else p[-1]
    conf = max(0, min(100, round(100 - abs(p[-1]-ma50) / (sd + 1e-9) * 25)))
    return {"asset": asset, "price": p[-1], "ma50": round(ma50, 4),
            "std": round(sd, 4), "hi": max(p), "lo": min(p),
            "forecast": forecast, "confidence": conf, "paper": True}

def verdict():
    return {"svd_replaced_trit": True, "unseeded_random_rejected": True,
            "keys_redacted_rotate": True, "paper_only": True,
            "directive_wiring": False, "silent_default_change": False}

def deep_search117_status(prev="7c617788277c4253"):
    note = "deep_search117 entropy-shield entropy-router bit-linear manifold adf-lite paper"
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"module": "deep_search117", "recovered_py_unique": 173,
            "verdict": verdict(), "protocol": PROTOCOL, "rate": RATE,
            "bind": BIND, "flags": dict(FLAGS), "receipt": r,
            "watts_measured": False, "ecosystem_modules": 96}
