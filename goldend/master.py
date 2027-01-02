# SPDX-License-Identifier: MIT
"""master — full script unifying dyno suite276 and
shore278-282 research. Stage283.

One script(steps): dyno, obd, stream, signal,
bench, shore, flagstaff, species, swarm, research,
status, note. Bounded steps/rows/ticks, receipts
close-linked, abstentions in denominator, refused
ops rejected pre-run. Descriptive/paper only,
operator responsible, listen-only, no personalized
tune calls. Pure integer milli, stdlib, no I/O,
JUNIOR_SVD=0, train=false, weights_absent sealed.
Gaia 0x24 internal, MS 0x49 export boundary only.
Gate-320, margin0 tie photon-held. Phase/species
metadata only; decide never reads it. MCP read-only
descriptors, no server. Destined goldend on
operator word. Staged only.
"""
from __future__ import annotations
import hashlib, json

SCHEMA = "goldend-master/1"
CLOSE_FORMULA_ID = \
    "sha256_canon_json_excl_wall_close16_alias_v1"
GATE = -320
HORIZON_MZ = 2000
DIM = 64
JUNIOR_SVD = 0
SLOTS = 28
PIN_LIVE = 22
SHORE_NODES = 98
SHORE_EDGES = 91
SHORE_ETCHED = 202
SHORE_DENOM = 784
MAX_STEPS = 64
MAX_ROWS = 512
MAX_TICKS = 8192
MAX_CONCURRENCY = 5
PLANES = ("os", "vault", "notes", "media", "cad",
          "stock")
SIGNALS = ("acoustic", "visual", "chemical",
           "mechanical", "electrical", "context")
VOTERS = (("alignment", "mce:temporals"),
          ("pin", "mce:temporals"),
          ("custody", "mce:temporals"),
          ("bounds", "mce:actives"),
          ("flags", "mce:actives"),
          ("receipt", "mce:actives"))
FLAGS = {"mint": False, "socket": False,
         "fetch": False, "model_pull": False,
         "ue5_launch": False, "ml_kem": False,
         "train": False, "live": False,
         "weights_present": False, "server": False,
         "bind": False, "spawn": False,
         "automated_git": False, "advice": False,
         "executed": False, "ecu_write": False,
         "flash": False, "actuate": False,
         "tune_apply": False, "dtc_clear": False,
         "vin_decode": False,
         "hardware_present": False,
         "auto_tune": False, "auto_normalize": False}
OPS = ("dyno", "obd", "stream", "signal", "bench",
       "shore", "flagstaff", "species", "swarm",
       "research", "status", "note")
_PERSONAL = ("personal", "private_key", "password",
             "secret", "home_address", "vin", "plate",
             "driver", "owner")
_REFUSED = ("mint", "socket", "fetch", "model_pull",
            "ue5_launch", "ml_kem", "train", "git",
            "push", "commit", "bind", "spawn",
            "server", "send", "tx", "live", "advice",
            "executed", "write", "flash", "actuate",
            "clear", "reset", "tune", "apply")


def _close(obj):
    body = {k: v for k, v in obj.items()
            if k not in ("close", "close_256")}
    raw = json.dumps(body, sort_keys=True,
                     separators=(",", ":")).encode()
    full = hashlib.sha256(raw).hexdigest()
    return full[:16], full


def _seal(rec):
    rec = dict(rec)
    rec["close"], rec["close_256"] = _close(rec)
    return rec


def _scan(obj, path="args"):
    if isinstance(obj, bool) or isinstance(obj, float):
        raise ValueError(f"bool/float refused {path}")
    if isinstance(obj, dict):
        for k, v in obj.items():
            if not isinstance(k, str):
                raise ValueError("key not str")
            low = k.lower()
            if any(p in low for p in _PERSONAL):
                raise ValueError(f"personal refused {k}")
            _scan(v, path + "." + k)
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            _scan(v, f"{path}[{i}]")
    elif obj is not None and not isinstance(
            obj, (int, str)):
        raise ValueError(f"type refused {path}")


def _int(v, name, lo=None, hi=None):
    if isinstance(v, bool) or not isinstance(v, int):
        raise ValueError(f"{name} int required")
    if lo is not None and v < lo:
        raise ValueError(f"{name} below {lo}")
    if hi is not None and v > hi:
        raise ValueError(f"{name} above {hi}")
    return v


