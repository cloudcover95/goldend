# SPDX-License-Identifier: MIT
"""Stage119 (unpackaged): array-based horizon gate for trit kernel.

Stage115 Next item: Python list/dict gate was ~half of batch+gate
at corpus scale (mask/inside list construction). This slice adds a
zero-dict array gate over batch keys: keys as array('i'), inside
indices as array('I'), mask as bytes. Canonical horizon unchanged:
batch keys + gate ALWAYS, gate-320 held, boundary inside
(key == gate_key stays), C11 horizon scan probe-only never
dispatched, argmin = batch keys+max. Parity exact vs
trit_kernel115.horizon_batch_gate (bench/trit_kernel119_bench.py).
Gaia I2_S internal, MS labelled export only (trit_kernel115).
Registry28/22 pin:live Land26/Sea27/goldend28, composite
slot=None probe-only. Goldend goldend-osai-omega/1 rate0.05
loopback127.0.0.1 flags mint/socket/fetch/model_pull/ue5_launch/
ml_kem=false. GOPS wall base-243, JEPA SIGReg trit-only no SVD,
watts_measured=false x86. No .so shipped.
"""
from __future__ import annotations
import hashlib
from array import array
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from .trit_kernel115 import horizon_batch_gate, KERNEL_IDENTITY

GATE_KEY = -320


def gate_array(keys, gate_key=GATE_KEY):
    """Zero-dict gate. keys: array('i')/list of int route keys.
    Returns (inside array('I'), mask bytes, inside_count).
    Boundary inside; empty rejected, never repaired."""
    if not isinstance(keys, array):
        keys = array("i", [int(k) for k in keys])
    if len(keys) == 0:
        raise ValueError("empty keys rejected")
    g = int(gate_key)
    inside = array("I")
    mask = bytearray(len(keys))
    append = inside.append
    for i, k in enumerate(keys):
        if k >= g:
            append(i)
            mask[i] = 1
    return inside, bytes(mask), len(inside)


def gate_receipt(keys, gate_key=GATE_KEY):
    inside, mask, n_in = gate_array(keys, gate_key)
    n = len(mask)
    return {"gate_key": int(gate_key), "n": n,
            "inside_count": n_in, "escaped_count": n - n_in,
            "inside_sha256": hashlib.sha256(
                inside.tobytes()).hexdigest(),
            "mask_sha256": hashlib.sha256(mask).hexdigest(),
            "path": "batch_keys+gate_array",
            "c_horizon_scan": "probe_only_never_dispatch",
            "kernel_identity": KERNEL_IDENTITY}


def parity_vs_list_gate(keys, gate_key=GATE_KEY):
    """Exact parity vs stage115 list/dict gate; mismatch reported."""
    ref = horizon_batch_gate(list(keys), gate_key)
    inside, mask, n_in = gate_array(keys, gate_key)
    ok = (list(inside) == ref["inside"]
          and list(mask) == ref["mask"]
          and n_in == ref["inside_count"])
    return {"parity_exact": ok, "n": len(ref["mask"]),
            "inside_count": n_in, "gate_key": int(gate_key)}


def status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 98,
            "stage": 119, "gate_key": GATE_KEY,
            "path": "batch_keys+gate_array",
            "c_horizon_scan": "probe_only_never_dispatch",
            "argmin": "batch_keys+max",
            "gaia": "i2s_internal_ms_labelled_export_only",
            "watts_measured": False,
            "receipt": gaia_receipt("trit_kernel119")}
