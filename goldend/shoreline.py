# SPDX-License-Identifier: MIT
"""shoreline — route-tree JuniorLLM shoreline inference.

Stage278 inserts the route trees already given away in
public ecosystem dev as shoreline dataset rows: registry
28 slots / 22 pin:live, 6 planes, rails strands, dyno
suite ops, Land/Sea/goldend routes, MCP tool catalog,
gate/pore decision paths. Each node/edge is a dim64
trit row with present_mask; shoreline scoring is
juniorllm-inference-run/1, gate-320, horizon_mz2000,
margin0 tie photon-held, abstentions in denominator.

Route-tree inference only: weights_absent, NOT trained
weights, no model claim, train=false. Only already-
public ecosystem structure; no personal data.
Pure integer milli, stdlib, no I/O, JUNIOR_SVD=0.
Gaia I2_S 0x24 internal, MS 0x49 export boundary only.
Mask scorer 11A-29O-9Z. Phase metadata only; decide
never reads it. Destined goldend shoreline or
JuniorAGI overlay shoreline on operator word; neither
picked here.
"""
from __future__ import annotations
import hashlib, json

SCHEMA = "juniorllm-inference-run/1"
SPLIT_ID = "shoreline278_route_trees_v1"
CLOSE_FORMULA_ID = \
    "sha256_canon_json_excl_wall_close16_alias_v1"
GATE = -320
HORIZON_MZ = 2000
DIM = 64
JUNIOR_SVD = 0
PLANES = ("os", "vault", "notes", "media", "cad", "stock")
FLAGS = {"mint": False, "socket": False, "fetch": False,
         "model_pull": False, "ue5_launch": False,
         "ml_kem": False, "train": False,
         "weights_present": False, "live": False,
         "advice": False, "executed": False}
_PERSONAL = ("personal", "private_key", "password",
             "secret", "home_address", "vin", "plate",
             "driver", "owner")
_REFUSED = ("write", "clear", "flash", "actuate",
            "tune", "advice", "send", "tx", "vin",
            "live", "train", "model_pull", "socket",
            "bind", "spawn")

# --- public route trees ------------------------------
# (tree, present_mask, [(node, parent, state), ...])
# Registry pin states named only where already public
# and settled; other slots carry generic "slot" state,
# pin_live total 22 recorded at the root, never guessed
# per-slot.
_SLOTS = (
    "JuniorHome", "BitNet-mlx", "FrameForge2D",
    "JuniorCoach", "JuniorMemSys", "JuniorFetch",
    "JuniorOmega", "JuniorEngrTools", "JuniorClimbs",
    "JuniorStock", "JuniorQuant", "stocksnode",
    "web3node", "JuniorSOL", "AGI_SDK", "JuniorAGI",
    "JuniorDrive", "crispy-mouse", "JuniorPoker",
    "JuniorPython-Suite", "JuniorPiPython",
    "JuniorPiThon", "FrameForge", "JuniorCloud",
    "JuniorSolana", "JuniorLand", "JuniorSea",
    "goldend")
_SLOT_STATE = {23: "pin:gated", 25: "archived",
               26: "pin:live", 27: "pin:live",
               28: "pin:live"}


def _registry_nodes():
    nodes = [("registry28", None, "pin_live22")]
    for i, name in enumerate(_SLOTS, 1):
        nodes.append(("slot%02d:%s" % (i, name),
                      "registry28",
                      _SLOT_STATE.get(i, "slot")))
    nodes.append(("slotNone:JuniorLandSea",
                  "registry28", "pin:probe-only"))
    return nodes


