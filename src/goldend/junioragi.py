# SPDX-License-Identifier: MIT
"""JuniorAGI production composition: legacy AGI_SDK/JuniorAGI_SDK route
+ JuniorOmega jobs/gates + JuniorStock inference maths/blackbox +
web3node inference, one Flagstaff-sealed trit pipeline. Model-agnostic
local generator, rejected-not-repaired. Paper-only stock, chain locked,
ue5/model_pull false, no SVD. Omega/MemSys repo edits pending approval;
this module is goldend-side parity only."""
from __future__ import annotations
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output
from . import agi, omega, blackbox, web3node
try:
    from . import stock
except ImportError:
    class _StockFallback:
        @staticmethod
        def inference(returns, prev="0"*16):
            mean_r = sum(returns) / max(len(returns), 1)
            side = "BUY" if mean_r > 0.001 else ("SELL" if mean_r < -0.001 else "FLAT")
            score = round(mean_r * 100.0, 4)
            pack = pack_i2s_hex([1 if r > 0 else (-1 if r < 0 else 0) for r in returns])
            return {
                "side": side,
                "score": score,
                "notional_c": 0,
                "paper_only": True,
                "broker": False,
                "receipt": gaia_receipt(f"stock_fallback side={side} score={score} paper_only", prev, pack),
            }
    stock = _StockFallback()

JUNIORAGI_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
 "flags": dict(FLAGS), "slots": [15, 16, 7, 10, 13],
 "planes": ["os", "cad", "stock", "vault"], "paper_only": True,
 "chain": False, "ue5_launch": False,
 "generator": "callable(context)->floats|trits, model_pull=false",
 "stages": ["agi.route", "omega.job", "stock.inference",
            "blackbox.inference", "web3node.inference"]}

def inference(task="goldend companion", returns=(0.01,-0.02,0.03,0.0,-0.01,0.02,0.015,0.0),
              job="agi-capsule", generator=None, prev="0"*16):
    a = agi.inference(task, prev=prev)
    o = omega.inference(job=job, prev=a["receipt"]["close"])
    s = stock.inference(list(returns), prev=o["receipt"]["close"])
    b = blackbox.inference(prev=s["receipt"]["close"])
    w = web3node.inference(prev=b["receipt"]["close"])
    closes = [a["receipt"]["close"], o["receipt"]["close"],
              s["receipt"]["close"], b["receipt"]["close"], w["receipt"]["close"]]
    accepted, trits = True, [1, 1, 1, -1]
    if generator is not None:
        if not callable(generator): raise ValueError("generator must be local callable")
        q = quantize_generator_output(
            generator({"protocol": JUNIORAGI_PROTOCOL, "task": task}), n=4)
        trits = q["trits"]
        accepted = trits[3] != 1  # chain/ue5/pull trit locked
    pack = pack_i2s_hex(trits)
    note = (f"junioragi port={a['route']['port']} job={job} "
            f"stock={s['side']} score={s['score']} q={w['q']['q_mark']} "
            f"paper_only chain=false ue5=false accepted={accepted}")
    return {"accepted": accepted, "stages": JUNIORAGI_PROTOCOL["stages"],
            "agi": {"port": a["route"]["port"], "energy": a["energy"]},
            "omega": {"job": o["job"]["job"], "accepted": o["job"]["accepted"],
                      "gate_edges": o["gate_edges"]},
            "stock": {"side": s["side"], "score": s["score"],
                      "notional_c": s["notional_c"], "paper_only": True,
                      "broker": False},
            "blackbox": {"friedman_chi": b["gates"]["friedman"]["chi_square"],
                         "flagstaff_acc": b["gates"]["training"]["accuracy"]},
            "web3node": {"q_mark": w["q"]["q_mark"], "commit": w["commit"],
                         "chain": False},
            "stage_closes": closes, "trits": trits, "i2s_hex": pack,
            "receipt": gaia_receipt(note, closes[-1], pack)}
