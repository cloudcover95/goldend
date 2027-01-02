"""Stage315 JuniorAstra constellation filter, full stack.

JuniorAstra is a constellation filter (Cloud locked naming): star nodes
are dim64 rows with present_mask, constellation edges join etched stars,
and the filter classifies by gate-320 margin with margin-zero ties
photon-held. Alias descriptor: JuniorBitNetFieldCore / FieldReason;
web3node juniorastra stays pin:probe-only, zero slots. Narwhal anchor
touch recalls a star by one cell. Phase/species are derived metadata
decide never reads. Weights absent, train=false, sealed flags false,
silent_deny sealed false. Destined goldend / JuniorHome rails integrate
candidate; staged only, no git.
"""
import hashlib, json

DIM = 64
GATE = -320
PLANES = 6
PLANE_CANDIDATE = "narwhal"
REGISTRY = {"slots": 28, "pin_live": 22}
ALIAS = {"JuniorAstra": "JuniorBitNetFieldCore",
         "AstraReason": "JuniorBitNetFieldReason",
         "juniorastra_web3node": "pin:probe-only"}
MCE_TEMPORALS = ("alignment", "pin", "custody")
MCE_ACTIVES = ("bounds", "flags", "receipt")
MCE_STRANDS = 7
MCP_TOOLS = tuple(f"astra_{n}" for n in (
    "star", "edge", "filter", "ring", "anchor", "recall", "alias",
    "mce", "status", "config", "ledger", "custody", "note"))
OPS = ("star", "edge", "filter", "ring", "status", "note")
REFUSED = ("train", "fetch", "generate", "private_read", "private_copy",
           "registry_flip", "plane_flip", "mint", "socket", "model_pull",
           "ue5_launch", "ml_kem", "actuate", "consolidate_drop")
DENY_LOG = []


def _deny(path, reason):
    DENY_LOG.append({"path": str(path), "reason": reason})
    return {"ok": False, "path": str(path), "reason": reason,
            "deny_logged": True, "silent_deny": False}


def _check_row(row, path="row"):
    if not isinstance(row, (list, tuple)) or len(row) != DIM:
        return _deny(path, "row_not_dim64")
    for v in row:
        if v is None:
            continue
        if isinstance(v, bool) or not isinstance(v, int):
            return _deny(path, "row_not_integer_milli")
    if all(v is None for v in row):
        return _deny(path, "row_all_absent")
    return None


def present_mask(row):
    """Absent is never measured as zero: mask marks present cells."""
    return tuple(1 if v is not None else 0 for v in row)