TREES = (
    ("registry", 63, tuple(_registry_nodes())),
    ("planes", 63, (("planes6", None, "root"),) +
     tuple((p, "planes6", "plane") for p in PLANES)),
    ("rails", 63,
     (("rails", None, "root"),
      ("mce:temporals", "rails", "strand"),
      ("mce:actives", "rails", "strand")) +
     tuple((r, "mce:temporals", "rail") for r in
           ("gpio", "i2c", "spi", "uart", "pwm",
            "usbc", "can", "obd")) +
     (("dyno", "mce:actives", "rail"),)),
    ("dyno_ops", 63,
     (("dyno_suite", None, "root"),) +
     tuple((op, "dyno_suite", "op") for op in
           ("load_cell", "inertia", "can", "obd",
            "supported", "dtc", "freeze", "stream",
            "sim", "correlation", "goertzel",
            "channel", "bench_round", "note"))),
    ("landsea_goldend", 63,
     (("landsea", None, "root"),
      ("slot26:JuniorLand", "landsea", "pin:live"),
      ("slot27:JuniorSea", "landsea", "pin:live"),
      ("slot28:goldend", "landsea", "pin:live"),
      ("slotNone:JuniorLandSea", "landsea",
       "pin:probe-only"),
      ("desk", "landsea", "descriptive_paper"),
      ("controller204", "slot26:JuniorLand",
       "candidate_not_wired"),
      ("flagstaff6", "slot28:goldend", "vote_and"))),
    ("mcp_catalog", 63,
     (("mcp_tools", None, "root"),) +
     tuple((t, "mcp_tools", "read_only") for t in
           ("load_cell", "inertia", "can",
            "can_stream", "obd", "supported", "dtc",
            "freeze", "compare", "note", "stream",
            "sim", "correlation", "goertzel",
            "channel", "bench_round"))),
    ("gate_pore", 63,
     (("gate", None, "root"),
      ("gate-320", "gate", "scorer"),
      ("horizon2000", "gate", "horizon_mz"),
      ("tie_photon", "gate-320", "abstain"),
      ("flagstaff6", "gate", "vote_and"),
      ("present_mask", "gate", "absent_not_zero"),
      ("abstain_denominator", "gate", "counted"),
      ("weights_absent", "gate", "labelled"),
      ("split_custody", "gate", "held"))),
)


def _int(v, name, lo=None, hi=None):
    if not isinstance(v, int) or isinstance(v, bool):
        raise ValueError(name + " int required")
    if lo is not None and v < lo:
        raise ValueError(name + " below range")
    if hi is not None and v > hi:
        raise ValueError(name + " above range")
    return v


