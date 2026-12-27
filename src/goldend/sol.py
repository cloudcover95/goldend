# SPDX-License-Identifier: MIT
"""JuniorSOL internalized: trit side commit, rolling z-score port chain,
local CU note pack. Parity: sol_trit_side.py, sol_trit_zscore_commit.py,
scripts/sol_cu_prod.py. Hex is a receipt, not an account: mint/socket/
layer_one false, no chain submit, no rpc. Source pack MSB-first kept as
msb_pack; gaia receipt pack LSB-first, labelled. Model-agnostic
generator, legal-gated: submit/mint/rpc trits must never be +1."""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output
from .quant import msb_pack, msb_unpack, side_commit

PORTS = ("Home", "OSai", "FieldCore", "Flagstaff", "JuniorLLM")
SOL_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                "flags": dict(FLAGS), "slot": 14, "plane": "vault",
                "chain_submit": False, "rpc": False,
                "generator": "callable(context)->floats|trits, model_pull=false"}

def rate_step(x): return x * RATE

def rolling_z(series, window=5):
    if window < 2: raise ValueError("window must be >= 2")
    xs = [float(x) for x in series]; out = []
    for i, x in enumerate(xs):
        w = xs[max(0, i - window + 1):i + 1]
        if len(w) < 2: out.append(0.0); continue
        m = sum(w) / len(w)
        sd = math.sqrt(sum((v - m) ** 2 for v in w) / len(w))
        out.append(0.0 if sd == 0 else (x - m) / sd)
    return out

def zscore_trits(series, window=5, z=1.0):
    if z <= 0: raise ValueError("z must be > 0")
    return [1 if v > z else (-1 if v < -z else 0)
            for v in rolling_z(series, window)]

def port_chain(port_series, window=5, z=1.0, prev="0" * 16):
    result = {}
    for port in PORTS:
        if port not in port_series: continue
        t = zscore_trits(port_series[port], window, z)
        pk = msb_pack(t)
        prev = side_commit(prev, pk, port)
        result[port] = {"trits": t, "pack": pk.hex(), "commit": prev}
    return {"ports": result, "close": prev}

def pack_note(note):
    xs = [float((ord(c) % 13) - 6) for c in (note or "x")]
    s = sum(abs(x) for x in xs) or 1.0
    g = s / len(xs) + 1e-7
    trit = []
    for x in xs:
        q = round(x / g)
        trit.append(1 if q > 1 else (-1 if q < -1 else int(q)))
    zeros = sum(1 for t in trit if t == 0) / max(1, len(trit))
    return {"app": "JuniorSOL", "note": note, "gamma": g,
            "sparsity": zeros, "trits": trit,
            "chain_submit": False, "rpc": False,
            "credit_union": "local-ledger", "protocol": PROTOCOL}

def inference(series=None, prev="0" * 16):
    series = series or {p: [100 + ((k * (i + 3)) % 7) * 4 for k in range(10)]
                        for i, p in enumerate(PORTS)}
    chain = port_chain(series, prev=prev)
    last = [chain["ports"][p]["trits"][-1] for p in PORTS if p in chain["ports"]]
    pack = pack_i2s_hex(last + [0] * (4 - len(last) % 4))
    note = f"sol ports={len(chain['ports'])} close={chain['close']} chain_submit=false rpc=false"
    return {"chain": chain, "note_pack": pack_note("member share"),
            "i2s_hex": pack, "receipt": gaia_receipt(note, prev, pack)}

def generate_memo(generator, prev="0" * 16):
    """Any local generator -> 4 trits (submit, mint, rpc, side);
    legal gate: first three must not be +1, never repaired."""
    if not callable(generator): raise ValueError("generator must be a local callable")
    q = quantize_generator_output(
        generator({"protocol": SOL_PROTOCOL}), n=4)
    t = q["trits"]
    legal = all(v != 1 for v in t[:3])
    note = f"sol generate trits={t} legal={legal} chain_submit=false model_pull=false"
    return {"accepted": legal, "trits": t, "i2s_hex": q["i2s_hex"],
            "receipt": gaia_receipt(note, prev, q["i2s_hex"])}
