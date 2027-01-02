# SPDX-License-Identifier: MIT
"""research — full scripting shore architecture aligned
research suite operability. Stage282.

Shore 278 route trees / 279 chronos / 280 shore+
JuniorLLM / 281 swarm+flagstaff+mce+speciation, one
script(steps). Research suite operability: BitNet-mlx
pure research, no UI bloat, crash-safe absent=skip
(never crash, never fake present); goldend lean;
JuniorHome desktop status weights_absent, never
stale-as-live (status carries tick + source, stale
labelled); MCP read-only descriptors, no server
spin-up; dynobench-style gates pass/fail named.

Pure integer milli, stdlib, no I/O, JUNIOR_SVD=0,
train=false, weights_absent sealed. Gaia 0x24
internal, MS 0x49 export boundary only. Gate-320,
margin0 tie photon-held, abstentions denominator.
Phase/species metadata only; decide never reads it.
Chronos canonical; chronus alias input, superseded.
Destined goldend on operator word. Staged only.
"""
from __future__ import annotations
import hashlib, json

SCHEMA = "goldend-research/1"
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
# Research surfaces: pure research, no UI bloat.
SURFACES = ("bitnet_mlx", "goldend_lean",
            "juniorhome_desktop", "shore", "dynobench")
FLAGS = {"mint": False, "socket": False,
         "fetch": False, "model_pull": False,
         "ue5_launch": False, "ml_kem": False,
         "train": False, "live": False,
         "weights_present": False, "server": False,
         "bind": False, "spawn": False,
         "automated_git": False, "advice": False,
         "executed": False, "ui_bloat": False}
OPS = ("shore_drift", "shore_rescore", "shore_mount",
       "flagstaff", "species", "swarm",
       "research_probe", "status", "gates", "note")
_PERSONAL = ("personal", "private_key", "password",
             "secret", "home_address", "vin", "plate",
             "driver", "owner")