def _close(obj):
    raw = json.dumps(obj, sort_keys=True,
                     separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def _seal(rec):
    rec["close_256"] = _close(rec)
    rec["close"] = rec["close_256"][:16]
    return rec


def _scan(obj, path="args"):
    if isinstance(obj, bool) or isinstance(obj, float):
        raise ValueError(path + " float/bool refused")
    if isinstance(obj, dict):
        for k, v in obj.items():
            if any(p in str(k).lower().split("_")
                   for p in _PERSONAL):
                raise ValueError("personal key refused")
            _scan(v, path + "." + str(k))
    elif isinstance(obj, (list, tuple)):
        if len(obj) > 8192:
            raise ValueError(path + " unbounded refused")
        for i, v in enumerate(obj):
            _scan(v, "%s[%d]" % (path, i))
    elif obj is not None and not isinstance(obj, (int, str)):
        raise ValueError(path + " type refused")


# --- lean substrate ----------------------------------
def junior_absmean(values):
    """Winsor-P95 exact-integer quantize, tie -> 0."""
    vals = list(values)
    if not vals:
        raise ValueError("values non-empty")
    for v in vals:
        _int(v, "value")
    mags = sorted(abs(v) for v in vals)
    cap = mags[((len(vals) - 1) * 95) // 100]
    sum_capped = sum(min(m, cap) for m in mags)
    trits = [0 if sum_capped == 0 or
             2 * abs(v) * len(vals) <= sum_capped
             else (1 if v > 0 else -1) for v in vals]
    return {"trits": trits, "sum_capped": sum_capped,
            "n": len(vals), "cap": cap}


_GAIA = {0: 0, 1: 1, -1: 2}
_MS = {-1: 0, 0: 1, 1: 2}


def pack(trits, mode="gaia"):
    table = _GAIA if mode == "gaia" else _MS \
        if mode == "ms" else None
    if table is None:
        raise ValueError("mode gaia|ms")
    out = bytearray()
    for i in range(0, len(trits), 4):
        byte = 0
        for j, t in enumerate(trits[i:i + 4]):
            if t not in table or isinstance(t, bool):
                raise ValueError("trit -1|0|1")
            byte |= table[t] << (2 * j)
        out.append(byte)
    return bytes(out)


def unpack(data, n, mode="gaia"):
    inv = {v: k for k, v in (_GAIA if mode == "gaia"
                             else _MS).items()} \
        if mode in ("gaia", "ms") else None
    if inv is None:
        raise ValueError("mode gaia|ms")
    _int(n, "n", 0)
    if len(data) != (n + 3) // 4:
        raise ValueError("packed length mismatch")
    trits = []
    for i in range(n):
        code = (data[i // 4] >> (2 * (i % 4))) & 3
        if code == 3:
            raise ValueError("code3 refused")
        trits.append(inv[code])
    if n % 4 and data[-1] >> (2 * (n % 4)):
        raise ValueError("nonzero tail refused")
    return trits


def masks(trits):
    pos = neg = 0
    for i, t in enumerate(trits):
        if t == 1:
            pos |= 1 << i
        elif t == -1:
            neg |= 1 << i
        elif t != 0 or isinstance(t, bool):
            raise ValueError("trit -1|0|1")
    return pos, neg


def score_masks(pa, na, pb, nb):
    agree = ((pa & pb) | (na & nb)).bit_count()
    oppose = ((pa & nb) | (na & pb)).bit_count()
    return 11 * agree - 29 * oppose \
        - 9 * (DIM - agree - oppose)


def classify(score, margin=None, present=True):
    if not present:
        return "held"
    _int(score, "score")
    if margin is not None:
        _int(margin, "margin")
        if margin == 0:
            return "photon"
    return "etched" if score > GATE else \
        "photon" if score == GATE else "passed"


def phase_meta(values):
    """Derived label, metadata only; decide never reads."""
    vals = list(values)
    if len(vals) < 3:
        return {"phase": "unphased", "meta_only": True}
    vel = vals[-1] - vals[0]
    acc = (vals[-1] - vals[-2]) - (vals[1] - vals[0])
    label = ("ghost" if vel == 0 and acc == 0 else
             "thrust_up" if vel >= 0 and acc >= 0 else
             "drift_up" if vel >= 0 else
             "drift_down" if acc >= 0 else "thrust_down")
    return {"phase": label, "vel_milli": vel,
            "acc_milli": acc, "meta_only": True}


# --- route-tree rows ---------------------------------
_STATE_CODE = {"root": 3, "pin:live": 5, "pin:gated": 2,
               "pin:probe-only": 1, "archived": -3,
               "slot": 4, "plane": 4, "rail": 4,
               "strand": 3, "op": 4, "read_only": 4,
               "scorer": 5, "abstain": 0,
               "descriptive_paper": 2,
               "candidate_not_wired": 1,
               "vote_and": 5, "horizon_mz": 3,
               "absent_not_zero": 3, "counted": 3,
               "labelled": 2, "held": 0,
               "pin_live22": 5}


def _depth(nodes, name):
    parent = {n: p for n, p, _s in nodes}
    d, cur = 0, name
    while parent.get(cur) is not None:
        cur = parent[cur]
        d += 1
        if d > 16:
            raise ValueError("tree depth bounded")
    return d


def _features(tree_idx, index, depth, state,
              present_mask):
    """Structured milli features, dim64 blocks.

    0-51 tree identity (balanced deterministic codebook
    row per tree, cross-tree near half oppose so the
    gate can pass them), 52-55 depth/state, 56-63
    index band. present_mask rides the record, absent
    never measured zero. Deterministic, no hashing of
    names, no personal data.
    """
    code = _STATE_CODE.get(state, 2)
    seed = 278 + tree_idx * 97
    vals = []
    for i in range(DIM):
        if i < 52:
            seed = (seed * 1103515245 + 12345) % 2147483648
            v = 2000 if (seed >> 16) & 1 else -2000
        elif i < 56:
            v = (depth + code) * 500 if i % 3 else -1400
        else:
            v = 1400 if (index >> (i - 56)) & 1 else -1400
        vals.append(v)
    return vals


def rows():
    """All route-tree node rows, dim64 trit each."""
    out = []
    for t_idx, (tree, pmask, nodes) in enumerate(TREES):
        children = {}
        for name, parent, _s in nodes:
            if parent is not None:
                children[parent] = \
                    children.get(parent, 0) + 1
        for index, (name, parent, state) in \
                enumerate(nodes):
            depth = _depth(nodes, name)
            feats = _features(t_idx, index, depth,
                              state, pmask)
            q = junior_absmean(feats)
            pos, neg = masks(q["trits"])
            out.append({
                "tree": tree, "node": name,
                "parent": parent, "state": state,
                "depth": depth,
                "children": children.get(name, 0),
                "present_mask": pmask, "dim": DIM,
                "trits": q["trits"], "pos": pos,
                "neg": neg,
                "zero_count": q["trits"].count(0),
                "packed": pack(q["trits"]).hex(),
                "packed_ms_export":
                    pack(q["trits"], "ms").hex(),
                "phase": phase_meta(feats),
            })
    return out


def edges():
    out = []
    for tree, _pm, nodes in TREES:
        for name, parent, _s in nodes:
            if parent is not None:
                out.append({"tree": tree,
                            "parent": parent,
                            "node": name})
    return out


def decide(row, query, margin=None):
    """Score one row vs query row; phase never read."""
    score = score_masks(row["pos"], row["neg"],
                        query["pos"], query["neg"])
    return {"node": row["node"], "tree": row["tree"],
            "score": score,
            "state": classify(
                score, margin,
                present=row["present_mask"] != 0),
            "gate": GATE, "horizon_mz": HORIZON_MZ}


def run(queries=None):
    """Shoreline inference over route-tree rows.

    Queries default to each tree root plus the
    LandSea composite node. Every node-query pair is
    in the denominator; top1 margin0 tie is photon.
    """
    all_rows = rows()
    if queries is None:
        roots = [r for r in all_rows
                 if r["parent"] is None]
        composite = [r for r in all_rows
                     if r["node"] ==
                     "slotNone:JuniorLandSea"
                     and r["tree"] == "landsea_goldend"]
        queries = roots + composite
    counts = {"etched": 0, "photon": 0, "passed": 0,
              "held": 0}
    per_query = []
    for query in queries:
        scored = sorted(
            (decide(r, query) for r in all_rows),
            key=lambda d: (-d["score"], d["tree"],
                           d["node"]))
        for d in scored:
            counts[d["state"]] += 1
        margin = scored[0]["score"] - scored[1]["score"] \
            if len(scored) > 1 else scored[0]["score"]
        top_state = classify(scored[0]["score"], margin)
        per_query.append({
            "query": query["node"],
            "query_tree": query["tree"],
            "top1": scored[0]["node"],
            "top1_tree": scored[0]["tree"],
            "top1_score": scored[0]["score"],
            "margin": margin, "top1_state": top_state,
            "etched": sum(1 for d in scored
                          if d["state"] == "etched"),
            "photon": sum(1 for d in scored
                          if d["state"] == "photon"),
            "passed": sum(1 for d in scored
                          if d["state"] == "passed"),
            "denominator": len(scored)})
    denom = sum(counts.values())
    rec = {
        "schema": SCHEMA, "split_id": SPLIT_ID,
        "close_formula_id": CLOSE_FORMULA_ID,
        "gate": GATE, "horizon_mz": HORIZON_MZ,
        "trees": len(TREES),
        "tree_names": [t for t, _p, _n in TREES],
        "nodes": len(all_rows), "edges": len(edges()),
        "queries": len(queries),
        "denominator": denom, "counts": counts,
        "per_query": per_query,
        "weights_absent": True,
        "inference_kind": "route_tree",
        "trained": False, "model_claim": False,
        "float_bytes": len(all_rows) * DIM * 4,
        "trit_bytes": len(all_rows) * DIM // 4,
        "flags": dict(FLAGS), "junior_svd": JUNIOR_SVD,
        "registry_slots": 28, "registry_pin_live": 22,
        "destined": ["goldend shoreline",
                     "JuniorAGI overlay shoreline"],
        "destination_picked": False,
    }
    return _seal(rec)


def dispatch(op, args=None):
    """MCP read-only descriptor dispatch, pure."""
    if op in _REFUSED:
        raise ValueError("op refused: " + str(op))
    args = args or {}
    _scan(args)
    if op == "run":
        return run()
    if op == "rows":
        return {"nodes": len(rows()),
                "edges": len(edges()),
                "trees": len(TREES)}
    if op == "trees":
        return {"trees": [t for t, _p, _n in TREES]}
    raise ValueError("unknown op: " + str(op))


def mcp_tools():
    return [{"name": "shoreline_" + op,
             "read_only": True, "transport": "stdio",
             "spawn": False, "socket": False,
             "server": False, "bind": False,
             "flags": dict(FLAGS)}
            for op in ("run", "rows", "trees")]


def bench():
    rec = run()
    rec["bench"] = "shoreline278"
    rec["land277_etched"] = 0
    rec["land277_denominator"] = 14
    # reseal after bench annotation
    rec.pop("close", None)
    rec.pop("close_256", None)
    return _seal(rec)


if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
