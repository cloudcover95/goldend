# SPDX-License-Identifier: MIT
"""swarm — Flagstaff railed w MCE, goldend speciations,
protocol, swarm. Stage281.

Flagstaff 6-vote AND railed through MCE temporals/
actives: bare mce refused, strictest wins, any held
voter holds the rail. Goldend speciations: species262
signal alignment acoustic/visual/chemical/mechanical/
electrical/context, present_mask absent != measured
zero, pruning and distillation denominators separate,
never compounded without measured intersection.
Protocol: pin registry 28 slots / 22 pin:live,
alignment stop, loopback only, rate 0.05, sealed flags
mint/socket/fetch/model_pull/ue5_launch/ml_kem/train
false, Gaia I2_S internal. Swarm: directive agent
bounded concurrency, one pinned item per lane,
receipts close-linked, no automated git.

Pure integer milli, stdlib, no I/O, JUNIOR_SVD=0,
train=false sealed. Gaia 0x24 internal, MS 0x49 export
boundary only. Gate-320, margin0 tie photon-held.
Phase/species metadata only; decide never reads it.
Destined goldend on operator word. Staged only.
"""
from __future__ import annotations
import hashlib, json

SCHEMA = "goldend-swarm/1"
CLOSE_FORMULA_ID = \
    "sha256_canon_json_excl_wall_close16_alias_v1"
GATE = -320
HORIZON_MZ = 2000
DIM = 64
JUNIOR_SVD = 0
RATE_MILLI = 50  # 0.05 loopback rate
SLOTS = 28
PIN_LIVE = 22
MAX_CONCURRENCY = 5
PLANES = ("os", "vault", "notes", "media", "cad", "stock")
SIGNALS = ("acoustic", "visual", "chemical",
           "mechanical", "electrical", "context")
STRANDS = ("mce:temporals", "mce:actives")
# Flagstaff six voters, each railed on an MCE strand.
VOTERS = (("alignment", "mce:temporals"),
          ("pin", "mce:temporals"),
          ("custody", "mce:temporals"),
          ("bounds", "mce:actives"),
          ("flags", "mce:actives"),
          ("receipt", "mce:actives"))
FLAGS = {"mint": False, "socket": False, "fetch": False,
         "model_pull": False, "ue5_launch": False,
         "ml_kem": False, "train": False, "live": False,
         "automated_git": False, "advice": False,
         "executed": False}
_PERSONAL = ("personal", "private_key", "password",
             "secret", "home_address", "vin", "plate",
             "driver", "owner")
_REFUSED = ("mint", "socket", "fetch", "model_pull",
            "ue5_launch", "ml_kem", "train", "git",
            "push", "commit", "bind", "spawn", "send",
            "tx", "live", "advice", "write", "delete")
_FLAG_KEYS = tuple(FLAGS) + ("weights_absent",)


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
        raise ValueError("bool/float refused: " + path)
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in _FLAG_KEYS and isinstance(v, bool):
                continue
            if any(p in str(k).lower() for p in _PERSONAL):
                raise ValueError("personal key refused: "
                                 + str(k))
            _scan(v, path + "." + str(k))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            _scan(v, "%s[%d]" % (path, i))


def _int(v, name, lo=None, hi=None):
    if isinstance(v, bool) or not isinstance(v, int):
        raise ValueError(name + " must be int")
    if lo is not None and v < lo:
        raise ValueError(name + " below bound")
    if hi is not None and v > hi:
        raise ValueError(name + " above bound")
    return v


