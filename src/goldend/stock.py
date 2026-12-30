# SPDX-License-Identifier: MIT
"""JuniorStock math inference as additive Goldend protocol data.

Parity sources:
- JuniorHome ports/osai/juniorllm/engine.py stock_adapter:
  returns -> scale=mean|returns| -> trits at 0.5*scale -> score=sum/n
  -> side buy/sell/hold -> notional_c=min(25000,|score|*25000) cents
  -> qty=(notional_c/100)/price. Paper-only, broker false.
- JuniorStock src/juniorstock/gate/local_paper.py evaluate:
  paper_only always, kill switch JUNIORSTOCK_KILL_SWITCH env or arg,
  non-finite qty/price rejected, notional qty*price capped
  MAX_NOTIONAL=25000.0 (dollars, gate.max_aggregate) -- distinct unit
  from adapter cap_c=25000 (cents); both preserved, never conflated.
- goldend.actives quant lock 07:05-09:05 ET, strict HH:MM.

Additive only: no broker/live path exists in this module. Inference
emits a Goldend receipt; I2_S is a note, not an address/KEM.
"""
from __future__ import annotations
import math, os, statistics
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .actives import quant_locked

PAPER_ONLY = True
BROKER = False
CAP_C = 25_000            # adapter notional cap, cents ($250/order)
MAX_NOTIONAL = 25_000.0   # gate aggregate cap, dollars (local_paper)
KILL_SWITCH_ENV = "JUNIORSTOCK_KILL_SWITCH"
QUANT_LOCK_ET = ("07:05", "09:05")

STOCK_PROTOCOL = {
    "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
    "paper_only": PAPER_ONLY, "broker": BROKER,
    "cap_c": CAP_C, "max_notional": MAX_NOTIONAL,
    "kill_switch_env": KILL_SWITCH_ENV,
    "quant_lock_et": QUANT_LOCK_ET,
    "flags": dict(FLAGS),
    "math": "returns->mean|ret| scale->trits@0.5*scale->score=sum(trits)/n",
}

def kill_switch_engaged() -> bool:
    return os.environ.get(KILL_SWITCH_ENV, "").strip().lower() in ("1", "true", "yes")

def normalize_side(side: str) -> str:
    s = side.strip().lower()
    if s in ("buy", "b", "long"): return "buy"
    if s in ("sell", "s", "short"): return "sell"
    raise ValueError(f"invalid_side:{side}")

def _reject(reason, **extra):
    return {"pass": False, "reason": reason, "paper": True,
            "paper_only": PAPER_ONLY, "broker": BROKER, **extra}

def evaluate(ticker, side, qty, limit_price, *, kill_switch=None,
             max_notional=MAX_NOTIONAL):
    """local_paper.evaluate parity, exact keys/reasons."""
    if kill_switch is None: kill_switch = kill_switch_engaged()
    if kill_switch: return _reject("kill_switch_engaged")
    try: side_n = normalize_side(side)
    except ValueError as e: return _reject(str(e))
    if not (math.isfinite(qty) and math.isfinite(limit_price)) or qty <= 0 or limit_price <= 0:
        return _reject("invalid_qty_or_price")
    notional = qty * limit_price
    if notional > max_notional:
        return _reject("notional_cap_exceeded", notional=notional,
                       max_notional=max_notional)
    return {"pass": True, "reason": "ok", "paper": True,
            "paper_only": PAPER_ONLY, "ticker": ticker, "side": side_n,
            "qty": qty, "limit_price": limit_price, "notional": notional,
            "max_notional": max_notional, "protocol": PROTOCOL,
            "model_pull": False, "broker": BROKER}

def returns_to_trits(returns):
    vals = [float(x) for x in returns]
    if not all(math.isfinite(x) for x in vals):
        raise ValueError("non_finite_return")
    scale = statistics.mean(abs(x) for x in vals) if vals else 0.0
    scale = scale or 1e-9
    trits = [1 if x > 0.5 * scale else -1 if x < -0.5 * scale else 0 for x in vals]
    return trits, scale

def stock_adapter(returns, ticker="TEST", price=100.0, *, hhmm=None,
                  kill_switch=None):
    """engine.stock_adapter parity + quant-lock additive gate.

    hhmm=None (default) preserves adapter behavior exactly; an ET
    HH:MM inside 07:05-09:05 blocks with reason quant_lock.
    """
    trits, scale = returns_to_trits(returns)
    score = sum(trits) / max(1, len(trits))
    side = "buy" if score > 0 else "sell" if score < 0 else "hold"
    notional_c = min(CAP_C, int(abs(score) * CAP_C))
    qty = round((notional_c / 100) / price, 6) if price else 0
    locked = quant_locked(hhmm, touches_quant=True)
    gate = killed = None
    if side != "hold" and not locked:
        gate = evaluate(ticker, side, qty, price, kill_switch=kill_switch)
        killed = evaluate(ticker, side, qty, price, kill_switch=True)
    elif locked:
        gate = _reject("quant_lock", quant_lock_et=QUANT_LOCK_ET)
    return {"trits": trits, "scale": scale, "score": round(score, 4),
            "side": side, "ticker": ticker, "price": price, "qty": qty,
            "notional_c": notional_c, "cap_c": CAP_C,
            "max_notional": MAX_NOTIONAL, "paper_only": PAPER_ONLY,
            "broker": BROKER, "quant_locked": locked,
            "gate": gate, "kill_switch_test": killed,
            "i2s_hex": pack_i2s_hex(trits[:8], "gaia"),
            "i2s_hex_ms": pack_i2s_hex(trits[:8], "ms")}

def inference(returns, ticker="TEST", price=100.0, *, hhmm=None,
              kill_switch=None, prev="0" * 16):
    """Math inference -> gate -> Goldend receipt (additive protocol data)."""
    r = stock_adapter(returns, ticker, price, hhmm=hhmm,
                      kill_switch=kill_switch)
    note = (f"juniorstock inference {ticker} side={r['side']} "
            f"score={r['score']} notional_c={r['notional_c']} paper_only")
    r["receipt"] = gaia_receipt(note, prev, r["i2s_hex"])
    r["protocol"] = PROTOCOL; r["rate"] = RATE; r["bind"] = BIND
    r["flags"] = dict(FLAGS)
    return r

__all__ = ["PAPER_ONLY", "BROKER", "CAP_C", "MAX_NOTIONAL",
           "KILL_SWITCH_ENV", "QUANT_LOCK_ET", "STOCK_PROTOCOL",
           "kill_switch_engaged", "normalize_side", "evaluate",
           "returns_to_trits", "stock_adapter", "inference"]
