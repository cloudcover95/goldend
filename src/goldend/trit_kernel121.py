# SPDX-License-Identifier: MIT
"""Stage121 (unpackaged): parity-gated array-gate dispatch receipt.

Stage119 Next item closed: the zero-dict array gate
(trit_kernel119.gate_array) is wired into the horizon dispatch
receipt path as a CANDIDATE only. Canonical horizon stays
batch keys + list gate (trit_kernel115.horizon_batch_gate);
the candidate path is taken only when the caller opts in AND
parity_vs_list_gate is exact at the requested gate. On any
parity mismatch the dispatch falls back to the canonical list
gate and REPORTS the fallback in the receipt — never silent,
never repaired. Gate-320 held, boundary inside (key == gate_key
stays), empty rejected. C11 horizon scan probe-only never
dispatched; argmin = batch keys+max. Gaia I2_S internal, MS
labelled export only. Registry28/22 pin:live Land26/Sea27/
goldend28, composite slot=None probe-only. Goldend
goldend-osai-omega/1 rate0.05 loopback127.0.0.1 flags
mint/socket/fetch/model_pull/ue5_launch/ml_kem=false. GOPS
wall base-243, JEPA SIGReg trit-only no SVD,
watts_measured=false x86. No .so shipped.
"""
from __future__ import annotations
import hashlib
from array import array
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from .trit_kernel115 import horizon_batch_gate, KERNEL_IDENTITY
from .trit_kernel119 import gate_array, parity_vs_list_gate, GATE_KEY

CANONICAL_PATH = "batch_keys+gate"
CANDIDATE_PATH = "batch_keys+gate_array_candidate"


def dispatch_receipt(keys, gate_key=GATE_KEY, candidate=False):
    """Horizon dispatch receipt. candidate=False -> canonical
    list gate. candidate=True -> array gate only on exact parity
    vs the list gate at this gate_key; mismatch falls back to
    canonical and is flagged fallback=true in the receipt."""
    if not isinstance(keys, array):
        keys = array("i", [int(k) for k in keys])
    if len(keys) == 0:
        raise ValueError("empty keys rejected")
    g = int(gate_key)
    path, fallback, parity = CANONICAL_PATH, False, None
    if candidate:
        parity = parity_vs_list_gate(keys, g)
        if parity["parity_exact"]:
            inside, mask, n_in = gate_array(keys, g)
            path = CANDIDATE_PATH
        else:
            fallback = True
    if path == CANONICAL_PATH:
        ref = horizon_batch_gate(list(keys), g)
        inside, mask, n_in = ref["inside"], ref["mask"], ref["inside_count"]
    n = len(keys)
    return {"gate_key": g, "n": n, "inside_count": n_in,
            "escaped_count": n - n_in,
            "inside_sha256": hashlib.sha256(
                array("I", inside).tobytes()).hexdigest(),
            "mask_sha256": hashlib.sha256(bytes(mask)).hexdigest(),
            "path": path, "candidate_requested": bool(candidate),
            "parity_exact": None if parity is None else parity["parity_exact"],
            "fallback": fallback,
            "canonical_default": CANONICAL_PATH,
            "c_horizon_scan": "probe_only_never_dispatch",
            "kernel_identity": KERNEL_IDENTITY}


def status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 134,
            "stage": 121, "gate_key": GATE_KEY,
            "canonical_default": CANONICAL_PATH,
            "candidate_path": CANDIDATE_PATH,
            "candidate_rule": "opt_in_and_parity_exact_else_reported_fallback",
            "c_horizon_scan": "probe_only_never_dispatch",
            "argmin": "batch_keys+max",
            "gaia": "i2s_internal_ms_labelled_export_only",
            "watts_measured": False,
            "receipt": gaia_receipt("trit_kernel121")}