def junior_absmean(values):
    """Winsor-P95 per-channel, exact integer deadband."""
    vals = [_int(v, "value") for v in values]
    if not vals:
        raise ValueError("empty values")
    n = len(vals)
    srt = sorted(abs(v) for v in vals)
    cap = srt[((n - 1) * 95) // 100]
    total = sum(min(abs(v), cap) for v in vals)
    if total < 1:  # gamma < 1e-12 at milli scale
        return [0] * n
    return [(1 if v > 0 else -1)
            if 2 * min(abs(v), cap) * n > total else 0
            for v in vals]


def pack(trits, mode="gaia"):
    """Gaia I2_S 0->00 +1->01 -1->10 LSB-first;
    [0,1,-1,0]=0x24. MS export -1->00 0->01 +1->10,
    [0,1,-1,0]=0x49, boundary only. Code3 refused."""
    table = {"gaia": {0: 0, 1: 1, -1: 2},
             "ms": {-1: 0, 0: 1, 1: 2}}
    if mode not in table:
        raise ValueError("pack mode refused: " + str(mode))
    out = bytearray()
    trits = list(trits)
    for i in range(0, len(trits), 4):
        byte = 0
        for j, t in enumerate(trits[i:i + 4]):
            if t not in table[mode]:
                raise ValueError("trit refused: " + str(t))
            byte |= table[mode][t] << (2 * j)
        out.append(byte)
    return bytes(out)


def score_masks(a, o, z):
    """Mask scorer 11A-29O-9Z, gate-320 dim64."""
    return 11 * a - 29 * o - 9 * z


def decide(score, margin, meta=None):
    """Phase/species meta never read here."""
    _int(score, "score")
    _int(margin, "margin")
    if margin == 0:
        return "photon"
    return "etched" if score >= GATE else "passed"


def rail(strand):
    """MCE rail descriptor; bare mce refused."""
    if strand == "mce" or strand == "MCE":
        raise ValueError("bare mce refused")
    if strand not in STRANDS:
        raise ValueError("strand refused: " + str(strand))
    return {"strand": strand, "read_only": True,
            "strictest_wins": True, "flags": dict(FLAGS)}


def flagstaff(votes):
    """6-vote AND railed through MCE strands.

    votes: {voter: trit} +1 etched, 0 held, -1 passed.
    Strictest wins: any 0 holds, else any -1 passes,
    unanimous +1 etches. Missing voter held, absent
    never counted as assent."""
    _scan(votes)
    if not isinstance(votes, dict):
        raise ValueError("votes must be dict")
    rows, states = [], []
    for name, strand in VOTERS:
        rail(strand)
        v = votes.get(name)
        if v is None:
            state = "held"
        else:
            _int(v, "vote", -1, 1)
            state = {1: "etched", 0: "held",
                     -1: "passed"}[v]
        states.append(state)
        rows.append({"voter": name, "strand": strand,
                     "state": state,
                     "present": 1 if v is not None else 0})
    if "held" in states:
        verdict = "held"
    elif "passed" in states:
        verdict = "passed"
    else:
        verdict = "etched"
    return _seal({"schema": SCHEMA, "op": "flagstaff",
                  "voters": rows, "verdict": verdict,
                  "denominator": 6,
                  "etched": states.count("etched"),
                  "held": states.count("held"),
                  "passed": states.count("passed"),
                  "strictest_wins": True,
                  "flags": dict(FLAGS)})


def speciate(channels, query):
    """Species signal alignment, 6 signals x dim64.

    channels: {signal: [milli]*64} present only.
    Absent signal excluded from denominator, never
    measured zero; present all-zero row counts."""
    _scan(channels)
    _scan(query)
    q = junior_absmean([_int(v, "query") for v in query])
    if len(q) != DIM:
        raise ValueError("query must be dim64")
    rows, present_mask = [], 0
    counts = {"etched": 0, "photon": 0, "passed": 0}
    for i, sig in enumerate(SIGNALS):
        if sig not in channels:
            rows.append({"signal": sig, "present": 0,
                         "state": "absent"})
            continue
        vals = channels[sig]
        if len(vals) != DIM:
            raise ValueError("channel must be dim64")
        present_mask |= 1 << i
        t = junior_absmean([_int(v, "channel")
                            for v in vals])
        a = sum(1 for x, y in zip(t, q)
                if x != 0 and x == y)
        o = sum(1 for x, y in zip(t, q)
                if x != 0 and y != 0 and x != y)
        z = DIM - a - o
        s = score_masks(a, o, z)
        state = decide(s, s - GATE)
        counts[state] += 1
        rows.append({"signal": sig, "present": 1,
                     "score": s, "state": state,
                     "packed_gaia": pack(t).hex()})
    denom = bin(present_mask).count("1")
    return _seal({"schema": SCHEMA, "op": "speciate",
                  "signals": rows,
                  "present_mask": present_mask,
                  "denominator": denom, **counts,
                  "species_meta_only": True,
                  "flags": dict(FLAGS)})


def prune_receipt(before, after):
    """Token/param prune, own denominator."""
    _int(before, "before", 1)
    _int(after, "after", 0, before)
    return _seal({"schema": SCHEMA, "op": "prune",
                  "before": before, "after": after,
                  "removed": before - after,
                  "denominator": before,
                  "kept_milli": after * 1000 // before,
                  "flags": dict(FLAGS)})


def distill_receipt(teacher, student):
    """Distillation size, own denominator, teacher
    offline never resident, student ternary."""
    _int(teacher, "teacher", 1)
    _int(student, "student", 0, teacher)
    return _seal({"schema": SCHEMA, "op": "distill",
                  "teacher": teacher, "student": student,
                  "denominator": teacher,
                  "student_milli": student * 1000 // teacher,
                  "teacher_resident": False,
                  "flags": dict(FLAGS)})


def compound_cull(*receipts):
    """Refused: pruning/dist denominators separate,
    no compounded cull without measured intersection."""
    raise ValueError(
        "compound cull refused: denominators separate")


def protocol():
    """Goldend protocol descriptor."""
    return _seal({"schema": SCHEMA, "op": "protocol",
                  "slots": SLOTS, "pin_live": PIN_LIVE,
                  "planes": list(PLANES),
                  "alignment_stop": True,
                  "loopback_only": True,
                  "rate_milli": RATE_MILLI,
                  "gate": GATE, "horizon_mz": HORIZON_MZ,
                  "close_formula_id": CLOSE_FORMULA_ID,
                  "gaia_internal": "0x24",
                  "ms_export": "0x49",
                  "bench_protocol_not_trained": True,
                  "weights_absent": True,
                  "flags": dict(FLAGS)})


def swarm(items, concurrency=MAX_CONCURRENCY):
    """Directive swarm: bounded concurrency, one pinned
    item per lane, receipts close-linked, no git.

    items: [{lane, slot, pin, item}] pin live/gated/
    probe. Duplicate lane held, never stacked."""
    _scan(items)
    _int(concurrency, "concurrency", 1, MAX_CONCURRENCY)
    if not isinstance(items, (list, tuple)) or not items:
        raise ValueError("items required")
    if len(items) > 64:
        raise ValueError("items above bound")
    seen, rows, prev = set(), [], None
    counts = {"etched": 0, "held": 0, "passed": 0}
    for it in items:
        lane = str(it.get("lane", ""))
        slot = _int(it.get("slot"), "slot", 1, SLOTS)
        pin = str(it.get("pin", ""))
        if pin not in ("live", "gated", "probe"):
            raise ValueError("pin refused: " + pin)
        if lane in seen:
            state = "held"  # one pinned item per lane
        elif pin != "live":
            state = "passed"
        else:
            state = "etched"
        seen.add(lane)
        counts[state] += 1
        rec = {"lane": lane, "slot": slot, "pin": pin,
               "item": str(it.get("item", "")),
               "state": state, "prev_close": prev}
        rec = _seal(rec)
        prev = rec["close"]
        rows.append(rec)
    return _seal({"schema": SCHEMA, "op": "swarm",
                  "items": rows, "denominator": len(rows),
                  **counts, "concurrency": concurrency,
                  "one_pinned_per_lane": True,
                  "receipt_tip": prev,
                  "flags": dict(FLAGS)})


def mcp_tools():
    """MCP read-only descriptors, no server."""
    names = ("flagstaff", "speciate", "prune",
             "distill", "protocol", "swarm")
    return [{"name": "goldend." + n, "read_only": True,
             "transport": "stdio", "spawn": False,
             "socket": False, "bind": False,
             "flags": dict(FLAGS)} for n in names]


_OPS = ("flagstaff", "speciate", "prune", "distill",
        "protocol", "swarm", "note")


def script(steps, name="swarm"):
    """One bounded script, receipts close-linked."""
    _scan(steps)
    if not isinstance(steps, (list, tuple)) or not steps:
        raise ValueError("steps required")
    if len(steps) > 128:
        raise ValueError("steps above bound")
    for st in steps:
        op = str(st.get("op", ""))
        if op in _REFUSED:
            raise ValueError("op refused: " + op)
        if op not in _OPS:
            raise ValueError("op unknown: " + op)
    rows, prev = [], None
    for tick, st in enumerate(steps):
        op = st["op"]
        if op == "flagstaff":
            rec = flagstaff(st["votes"])
        elif op == "speciate":
            rec = speciate(st["channels"], st["query"])
        elif op == "prune":
            rec = prune_receipt(st["before"], st["after"])
        elif op == "distill":
            rec = distill_receipt(st["teacher"],
                                  st["student"])
        elif op == "protocol":
            rec = protocol()
        elif op == "swarm":
            rec = swarm(st["items"],
                        st.get("concurrency",
                               MAX_CONCURRENCY))
        else:
            rec = _seal({"schema": SCHEMA, "op": "note",
                         "text": str(st.get("text", ""))[:128]})
        rec = _seal({**rec, "tick": tick,
                     "prev_close": prev})
        prev = rec["close"]
        rows.append(rec)
    return _seal({"schema": SCHEMA, "name": name,
                  "steps": rows, "denominator": len(rows),
                  "receipt_tip": prev,
                  "flags": dict(FLAGS)})


def bench(n=400):
    """Deterministic synthetic bench, labelled."""
    _int(n, "n", 1, 10000)
    counts = {"etched": 0, "photon": 0, "passed": 0,
              "held": 0}
    denom = 0
    for i in range(n):
        votes = {name: (1 if (i + j) % 7 else 0)
                 for j, (name, _) in enumerate(VOTERS)}
        r = flagstaff(votes)
        counts[r["verdict"]] += 1
        denom += 1
        channels = {}
        for k, sig in enumerate(SIGNALS):
            if (i + k) % 5 == 0:
                continue  # absent, not zero
            channels[sig] = [((i + 1) * (j + 3) * (k + 1)
                              % 2001) - 1000
                             for j in range(DIM)]
        query = [((j * 37) % 2001) - 1000
                 for j in range(DIM)]
        s = speciate(channels, query)
        for key in ("etched", "photon", "passed"):
            counts[key] += s[key]
        denom += s["denominator"]
    items = [{"lane": "lane%d" % (i % 9),
              "slot": (i % SLOTS) + 1,
              "pin": "live" if i % 4 else "gated",
              "item": "item%d" % i} for i in range(36)]
    sw = swarm(items)
    counts["etched"] += sw["etched"]
    counts["held"] += sw["held"]
    counts["passed"] += sw["passed"]
    denom += sw["denominator"]
    out = {"bench": "swarm281", "n": n,
           "synthetic": True, "live": False,
           "denominator": denom, **counts,
           "slots": SLOTS, "pin_live": PIN_LIVE,
           "rate_milli": RATE_MILLI,
           "protocol_close": protocol()["close"],
           "swarm_tip": sw["receipt_tip"],
           "flags": dict(FLAGS)}
    return _seal(out)


if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