_REFUSED = ("mint", "socket", "fetch", "model_pull",
            "ue5_launch", "ml_kem", "train", "git",
            "push", "commit", "bind", "spawn",
            "server", "send", "tx", "live", "advice",
            "executed", "write", "flash", "actuate")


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
    """Winsor-P95 per-channel, exact integer deadband
    tie-to-zero, zero-guard gamma<1e-12 (milli: sum
    capped == 0 -> all zero). Returns trit list."""
    vals = [_int(v, "value") for v in values]
    if not vals:
        return []
    mags = sorted(abs(v) for v in vals)
    cap = mags[((len(mags) - 1) * 95) // 100]
    capped = [min(abs(v), cap) for v in vals]
    total = sum(capped)
    n = len(vals)
    if total == 0:
        return [0] * n
    out = []
    for v in vals:
        # 2*|v|*n > sum_capped  <=>  |v| > 0.5*gamma
        if 2 * min(abs(v), cap) * n > total:
            out.append(1 if v > 0 else -1)
        else:
            out.append(0)
    return out


def pack(trits, mode="gaia"):
    """Gaia I2_S 0->00 +1->01 -1->10 LSB-first;
    [0,1,-1,0]=0x24. MS export -1->00 0->01 +1->10,
    [0,1,-1,0]=0x49 boundary only. Code3 refused."""
    if mode not in ("gaia", "ms"):
        raise ValueError("mode gaia|ms")
    table = ({0: 0, 1: 1, -1: 2} if mode == "gaia"
             else {-1: 0, 0: 1, 1: 2})
    out = bytearray()
    for i in range(0, len(trits), 4):
        byte = 0
        for j, t in enumerate(trits[i:i + 4]):
            if t not in table:
                raise ValueError("trit refused")
            byte |= table[t] << (2 * j)
        out.append(byte)
    return bytes(out)


def masks(trits):
    pos = neg = 0
    for i, t in enumerate(trits):
        if t == 1:
            pos |= 1 << i
        elif t == -1:
            neg |= 1 << i
        elif t != 0:
            raise ValueError("trit refused")
    return pos, neg


def score_masks(pa, na, pb, nb):
    """11A-29O-9Z mask form of 11*dot-9*ham_L1."""
    agree = ((pa & pb) | (na & nb)).bit_count()
    oppose = ((pa & nb) | (na & pb)).bit_count()
    zero = DIM - agree - oppose
    return 11 * agree - 29 * oppose - 9 * zero


def decide(score, margin, meta=None):
    """meta (phase/species) never read."""
    _int(score, "score")
    _int(margin, "margin", lo=0)
    if margin == 0:
        return "photon"
    return "etched" if score >= GATE else "passed"


def resolve_region(name):
    if name == "chronos":
        return {"region": "chronos", "canonical": True,
                "shore": True}
    if name == "chronus":
        return {"region": "chronus", "canonical": False,
                "alias_of": "chronos",
                "label": "superseded",
                "generation": True}
    raise ValueError("region refused")


def _row(row):
    if not isinstance(row, (list, tuple)):
        raise ValueError("row list required")
    if len(row) != DIM:
        raise ValueError("row dim64 required")
    return [_int(v, "trit", lo=-1, hi=1) for v in row]


def shore_drift(counts):
    """Route-tree counts vs 278 baseline; divergences
    reported, absent held, never flipped."""
    if not isinstance(counts, dict):
        raise ValueError("counts dict required")
    _scan(counts)
    base = {"nodes": SHORE_NODES, "edges": SHORE_EDGES,
            "slots": SLOTS, "pin_live": PIN_LIVE}
    div, held = [], []
    for k, want in base.items():
        if k not in counts:
            held.append(k)
        elif counts[k] != want:
            div.append({"field": k, "want": want,
                        "got": counts[k]})
    state = ("held" if held else
             "passed" if div else "etched")
    return _seal({"op": "shore_drift", "state": state,
                  "divergences": div, "held": held,
                  "baseline": base, "flipped": False})


def shore_rescore(rows, queries):
    rows = [_row(r) for r in rows]
    queries = [_row(q) for q in queries]
    if not rows or not queries:
        raise ValueError("rows/queries required")
    if len(rows) > MAX_ROWS or len(queries) > 64:
        raise ValueError("bounded rows/queries")
    rm = [masks(r) for r in rows]
    etched = photon = passed = 0
    for q in queries:
        qm = masks(q)
        scores = sorted(
            (score_masks(qm[0], qm[1], p, n)
             for p, n in rm), reverse=True)
        margin = (scores[0] - scores[1]
                  if len(scores) > 1 else scores[0])
        for s in scores:
            st = decide(s, margin if s == scores[0]
                        else 1)
            if st == "etched":
                etched += 1
            elif st == "photon":
                photon += 1
            else:
                passed += 1
    denom = len(rows) * len(queries)
    return _seal({"op": "shore_rescore",
                  "etched": etched, "photon": photon,
                  "passed": passed, "denominator": denom,
                  "weights_absent": True,
                  "baseline_etched": SHORE_ETCHED,
                  "baseline_denominator": SHORE_DENOM})


def shore_mount(manifest, votes):
    """Absent overlay held weights_absent; clean +
    Flagstaff 6/6 mounted_unloaded; never loaded
    here (loader receipt exactness is shore280)."""
    if manifest is None:
        return _seal({"op": "shore_mount",
                      "state": "held",
                      "mount": "absent",
                      "weights_absent": True})
    _scan(manifest)
    ff = flagstaff(votes)
    if ff["state"] != "etched":
        return _seal({"op": "shore_mount",
                      "state": "held",
                      "mount": "held",
                      "weights_absent": True,
                      "flagstaff": ff["state"]})
    return _seal({"op": "shore_mount",
                  "state": "etched",
                  "mount": "mounted_unloaded",
                  "weights_absent": True,
                  "loaded": False})


def flagstaff(votes):
    """6-vote AND railed MCE temporals/actives; bare
    mce refused; missing voter held, never assent;
    strictest wins."""
    if not isinstance(votes, dict):
        raise ValueError("votes dict required")
    _scan(votes)
    if "mce" in votes:
        raise ValueError("bare mce refused")
    detail, held = [], []
    for name, strand in VOTERS:
        v = votes.get(name)
        if v is None:
            held.append(name)
            detail.append({"voter": name,
                           "strand": strand,
                           "vote": "held"})
        elif v in (1, "etched", "yes"):
            detail.append({"voter": name,
                           "strand": strand,
                           "vote": "etched"})
        elif v in (0, "photon"):
            held.append(name)
            detail.append({"voter": name,
                           "strand": strand,
                           "vote": "photon"})
        else:
            detail.append({"voter": name,
                           "strand": strand,
                           "vote": "passed"})
    passed = [d for d in detail
              if d["vote"] == "passed"]
    state = ("passed" if passed else
             "held" if held else "etched")
    return _seal({"op": "flagstaff", "state": state,
                  "votes": detail, "held": held,
                  "denominator": 6})


def species(channels, query):
    """Six signals dim64, present_mask absent excluded
    denominator, never measured zero. Species meta
    only."""
    if not isinstance(channels, dict):
        raise ValueError("channels dict required")
    _scan(channels)
    q = _row(query)
    qm = masks(q)
    present = 0
    detail = []
    etched = photon = passed = 0
    for i, sig in enumerate(SIGNALS):
        if sig not in channels or channels[sig] is None:
            detail.append({"signal": sig,
                           "present": False})
            continue
        present |= 1 << i
        r = _row(channels[sig])
        rm = masks(r)
        s = score_masks(qm[0], qm[1], rm[0], rm[1])
        st = decide(s, 1)
        if st == "etched":
            etched += 1
        elif st == "photon":
            photon += 1
        else:
            passed += 1
        detail.append({"signal": sig, "present": True,
                       "score": s, "state": st})
    denom = present.bit_count()
    return _seal({"op": "species", "present_mask":
                  present, "denominator": denom,
                  "etched": etched, "photon": photon,
                  "passed": passed, "detail": detail,
                  "state": "held" if denom == 0
                  else "etched"})


def swarm(items, concurrency=MAX_CONCURRENCY):
    """Bounded concurrency, one pinned item/lane,
    duplicates held never stacked, no automated git."""
    _int(concurrency, "concurrency", lo=1,
         hi=MAX_CONCURRENCY)
    if not isinstance(items, (list, tuple)):
        raise ValueError("items list required")
    if len(items) > MAX_ROWS:
        raise ValueError("bounded items")
    _scan(list(items))
    seen, accepted, held = set(), [], []
    for it in items:
        if not isinstance(it, dict):
            raise ValueError("item dict required")
        lane = it.get("lane")
        pin = it.get("pin")
        if not isinstance(lane, str) or pin is None:
            held.append({"item": it, "why": "unpinned"})
        elif lane in seen:
            held.append({"item": it,
                         "why": "duplicate_lane"})
        else:
            seen.add(lane)
            accepted.append(it)
    return _seal({"op": "swarm",
                  "accepted": len(accepted),
                  "held": len(held),
                  "denominator": len(items),
                  "concurrency": concurrency,
                  "automated_git": False,
                  "state": "etched" if accepted
                  else "held"})


def research_probe(surface, present=None, tick=0):
    """Crash-safe absent=skip: absent surface skipped
    labelled, never crash, never fake present. Pure
    research, no UI bloat."""
    if surface not in SURFACES:
        raise ValueError("surface refused")
    _int(tick, "tick", lo=0)
    if present is None:
        return _seal({"op": "research_probe",
                      "surface": surface,
                      "state": "held", "skipped": True,
                      "present": False, "tick": tick,
                      "weights_absent": True,
                      "ui_bloat": False})
    _scan({"present": present})
    return _seal({"op": "research_probe",
                  "surface": surface,
                  "state": "etched", "skipped": False,
                  "present": True, "tick": tick,
                  "weights_absent": True,
                  "ui_bloat": False})


def status(tick=0, source="operator", last_tick=None):
    """Desktop status: weights_absent, tick+source
    carried, stale labelled, never stale-as-live."""
    _int(tick, "tick", lo=0)
    if source not in ("operator", "synthetic",
                      "bench"):
        raise ValueError("source refused")
    stale = (last_tick is not None
             and _int(last_tick, "last_tick", lo=0)
             < tick)
    return _seal({"op": "status", "tick": tick,
                  "source": source, "stale": stale,
                  "live": False,
                  "weights_absent": True,
                  "state": "photon" if stale
                  else "etched",
                  "label": "stale" if stale
                  else "current_labelled"})


def gates(checks):
    """Dynobench-style gates: named pass/fail, failure
    visible, denominator kept."""
    if not isinstance(checks, dict) or not checks:
        raise ValueError("checks dict required")
    _scan(checks)
    if len(checks) > 32:
        raise ValueError("bounded checks")
    detail, failed = [], []
    for name in sorted(checks):
        ok = checks[name] in (1, "pass", "etched")
        detail.append({"gate": name,
                       "state": "etched" if ok
                       else "passed"})
        if not ok:
            failed.append(name)
    return _seal({"op": "gates", "detail": detail,
                  "failed": failed,
                  "passed_gates": len(checks) - len(failed),
                  "denominator": len(checks),
                  "state": "etched" if not failed
                  else "passed"})


def mcp_tools():
    """Read-only descriptors only; no server spin-up,
    no bind/spawn/socket."""
    return _seal({
        "op": "mcp_tools", "transport": "stdio",
        "server": False, "bind": False,
        "spawn": False, "socket": False,
        "tools": [{"name": f"research.{op}",
                   "read_only": True,
                   "flags": dict(FLAGS)}
                  for op in OPS]})


def dispatch(op, args=None):
    if op in _REFUSED:
        raise ValueError(f"op refused {op}")
    if op not in OPS:
        raise ValueError(f"op refused {op}")
    args = args or {}
    _scan(args)
    fn = {"shore_drift": lambda a: shore_drift(
              a["counts"]),
          "shore_rescore": lambda a: shore_rescore(
              a["rows"], a["queries"]),
          "shore_mount": lambda a: shore_mount(
              a.get("manifest"), a.get("votes", {})),
          "flagstaff": lambda a: flagstaff(a["votes"]),
          "species": lambda a: species(
              a["channels"], a["query"]),
          "swarm": lambda a: swarm(
              a["items"], a.get("concurrency",
                                MAX_CONCURRENCY)),
          "research_probe": lambda a: research_probe(
              a["surface"], a.get("present"),
              a.get("tick", 0)),
          "status": lambda a: status(
              a.get("tick", 0), a.get("source",
                                     "operator"),
              a.get("last_tick")),
          "gates": lambda a: gates(a["checks"]),
          "note": lambda a: _seal(
              {"op": "note", "state": "etched",
               "text": str(a.get("text", ""))[:128]})}
    return fn[op](args)


def script(steps, name="research"):
    """One bounded script, receipts close-linked,
    abstentions denominator. Refused ops rejected
    before any step runs."""
    if not isinstance(steps, (list, tuple)):
        raise ValueError("steps list required")
    if not steps or len(steps) > MAX_STEPS:
        raise ValueError("bounded steps")
    _scan(list(steps))
    for st in steps:
        if not isinstance(st, dict):
            raise ValueError("step dict required")
        op = st.get("op")
        if op in _REFUSED or op not in OPS:
            raise ValueError(f"op refused {op}")
    receipts = []
    prev = None
    etched = photon = passed = held = denom = 0
    for st in steps:
        rec = dispatch(st["op"], st.get("args", {}))
        rec = dict(rec)
        rec["prev_close_256"] = prev
        rec = _seal(rec)
        prev = rec["close_256"]
        receipts.append(rec)
        denom += rec.get("denominator", 1)
        etched += rec.get("etched", 0) if isinstance(
            rec.get("etched"), int) else 0
        photon += rec.get("photon", 0) if isinstance(
            rec.get("photon"), int) else 0
        passed += rec.get("passed", 0) if isinstance(
            rec.get("passed"), int) else 0
        if rec.get("state") == "held":
            held += 1
        elif rec.get("state") == "etched" and \
                "etched" not in rec:
            etched += 1
        elif rec.get("state") == "passed" and \
                "passed" not in rec:
            passed += 1
        elif rec.get("state") == "photon":
            photon += 1
    return _seal({
        "schema": SCHEMA, "name": name,
        "steps": len(steps), "receipts": receipts,
        "tip": prev, "etched": etched,
        "photon": photon, "passed": passed,
        "held": held, "denominator": denom,
        "gate": GATE, "horizon_mz": HORIZON_MZ,
        "weights_absent": True, "train": False,
        "flags": dict(FLAGS),
        "close_formula_id": CLOSE_FORMULA_ID})


def _synthetic_rows(n=98, seed=282):
    rows = []
    x = seed
    for _ in range(n):
        row = []
        for _ in range(DIM):
            x = (1103515245 * x + 12345) % (1 << 31)
            row.append((x % 3) - 1)
        rows.append(row)
    return rows


def bench(n=400):
    _int(n, "n", lo=1, hi=10000)
    rows = _synthetic_rows(98)
    queries = rows[:8]
    steps = [
        {"op": "shore_drift", "args": {"counts": {
            "nodes": 98, "edges": 91, "slots": 28,
            "pin_live": 22}}},
        {"op": "shore_rescore", "args": {
            "rows": rows, "queries": queries}},
        {"op": "shore_mount", "args": {
            "manifest": None, "votes": {}}},
        {"op": "flagstaff", "args": {"votes": {
            name: 1 for name, _ in VOTERS}}},
        {"op": "species", "args": {
            "channels": {s: rows[i] for i, s in
                         enumerate(SIGNALS[:5])},
            "query": rows[0]}},
        {"op": "swarm", "args": {"items": [
            {"lane": f"lane{i}", "pin": i}
            for i in range(5)] + [
            {"lane": "lane0", "pin": 9}]}},
        {"op": "research_probe", "args": {
            "surface": "bitnet_mlx", "tick": n}},
        {"op": "research_probe", "args": {
            "surface": "goldend_lean",
            "present": 1, "tick": n}},
        {"op": "status", "args": {
            "tick": n, "source": "synthetic",
            "last_tick": n}},
        {"op": "status", "args": {
            "tick": n, "source": "synthetic",
            "last_tick": 0}},
        {"op": "gates", "args": {"checks": {
            "bounds": 1, "denominator": 1,
            "sealed_flags": 1, "absent_skip": 1,
            "stale_labelled": 1, "close_rerun": 1}}},
        {"op": "note", "args": {"text": "shore282"}},
    ]
    out = script(steps, name="bench282")
    # n scales tick label only; counts deterministic.
    return _seal({
        "schema": SCHEMA, "n": n,
        "etched": out["etched"], "photon": out["photon"],
        "passed": out["passed"], "held": out["held"],
        "denominator": out["denominator"],
        "steps": out["steps"], "tip": out["tip"],
        "weights_absent": True, "train": False,
        "synthetic": True, "live": False,
        "close_formula_id": CLOSE_FORMULA_ID})


if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
