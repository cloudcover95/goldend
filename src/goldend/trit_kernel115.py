# SPDX-License-Identifier: MIT
"""Trit kernel dispatch codification (stage115, unpackaged).

Canonical placement for the layered trit-pack surfaces, measured
pack87 and re-measured stage115 (bench/trit_kernel115_bench.py,
interleaved median, parity exact vs this L0 reference):

  scoring   bitplanes, 2 bit_counts/row (agree/disagree masks):
            key = 29a - 11d - 9(eq + er) == 11*dot - 9*ham,
            ham = trit positions (L1), never popcnt(a ^ b).
  horizon   batch keys + gate, ALWAYS. The C11 per-coordinate
            horizon scan over gaia bytes loses to batch keys at
            dim64 and dim256 (decode scan per coordinate); it is
            retained probe-only for parity, never dispatched.
  argmin    pure-distance D (2*key = 11*eq - D), ties keep first.
            For argmax-key alone batch keys + max wins BOTH
            stage115 cells (corpus dim64 and synthetic dim256;
            C argmin 0.69x/0.59x of batch-keys speed), superseding
            the pack87 clustered cell where C argmin won. C argmin
            is retained probe/stats-only (coords_visited, D), not
            dispatched for argmax-key. Single-host x86, interleaved
            median; contention labelled, verdict revisable only on
            a re-measured cell, not by assertion.
  storage   aggregate base243 (1.6 bpw, z <= 0.375) / BITCOS
            (2-z bpw, z >= 0.40), hysteresis band keeps prev.
  transport gaia I2_S internal (0->0, +1->1, -1->2), strict:
            code 0b11 rejected, never repaired (core.unpack_trits
            is lenient legacy 0b11->0; this boundary is not).
            MS encoding exists only as labelled export.

C11 source: repos/JuniorHome/kernel/c11/tritpack_pure_dist.{h,c},
optional L1, owner goldend, slot=None probe-only, compiled strict
outside the repo to /tmp for bench parity; no .so shipped/staged.
L0 here is the exact fallback for every path. Trit/integer only,
no SVD. Registry28/22 pin:live Land26/Sea27/goldend28.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt, pack_trits
from .trit_filter import route_key_planes, pure_distance, layout_stream
from .jepa import pack_weights, unpack_weights

KERNEL_IDENTITY = ("juniorhome/tritpack_pure_dist/c11-l1-optional"
                   "|slot=None|pin=probe-only|owner=goldend")
COMPILE_FLAGS = ("cc -O2 -ffp-contract=off -std=c11 -Wall -Wextra "
                 "-Werror -shared -fPIC (outside repo, /tmp only)")
GAIA_ENC = {0: 0, 1: 1, -1: 2}
GAIA_DEC = {0: 0, 1: 1, 2: -1}
MS_ENC = {-1: 0, 0: 1, 1: 2}
MS_DEC = {0: -1, 1: 0, 2: 1}
# No measured cell currently dispatches C argmin for argmax-key
# (stage115: batch keys win dim64 corpus and dim256 synthetic).
ARGMIN_C_DISPATCH = False


def check_trits(v, name="vector"):
    v = list(v)
    if not v:
        raise ValueError(f"{name}: empty rejected, not repaired")
    if any(t not in (-1, 0, 1) for t in v):
        raise ValueError(f"{name}: non-trit rejected, not repaired")
    return v


def planes(trits):
    """(pos_int, neg_int, energy); bit i = coordinate i, disjoint."""
    pos = neg = 0
    for i, t in enumerate(check_trits(trits)):
        if t == 1:
            pos |= 1 << i
        elif t == -1:
            neg |= 1 << i
    return pos, neg, bin(pos | neg).count("1")


def batch_keys_l0(query, rows):
    """Exact route keys for all rows, 2 bit_counts per row."""
    q = check_trits(query, "query")
    qp, qn, eq = planes(q)
    keys = []
    for r in rows:
        r = check_trits(r, "row")
        if len(r) != len(q):
            raise ValueError("dim mismatch rejected")
        rp, rn, er = planes(r)
        keys.append(route_key_planes(qp, qn, rp, rn, eq, er))
    if not keys:
        raise ValueError("empty rows rejected")
    return keys


def horizon_batch_gate(keys, gate_key=-320):
    """Canonical horizon: gate over batch keys. Boundary inside
    (key == gate_key stays), matching C scan strict > D_h."""
    keys = [int(k) for k in keys]
    if not keys:
        raise ValueError("empty keys rejected")
    inside = [i for i, k in enumerate(keys) if k >= gate_key]
    return {"gate_key": int(gate_key), "inside": inside,
            "inside_count": len(inside),
            "escaped_count": len(keys) - len(inside),
            "mask": [1 if k >= gate_key else 0 for k in keys],
            "path": "batch_keys+gate"}


def argmin_l0(query, rows):
    """Pure-distance argmin D (== argmax key); ties keep first."""
    q = check_trits(query, "query")
    best = None
    for i, r in enumerate(rows):
        d = pure_distance(q, check_trits(r, "row"))
        if best is None or d["D"] < best["best_dist"]:
            best = {"best_idx": i, "best_dist": d["D"],
                    "best_key": d["key"], "eq": d["eq"]}
    if best is None:
        raise ValueError("empty rows rejected")
    assert 2 * best["best_key"] == 11 * best["eq"] - best["best_dist"]
    return best


def pack_gaia_strict(trits):
    """Internal gaia I2_S bytes (0->0, +1->1, -1->2)."""
    return pack_trits(check_trits(trits), "gaia")


def _unpack_strict(data, n, dec, label):
    data = bytes(data)
    if n <= 0 or len(data) != (n + 3) // 4:
        raise ValueError(f"{label}: byte length mismatch rejected")
    out = []
    for i in range(n):
        code = (data[i >> 2] >> ((i & 3) << 1)) & 3
        if code not in dec:
            raise ValueError(f"{label}: code 0b11 rejected, not repaired")
        out.append(dec[code])
    for i in range(n, len(data) * 4):  # padding must be zero code
        if (data[i >> 2] >> ((i & 3) << 1)) & 3:
            raise ValueError(f"{label}: nonzero padding rejected")
    return out


def unpack_gaia_strict(data, n):
    return _unpack_strict(data, n, GAIA_DEC, "gaia_i2s_internal")


def ms_export_labelled(trits):
    """MS encoding is export-only, always labelled, never internal."""
    t = check_trits(trits)
    return {"label": "ms_export_labelled_not_internal",
            "i2s_hex_ms": pack_trits(t, "ms").hex(),
            "gaia_i2s_hex_internal": pack_trits(t, "gaia").hex(),
            "n": len(t)}


def unpack_ms_labelled(data, n):
    return _unpack_strict(data, n, MS_DEC, "ms_export_labelled")


def layered_pack(rows, prev_format=None):
    """Storage + transport + scoring layers over rows, all exact
    roundtrips asserted: base243/BITCOS aggregate storage, gaia
    strict per row, bitplane energies for 2-bitcount scoring."""
    rows = [check_trits(r, "row") for r in rows]
    if not rows:
        raise ValueError("empty rows rejected")
    dim = len(rows[0])
    if any(len(r) != dim for r in rows):
        raise ValueError("dim mismatch rejected")
    flat = [t for r in rows for t in r]
    layout = layout_stream(flat, prev_format)
    stored = pack_weights(flat, prev_format)
    assert unpack_weights(stored) == flat, "storage roundtrip"
    gaia = [pack_gaia_strict(r) for r in rows]
    assert all(unpack_gaia_strict(g, dim) == r
               for g, r in zip(gaia, rows)), "gaia roundtrip"
    return {"rows": len(rows), "dim": dim,
            "storage": {k: layout[k] for k in
                        ("n_trits", "zero_fraction", "format", "bpw",
                         "actual_bpw", "packed_bytes", "i2s_bytes",
                         "saved_vs_i2s", "crossover_z_exact",
                         "hysteresis_band", "roundtrip_exact")},
            "gaia_i2s_bytes_per_row": len(gaia[0]),
            "gaia_i2s_hex_first_row": gaia[0].hex(),
            "ms_export_first_row": ms_export_labelled(rows[0]),
            "energies": [planes(r)[2] for r in rows],
            "scoring": "bitplanes_2_bitcount_key_29a-11d-9(eq+er)"}


def dispatch_policy(task, dim, n_rows, c_available=False):
    """Placement decision. L0 exact fallback always; C11 optional
    L1 only where measured; C horizon scan never dispatched."""
    if task not in ("keys", "horizon", "argmin"):
        raise ValueError(f"unknown task {task!r} rejected")
    if dim <= 0 or n_rows <= 0:
        raise ValueError("dim/n_rows must be positive")
    base = {"task": task, "dim": dim, "n_rows": n_rows,
            "c_horizon_scan": "probe_only_never_dispatch",
            "fallback": "l0_exact", "no_so_shipped": True,
            "kernel_identity": KERNEL_IDENTITY}
    if task == "horizon":
        base["path"] = ("c_batch_keys+gate" if c_available
                        else "l0_batch_keys+gate")
        base["reason"] = "C horizon scan loses at dim64 and dim256"
    elif task == "argmin":
        base["path"] = ("c_batch_keys+max" if c_available
                        else "l0_batch_keys+max")
        base["reason"] = ("batch keys win both stage115 cells; "
                          "c_pure_dist_argmin probe/stats-only")
        base["c_pure_dist_argmin"] = "probe_stats_only_not_dispatch"
    else:
        base["path"] = "c_batch_keys_optional" if c_available \
            else "l0_batch_keys"
        base["reason"] = "2-bitcount planes, parity exact vs L0"
    return base


def parity_check(l0, other, label="keys"):
    """Exact equality audit; first mismatch reported, never hidden."""
    l0, other = list(l0), list(other)
    if len(l0) != len(other):
        return {"label": label, "exact": False,
                "reason": f"len {len(l0)} != {len(other)}"}
    for i, (a, b) in enumerate(zip(l0, other)):
        if a != b:
            return {"label": label, "exact": False,
                    "first_mismatch": i, "l0": a, "other": b}
    return {"label": label, "exact": True, "n": len(l0),
            "max_abs_deviation": 0}


def status(prev="0" * 16):
    rows = [[1, 0, -1, 1] * 16, [0, 0, 1, -1] * 16,
            [1, 1, 0, 0] * 16]
    keys = batch_keys_l0(rows[0], rows)
    note = (f"trit_kernel115 keys {keys} horizon "
            f"{horizon_batch_gate(keys)['inside']} argmin "
            f"{argmin_l0(rows[0], rows)['best_idx']} "
            f"dispatch {dispatch_policy('horizon', 64, 5445)['path']}")
    rec = gaia_receipt(note, prev,
                       hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 73,
            "registry": {"slots": 28, "pin_live": 22,
                         "land26": "pin:live", "sea27": "pin:live",
                         "goldend28": "pin:live"},
            "kernel_identity": KERNEL_IDENTITY,
            "compile_flags": COMPILE_FLAGS, "no_so_shipped": True,
            "gaia_i2s_internal": {"0": 0, "+1": 1, "-1": 2,
                                  "code_0b11": "rejected"},
            "ms": "labelled_export_only",
            "storage": "base243_z<=0.375 bitcos_z>=0.40 hysteresis",
            "horizon_path": "batch_keys+gate",
            "c_horizon_scan": "probe_only_never_dispatch",
            "layered_pack_demo": layered_pack(rows),
            "receipt": rec, "close": rec["close"],
            "watts_measured": False}


def inference(prev="0" * 16):
    return status(prev)