def junior_absmean(row):
    """Exact integer junior_absmean: Winsor-P95 cap, gamma ledger
    (sum_capped, n), deadband 2*|v|*n > sum_capped, tie to zero."""
    bad = _check_row(row)
    if bad:
        return bad
    vals = [v for v in row if v is not None]
    n = len(vals)
    mags = sorted(abs(v) for v in vals)
    cap = mags[((n - 1) * 95) // 100]
    sum_capped = sum(min(m, cap) for m in mags)
    trits = []
    for v in row:
        if v is None or 2 * abs(v) * n <= sum_capped:
            trits.append(0)
        else:
            trits.append(1 if v > 0 else -1)
    return {"trits": tuple(trits), "sum_capped": sum_capped, "n": n,
            "cap": cap, "present": sum(present_mask(row))}


_GAIA = {0: 0, 1: 1, -1: 2}   # internal I2_S: [0,1,-1,0] -> 0x24
_MS = {-1: 0, 0: 1, 1: 2}     # export boundary only: -> 0x49


def pack(trits, boundary="gaia"):
    table = _GAIA if boundary == "gaia" else _MS
    out = bytearray()
    for i in range(0, len(trits), 4):
        byte = 0
        for j, t in enumerate(trits[i:i + 4]):
            if t not in table:
                return _deny("pack", "code3_refused")
            byte |= table[t] << (2 * j)
        out.append(byte)
    return bytes(out)


def score(query_trits, row_trits, qmask=None, rmask=None):
    """Mask scorer 11*dot - 9*ham_L1 over jointly present cells."""
    dot = ham = joint = 0
    for i, (a, b) in enumerate(zip(query_trits, row_trits)):
        if qmask is not None and not qmask[i]:
            continue
        if rmask is not None and not rmask[i]:
            continue
        joint += 1
        dot += a * b
        ham += abs(a - b)
    key = 11 * dot - 9 * ham
    margin = key - GATE
    cls = "etched" if margin > 0 else "photon" if margin == 0 else "held"
    return {"key": key, "margin": margin, "class": cls, "joint": joint,
            "dot": dot, "ham": ham}


def anchor(row):
    """Narwhal touch: single present max-magnitude cell, tie lowest."""
    bad = _check_row(row, "anchor")
    if bad:
        return bad
    best_i, best_v = None, -1
    for i, v in enumerate(row):
        if v is not None and abs(v) > best_v:
            best_i, best_v = i, abs(v)
    return {"cell": best_i, "value": row[best_i],
            "sign": (row[best_i] > 0) - (row[best_i] < 0),
            "cells_read": 1}


def star(star_id, row, phase=None, species=None):
    """A star node: dim64 row, present_mask, trits, narwhal anchor.
    Phase/species ride as derived metadata only."""
    if not isinstance(star_id, str) or not star_id or "\x00" in star_id:
        return _deny(star_id, "bad_star_id")
    bad = _check_row(row, f"star/{star_id}")
    if bad:
        return bad
    q = junior_absmean(row)
    return {"ok": True, "id": star_id, "row": tuple(row),
            "present_mask": present_mask(row), "trits": q["trits"],
            "gamma": (q["sum_capped"], q["n"]), "anchor": anchor(row),
            "phase": phase, "species": species,
            "alias": ALIAS["JuniorAstra"], "weights_absent": True}


def edge(a, b):
    """Constellation edge: agreement minus disagreement over jointly
    present trit cells; absent cells excluded, never zero."""
    if not (isinstance(a, dict) and a.get("ok")):
        return _deny("edge/a", "star_not_ok")
    if not (isinstance(b, dict) and b.get("ok")):
        return _deny("edge/b", "star_not_ok")
    agree = disagree = joint = 0
    for i in range(DIM):
        if not (a["present_mask"][i] and b["present_mask"][i]):
            continue
        joint += 1
        if a["trits"][i] == b["trits"][i]:
            agree += 1
        else:
            disagree += 1
    return {"ok": True, "a": a["id"], "b": b["id"], "joint": joint,
            "agree": agree, "disagree": disagree,
            "weight": agree - disagree}


def constellation_filter(stars, query_row):
    """Filter stars against a query row at gate-320; edges join etched
    stars only. Denominator keeps photon and held."""
    bad = _check_row(query_row, "filter/query")
    if bad:
        return bad
    q = junior_absmean(query_row)
    qmask = present_mask(query_row)
    results, etched_stars = [], []
    counts = {"etched": 0, "photon": 0, "held": 0}
    for s in stars:
        if not (isinstance(s, dict) and s.get("ok")):
            counts["held"] += 1
            results.append({"id": None, "class": "held",
                            "reason": "star_not_ok"})
            continue
        r = score(q["trits"], s["trits"], qmask, s["present_mask"])
        counts[r["class"]] += 1
        results.append(dict(r, id=s["id"], anchor=s["anchor"]["cell"]))
        if r["class"] == "etched":
            etched_stars.append(s)
    edges = [edge(etched_stars[i], etched_stars[j])
             for i in range(len(etched_stars))
             for j in range(i + 1, len(etched_stars))]
    return {"ok": True, "results": results, "edges": edges,
            "counts": counts, "denominator": len(stars),
            "ring": ring(counts), "weights_absent": True}


def ring(counts):
    """FieldCore ring class by gate margin counts, outside phase pass."""
    if counts.get("etched", 0) > 0:
        return "etched_ring"
    if counts.get("photon", 0) > 0:
        return "photon_ring"
    return "held_ring"


def mce_descriptor(value=None):
    if value in ("mce", "rope"):
        return _deny(f"mce/{value}", "bare_value_refused")
    return {"ok": True, "temporals": MCE_TEMPORALS,
            "actives": MCE_ACTIVES, "strands": MCE_STRANDS,
            "bare_mce_refused": True, "bare_rope_refused": True}


def mcp_descriptor():
    return {"ok": True, "tools": MCP_TOOLS, "count": len(MCP_TOOLS),
            "read_only": True, "server": False}


def descriptor():
    return {"name": "JuniorAstra", "kind": "constellation_filter",
            "alias": dict(ALIAS), "dim": DIM, "gate": GATE,
            "registry": dict(REGISTRY), "planes": PLANES,
            "plane_candidate": PLANE_CANDIDATE,
            "config": "configv00", "weights_absent": True,
            "train": False, "sealed_flags": False,
            "silent_deny": False, "mce": mce_descriptor(),
            "mcp": mcp_descriptor()}


def _close(prev, body):
    return hashlib.sha256(
        (prev + json.dumps(body, sort_keys=True, default=str)).encode()
    ).hexdigest()[:16]


def script(steps):
    """Bounded script: star/edge/filter/ring/status/note ops, refused
    ops rejected before any step runs, receipts close-linked,
    abstentions and deny-log kept in the denominator."""
    if not isinstance(steps, (list, tuple)) or not steps or len(steps) > 64:
        return _deny("script", "steps_bounded_1_64")
    for st in steps:
        if not isinstance(st, dict) or "op" not in st:
            return _deny("script", "step_missing_op")
        if st["op"] in REFUSED:
            return _deny(f"script/{st['op']}", "op_refused")
        if st["op"] not in OPS:
            return _deny(f"script/{st['op']}", "op_unknown")
        for v in st.values():
            if isinstance(v, float) or isinstance(v, bool):
                return _deny(f"script/{st['op']}", "float_bool_refused")
    stars, receipts = {}, []
    counts = {"etched": 0, "photon": 0, "held": 0}
    prev = "genesis315"
    for st in steps:
        op = st["op"]
        if op == "star":
            r = star(st.get("id", ""), st.get("row"))
            if r.get("ok"):
                stars[r["id"]] = r
                counts["etched"] += 1
            else:
                counts["held"] += 1
            body = {"op": op, "id": st.get("id"), "ok": bool(r.get("ok"))}
        elif op == "edge":
            r = edge(stars.get(st.get("a")), stars.get(st.get("b")))
            counts["etched" if r.get("ok") else "held"] += 1
            body = {"op": op, "weight": r.get("weight"),
                    "ok": bool(r.get("ok"))}
        elif op == "filter":
            r = constellation_filter(list(stars.values()),
                                     st.get("query"))
            if r.get("ok"):
                for k in counts:
                    counts[k] += r["counts"][k]
                body = {"op": op, "counts": r["counts"],
                        "edges": len(r["edges"]), "ring": r["ring"]}
            else:
                counts["held"] += 1
                body = {"op": op, "ok": False}
        elif op == "ring":
            body = {"op": op, "ring": ring(counts)}
            counts["etched"] += 1
        elif op == "status":
            body = {"op": op, "stars": len(stars),
                    "weights_absent": True, "config": "configv00"}
            counts["etched"] += 1
        else:  # note
            body = {"op": op, "note": str(st.get("note", ""))[:120]}
            counts["photon"] += 1
        prev = _close(prev, body)
        receipts.append(dict(body, close=prev))
    return {"ok": True, "receipts": receipts, "counts": counts,
            "denominator": sum(counts.values()),
            "deny_logged": len(DENY_LOG), "silent_deny": 0,
            "close": prev, "weights_absent": True}


def _synthetic_row(seed):
    x = seed * 2654435761 % (2 ** 32)
    row = []
    for i in range(DIM):
        x = (x * 1664525 + 1013904223) % (2 ** 32)
        row.append(None if x % 17 == 0 else int(x % 2001) - 1000)
    if all(v is None for v in row):
        row[0] = 500
    return row


def bench(n=400):
    """Synthetic labelled bench: n stars filtered against one query."""
    DENY_LOG.clear()
    query = _synthetic_row(315)
    stars = [star(f"s{i}", _synthetic_row(1000 + i)) for i in range(n)]
    r = constellation_filter(stars, query)
    demo = script([
        {"op": "star", "id": "a", "row": query},
        {"op": "star", "id": "b", "row": _synthetic_row(7)},
        {"op": "edge", "a": "a", "b": "b"},
        {"op": "filter", "query": query},
        {"op": "ring"}, {"op": "status"}, {"op": "note", "note": "astra"},
    ])
    body = {"n": n, "etched": r["counts"]["etched"],
            "photon": r["counts"]["photon"], "held": r["counts"]["held"],
            "denominator": r["denominator"], "edges": len(r["edges"]),
            "ring": r["ring"], "script_counts": demo["counts"],
            "script_denominator": demo["denominator"],
            "deny_logged": len(DENY_LOG), "silent_deny": 0,
            "synthetic": True, "weights_absent": True}
    body["close"] = hashlib.sha256(
        json.dumps(body, sort_keys=True).encode()).hexdigest()[:16]
    return body


if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