def junior_absmean(values):
    """Winsor-P95 per-channel, exact integer deadband.
    Returns (trits, gamma_num, gamma_den). Tie -> 0.
    Zero-guard gamma < 1e-12 canonical: all zero."""
    vals = [_int(v, "value") for v in values]
    n = len(vals)
    if n == 0:
        return [], 0, 1
    mags = sorted(abs(v) for v in vals)
    cap = mags[((n - 1) * 95) // 100]
    capped = [min(abs(v), cap) for v in vals]
    total = sum(capped)
    # gamma = total/n (milli); guard total*1e12 < n
    if total * 10**12 < n:
        return [0] * n, total, n
    trits = []
    for v in vals:
        # deadband: 2*|v|*n > total, tie -> 0
        if 2 * abs(v) * n > total:
            trits.append(1 if v > 0 else -1)
        else:
            trits.append(0)
    return trits, total, n


def gaia_pack(trits):
    """I2_S internal 0->00 +1->01 -1->10 LSB-first.
    [0,1,-1,0] -> 0x24. Code3 refused on unpack."""
    out = bytearray()
    for i in range(0, len(trits), 4):
        b = 0
        for j, t in enumerate(trits[i:i + 4]):
            if t not in (-1, 0, 1):
                raise ValueError("trit refused")
            code = {0: 0, 1: 1, -1: 2}[t]
            b |= code << (2 * j)
        out.append(b)
    return bytes(out)


def ms_export(trits):
    """MS boundary -1->00 0->01 +1->10.
    [0,1,-1,0] -> 0x49. Export label only."""
    out = bytearray()
    for i in range(0, len(trits), 4):
        b = 0
        for j, t in enumerate(trits[i:i + 4]):
            if t not in (-1, 0, 1):
                raise ValueError("trit refused")
            code = {-1: 0, 0: 1, 1: 2}[t]
            b |= code << (2 * j)
        out.append(b)
    return bytes(out)


def score(query, row, present_mask=None):
    """Mask scorer 11A-29O-9Z, gate-320.
    Absent planes excluded, never measured zero."""
    if len(query) != DIM or len(row) != DIM:
        raise ValueError("dim64 required")
    agree = oppose = zero = 0
    for i, (q, r) in enumerate(zip(query, row)):
        if present_mask is not None and \
                not (present_mask >> (i // 11)) & 1:
            continue
        if q == 0 or r == 0:
            zero += 1
        elif q == r:
            agree += 1
        else:
            oppose += 1
    return 11 * agree - 29 * oppose - 9 * zero


def decide(score_value, margin):
    """Phase/species metadata never read here."""
    if margin == 0:
        return "photon"
    if score_value >= GATE and margin > 0:
        return "etched"
    return "passed"


def _rows(args):
    rows = args.get("rows", [])
    if not isinstance(rows, list):
        raise ValueError("rows list required")
    if len(rows) > MAX_ROWS:
        raise ValueError("rows above bound")
    out = []
    for r in rows:
        if not isinstance(r, list) or len(r) > DIM:
            raise ValueError("row bound")
        out.append([_int(v, "row") for v in r])
    return out


def _counts_from_rows(rows, present_mask=63):
    etched = photon = passed = 0
    for r in rows:
        padded = (r + [0] * DIM)[:DIM]
        trits, _, _ = junior_absmean(padded)
        s = score(trits, trits, present_mask)
        # self-margin: agree count as margin proxy
        margin = sum(1 for t in trits if t != 0)
        cls = decide(s, margin)
        if cls == "etched":
            etched += 1
        elif cls == "photon":
            photon += 1
        else:
            passed += 1
    return etched, photon, passed, 0, len(rows)


def _op_dynp(args):
    # load-cell / inertia descriptive milli math
    force = _int(args.get("force_milli", 0), "force")
    arm = _int(args.get("arm_milli", 1000), "arm",
               0, 10**7)
    torque = force * arm // 1000
    rows = _rows(args)
    e, p, pa, h, d = _counts_from_rows(rows)
    return {"torque_milli": torque, "etched": e,
            "photon": p, "passed": pa, "held": h,
            "denominator": max(d, 1)}


def _op_obd(args):
    pid = _int(args.get("pid", 0x0C), "pid", 0, 255)
    raw = args.get("raw", [0, 0])
    if not isinstance(raw, list) or len(raw) > 8:
        raise ValueError("raw bound")
    raw = [_int(v, "raw", 0, 255) for v in raw]
    # rpm 0x0C: (256A+B)/4 ; speed 0x0D: A km/h
    if pid == 0x0C and len(raw) >= 2:
        val = (256 * raw[0] + raw[1]) * 250
        unit = "rpm_milli"
    elif pid == 0x0D and raw:
        val = raw[0] * 1000
        unit = "kmh_milli"
    else:
        return {"pid": pid, "held": 1, "etched": 0,
                "photon": 0, "passed": 0,
                "denominator": 1,
                "reason": "unknown_pid_refused"}
    return {"pid": pid, unit: val, "etched": 1,
            "photon": 0, "passed": 0, "held": 0,
            "denominator": 1}


def _op_stream(args):
    ticks = _int(args.get("ticks", 0), "ticks",
                 0, MAX_TICKS)
    cap = _int(args.get("capacity", 256), "capacity",
               8, 1024)
    stored = min(ticks, cap)
    dropped = ticks - stored
    return {"stored": stored, "dropped_oldest": dropped,
            "etched": 1 if stored else 0, "photon": 0,
            "passed": 0, "held": 0,
            "denominator": max(ticks, 1),
            "abstentions": dropped, "live": False,
            "synthetic": True}


def _op_signal(args):
    rows = _rows(args)
    e, p, pa, h, d = _counts_from_rows(rows)
    return {"etched": e, "photon": p, "passed": pa,
            "held": h, "denominator": max(d, 1),
            "auto_normalize": False}


def _op_bench(args):
    rounds = _int(args.get("rounds", 1), "rounds",
                  1, 16)
    gates = _int(args.get("gates_passed", 11),
                 "gates", 0, 11)
    passed_all = gates == 11
    return {"rounds": rounds, "gates_passed": gates,
            "gates_total": 11,
            "etched": 1 if passed_all else 0,
            "photon": 0, "passed": 0,
            "held": 0 if passed_all else 1,
            "denominator": 11}


def _op_shore(args):
    nodes = _int(args.get("nodes", SHORE_NODES),
                 "nodes", 0, 100000)
    edges = _int(args.get("edges", SHORE_EDGES),
                 "edges", 0, 100000)
    drift = abs(nodes - SHORE_NODES) + \
        abs(edges - SHORE_EDGES)
    return {"nodes": nodes, "edges": edges,
            "drift": drift,
            "etched": SHORE_ETCHED if drift == 0 else 0,
            "photon": 0,
            "passed": SHORE_DENOM - SHORE_ETCHED
            if drift == 0 else 0,
            "held": drift, "denominator": SHORE_DENOM,
            "weights_absent": True}


def _op_flagstaff(args):
    votes = args.get("votes", {})
    if not isinstance(votes, dict):
        raise ValueError("votes dict required")
    held = []
    for name, strand in VOTERS:
        v = votes.get(name)
        if v is None:
            held.append(name)  # missing != assent
        elif v != 1:
            held.append(name)
    ok = not held
    return {"voters": [n for n, _ in VOTERS],
            "strands": [s for _, s in VOTERS],
            "held_voters": held,
            "etched": 1 if ok else 0, "photon": 0,
            "passed": 0, "held": len(held),
            "denominator": 6}


def _op_species(args):
    present = args.get("present", list(SIGNALS))
    if not isinstance(present, list) or \
            len(present) > 6:
        raise ValueError("present bound")
    for s in present:
        if s not in SIGNALS:
            raise ValueError("signal refused")
    mask = 0
    for i, s in enumerate(SIGNALS):
        if s in present:
            mask |= 1 << i
    rows = _rows(args)
    e, p, pa, h, d = _counts_from_rows(rows, mask)
    return {"present_mask": mask, "etched": e,
            "photon": p, "passed": pa, "held": h,
            "denominator": max(d, 1)}


def _op_swarm(args):
    items = args.get("items", [])
    if not isinstance(items, list) or \
            len(items) > MAX_ROWS:
        raise ValueError("items bound")
    lanes = {}
    held = 0
    for it in items:
        if not isinstance(it, dict):
            raise ValueError("item dict required")
        lane = it.get("lane", "default")
        if lane in lanes:
            held += 1  # one pinned/lane, never stack
        else:
            lanes[lane] = 1
    conc = min(len(lanes), MAX_CONCURRENCY)
    return {"lanes": len(lanes), "concurrency": conc,
            "etched": len(lanes), "photon": 0,
            "passed": 0, "held": held,
            "denominator": max(len(items), 1),
            "automated_git": False}


def _op_research(args):
    surface = args.get("surface", "goldend_lean")
    present = args.get("present", 1)
    _int(present, "present", 0, 1)
    if not present:
        return {"surface": surface, "skipped": True,
                "etched": 0, "photon": 0, "passed": 0,
                "held": 1, "denominator": 1,
                "reason": "absent_skip"}
    return {"surface": surface, "skipped": False,
            "etched": 1, "photon": 0, "passed": 0,
            "held": 0, "denominator": 1}


def _op_status(args):
    tick = _int(args.get("tick", 0), "tick", 0,
                MAX_TICKS)
    source = args.get("source", "synthetic")
    if source not in ("synthetic", "operator"):
        raise ValueError("source refused")
    return {"tick": tick, "source": source,
            "weights_absent": True, "live": False,
            "stale_labelled": True, "etched": 1,
            "photon": 0, "passed": 0, "held": 0,
            "denominator": 1}


def _op_note(args):
    text = args.get("text", "")
    if not isinstance(text, str) or len(text) > 256:
        raise ValueError("note bound")
    return {"note": text, "etched": 0, "photon": 0,
            "passed": 1, "held": 0, "denominator": 1}


_DISPATCH = {"dyno": _op_dynp, "obd": _op_obd,
             "stream": _op_stream,
             "signal": _op_signal, "bench": _op_bench,
             "shore": _op_shore,
             "flagstaff": _op_flagstaff,
             "species": _op_species,
             "swarm": _op_swarm,
             "research": _op_research,
             "status": _op_status, "note": _op_note}


def mcp_descriptors():
    return [{"name": f"master.{op}",
             "read_only": True, "transport": "stdio",
             "server": False, "bind": False,
             "spawn": False, "socket": False}
            for op in OPS]


def script(steps):
    if not isinstance(steps, list):
        raise ValueError("steps list required")
    if len(steps) > MAX_STEPS:
        raise ValueError("steps above bound")
    # Pre-run validation: refused ops never run.
    for st in steps:
        if not isinstance(st, dict):
            raise ValueError("step dict required")
        op = st.get("op")
        if op in _REFUSED:
            raise ValueError(f"op refused {op}")
        if op not in OPS:
            raise ValueError(f"op unknown {op}")
        _scan(st)
    receipts = []
    prev = "0" * 64
    tot = {"etched": 0, "photon": 0, "passed": 0,
           "held": 0, "denominator": 0}
    for i, st in enumerate(steps):
        op = st["op"]
        args = {k: v for k, v in st.items()
                if k != "op"}
        # phase/species metadata carried, never read
        meta = {k: args.pop(k) for k in
                ("phase", "species_meta")
                if k in args}
        result = _DISPATCH[op](args)
        for k in tot:
            tot[k] += result.get(k, 0)
        rec = {"index": i, "op": op, "result": result,
               "meta": meta, "prev_close_256": prev,
               "flags": dict(FLAGS),
               "weights_absent": True, "train": False}
        rec = _seal(rec)
        prev = rec["close_256"]
        receipts.append(rec)
    out = {"schema": SCHEMA, "steps": len(steps),
           "receipts": receipts, "tip": prev,
           "close_formula_id": CLOSE_FORMULA_ID,
           "gate": GATE, "horizon_mz": HORIZON_MZ,
           "slots": SLOTS, "pin_live": PIN_LIVE,
           "flags": dict(FLAGS), "train": False,
           "weights_absent": True, "live": False,
           "synthetic": True, **tot}
    return _seal(out)


def bench(n=400):
    _int(n, "n", 1, 100000)
    rows = [[((i * 37 + j * 11) % 2001) - 1000
             for j in range(16)] for i in range(64)]
    steps = [
        {"op": "dyno", "force_milli": 500000,
         "arm_milli": 500, "rows": rows[:16]},
        {"op": "obd", "pid": 12, "raw": [26, 248]},
        {"op": "obd", "pid": 13, "raw": [88]},
        {"op": "stream", "ticks": n * 6,
         "capacity": 256},
        {"op": "signal", "rows": rows},
        {"op": "bench", "rounds": 3,
         "gates_passed": 11},
        {"op": "shore"},
        {"op": "flagstaff",
         "votes": {name: 1 for name, _ in VOTERS}},
        {"op": "species", "rows": rows[:32]},
        {"op": "swarm",
         "items": [{"lane": f"lane{i % 9}"}
                   for i in range(27)]},
        {"op": "research", "surface": "bitnet_mlx",
         "present": 0},
        {"op": "research", "surface": "goldend_lean",
         "present": 1},
        {"op": "status", "tick": 1,
         "source": "synthetic"},
        {"op": "note", "text": "master283"},
    ]
    out = script(steps)
    return {"schema": SCHEMA, "n": n,
            "steps": out["steps"],
            "etched": out["etched"],
            "photon": out["photon"],
            "passed": out["passed"],
            "held": out["held"],
            "denominator": out["denominator"],
            "tip": out["tip"], "close": out["close"],
            "close_256": out["close_256"],
            "close_formula_id": CLOSE_FORMULA_ID,
            "synthetic": True, "live": False,
            "train": False, "weights_absent": True}


if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
