"""Stage316 JuniorAstra swarm align, again.

Constellation filter (stage315) aligned alongside JuniorHome module
capabilities (deck/local/MCP/sovereign/globe/SceneForge/rails/deploy)
and goldend swarm/agent workflows (Flagstaff/species/shore/narwhal,
9 scheduler lanes, pin209 one pinned proof-gated item per lane run).
Home is rails: operator surface, read-only status, weights_absent
labelled, no server spun up, no personal data in globe. Goldend is
protocol: pin registry + Flagstaff 6-vote AND + alignment stop,
loopback rate 0.05, sealed flags false. Astra stars are dim64 rows
with present_mask; filter gate-320 margin, tie photon-held; phase and
species are derived metadata decide never reads. configv00 context
required for config landing; bare config denies loudly. Staged only,
no git, destined goldend / JuniorHome rails integrate candidate.
"""
import hashlib, json

DIM = 64
GATE = -320
PLANES = 6
PLANE_CANDIDATE = "narwhal"
REGISTRY = {"slots": 28, "pin_live": 22}
CONFIG = "configv00"
HEADS = {"JuniorHome": "dfef9879", "goldend": "f43f5bc9",
         "JuniorMemSys": "d2e154f8", "BitNet-mlx": "952ce530",
         "JuniorDrive": "202d5d49", "JuniorAGI": "c7ce60fc",
         "web3node": "f2a10ea0"}
HOME_MODULES = {
    "deck": ("command", "status", "ledger_stream"),
    "local": ("model_status", "weights_absent", "mount_state"),
    "mcp": ("links", "ports", "read_only_descriptors"),
    "sovereign": ("registry", "pins", "sealed_flags"),
    "globe": ("generic_layers", "no_personal_data", "routegraph"),
    "sceneforge": ("editor", "signal_routegraph", "host_worker"),
    "rails": ("temporals", "actives", "config_land", "deny_log"),
    "deploy": ("dyno_status", "gates", "receipts"),
}
SWARM = {
    "flagstaff": ("alignment", "pin", "custody", "bounds", "flags",
                  "receipt"),
    "species": ("alignment", "pruning", "dist", "receipts"),
    "shore": ("route_trees", "drift", "rescore", "mount"),
    "narwhal": ("anchor_touch", "recall_layer", "ring_margin"),
}
LANES = ("compile-swarm", "train-4b", "pack-chain", "drive-deploy",
         "trit-kernel", "land", "sea", "daily-audit", "weekly-chief")
PIN209 = {"one_pinned_per_lane_run": True, "proof_gated": True,
          "divergences": "reported_never_flipped"}
MCE_TEMPORALS = ("alignment", "pin", "custody")
MCE_ACTIVES = ("bounds", "flags", "receipt")
MCE_STRANDS = 7
MCP_TOOLS = tuple(f"astraswarm_{n}" for n in (
    "home", "swarm", "lane", "astra", "align", "flagstaff", "species",
    "shore", "narwhal", "rails", "config", "status", "note"))
OPS = ("home", "swarm", "lane", "astra", "align", "status", "note")
REFUSED = ("train", "fetch", "generate", "private_read", "private_copy",
           "registry_flip", "plane_flip", "mint", "socket", "model_pull",
           "ue5_launch", "ml_kem", "actuate", "server_start",
           "personal_layer", "git_commit", "delete")
SEALED = {k: False for k in ("mint", "socket", "fetch", "model_pull",
          "ue5_launch", "ml_kem", "train", "actuate", "wired")}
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
    trits = tuple(0 if v is None or 2 * abs(v) * n <= sum_capped
                  else (1 if v > 0 else -1) for v in row)
    return {"trits": trits, "sum_capped": sum_capped, "n": n, "cap": cap,
            "present": sum(present_mask(row))}


_GAIA = {0: 0, 1: 1, -1: 2}   # internal I2_S [0,1,-1,0] -> 0x24
_MS = {-1: 0, 0: 1, 1: 2}     # export boundary only -> 0x49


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
    best = max((abs(v), -i, i, v) for i, v in enumerate(row)
               if v is not None)
    return {"index": best[2], "value": best[3],
            "sign": 1 if best[3] > 0 else -1 if best[3] < 0 else 0}


def home_module(name):
    if name not in HOME_MODULES:
        return _deny(f"home/{name}", "unknown_home_module")
    return {"ok": True, "module": name,
            "capabilities": HOME_MODULES[name], "read_only": True,
            "server": False, "weights_absent": True,
            "personal_data": False, "head": HEADS["JuniorHome"]}


def swarm_surface(name):
    if name not in SWARM:
        return _deny(f"swarm/{name}", "unknown_swarm_surface")
    return {"ok": True, "surface": name, "capabilities": SWARM[name],
            "loopback_only": True, "rate": "0.05",
            "sealed_flags": dict(SEALED), "head": HEADS["goldend"]}


def lane_run(lane, pinned_items):
    """pin209: exactly one pinned proof-gated item per lane run."""
    if lane not in LANES:
        return _deny(f"lane/{lane}", "unknown_lane")
    if not isinstance(pinned_items, (list, tuple)) or \
            len(pinned_items) != 1:
        return _deny(f"lane/{lane}", "pin209_one_pinned_required")
    item = pinned_items[0]
    if not isinstance(item, dict) or not item.get("proof"):
        return _deny(f"lane/{lane}", "pin209_proof_gated")
    return {"ok": True, "lane": lane, "pinned": item.get("slot"),
            "pin": item.get("pin"), "git": False,
            "divergences": "reported_never_flipped"}


def flagstaff(votes):
    """6-vote AND over MCE temporals+actives; bare mce refused."""
    if votes == "mce" or votes == "rope":
        return _deny("flagstaff", "bare_token_refused")
    if not isinstance(votes, dict):
        return _deny("flagstaff", "votes_not_mapping")
    strands = MCE_TEMPORALS + MCE_ACTIVES
    missing = [s for s in strands if s not in votes]
    if missing:
        return {"ok": False, "class": "held", "missing": missing,
                "deny_logged": False, "silent_deny": False}
    ok = all(votes[s] is True for s in strands)
    return {"ok": ok, "class": "etched" if ok else "held",
            "votes": len(strands), "strands": MCE_STRANDS}


def align():
    """Home capabilities x swarm surfaces alignment matrix."""
    pairs = []
    for mod, caps in HOME_MODULES.items():
        for surf, scaps in SWARM.items():
            shared = sorted(set(caps) & set(scaps))
            pairs.append({"home": mod, "swarm": surf,
                          "shared": shared,
                          "aligned": bool(shared) or mod in
                          ("rails", "mcp", "sovereign")})
    return {"ok": True, "pairs": pairs, "home_modules": len(HOME_MODULES),
            "swarm_surfaces": len(SWARM), "lanes": len(LANES),
            "config": CONFIG, "registry": dict(REGISTRY),
            "planes": PLANES, "plane_candidate": PLANE_CANDIDATE}


def config_land(manifest):
    """configv00: configs land only with context manifest."""
    if not isinstance(manifest, dict):
        return _deny("config", "bare_config_no_context")
    need = ("label", "pack", "close", "heads", "registry", "planes",
            "weights")
    missing = [k for k in need if k not in manifest]
    if missing:
        return _deny("config", "config_context_missing:" +
                     ",".join(missing))
    if manifest["label"] != CONFIG:
        return _deny("config", "config_label_not_configv00")
    return {"ok": True, "label": CONFIG, "landed": True,
            "silent_deny": False}


def astra_filter(query, rows):
    """Constellation filter over star rows; denominator keeps all."""
    bad = _check_row(query, "astra/query")
    if bad:
        return bad
    q = junior_absmean(query)
    counts = {"etched": 0, "photon": 0, "held": 0}
    edges = 0
    etched_idx = []
    for i, row in enumerate(rows):
        bad = _check_row(row, f"astra/star{i}")
        if bad:
            counts["held"] += 1
            continue
        r = junior_absmean(row)
        s = score(q["trits"], r["trits"], present_mask(query),
                  present_mask(row))
        counts[s["class"]] += 1
        if s["class"] == "etched":
            etched_idx.append(i)
    edges = len(etched_idx) * (len(etched_idx) - 1) // 2
    return {"ok": True, **counts, "denominator": len(rows),
            "edges": edges, "etched_idx": etched_idx}


def _close(payload):
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True, default=str).encode()).hexdigest()[:16]


def script(steps):
    """Bounded script; refused ops rejected before any step runs."""
    if not isinstance(steps, (list, tuple)) or len(steps) > 64:
        return _deny("script", "steps_not_bounded_list")
    for st in steps:
        if not isinstance(st, dict) or st.get("op") in REFUSED:
            return _deny(f"script/{st.get('op') if isinstance(st, dict) else st}",
                         "refused_op")
        if st.get("op") not in OPS:
            return _deny(f"script/{st.get('op')}", "unknown_op")
    receipts, counts = [], {"etched": 0, "photon": 0, "held": 0}
    prev = "0" * 16
    for st in steps:
        op = st["op"]
        if op == "home":
            r = home_module(st.get("module", "rails"))
            cls = "etched" if r.get("ok") else "held"
        elif op == "swarm":
            r = swarm_surface(st.get("surface", "flagstaff"))
            cls = "etched" if r.get("ok") else "held"
        elif op == "lane":
            r = lane_run(st.get("lane", "land"),
                         st.get("pinned", [{"slot": 26, "pin": "live",
                                            "proof": True}]))
            cls = "etched" if r.get("ok") else "held"
        elif op == "astra":
            r = astra_filter(st["query"], st["rows"])
            cls = "etched" if r.get("etched") else \
                "photon" if r.get("photon") else "held"
        elif op == "align":
            r = align()
            cls = "etched"
        elif op == "status":
            r = {"ok": True, "config": CONFIG, "heads": dict(HEADS),
                 "registry": dict(REGISTRY), "weights_absent": True,
                 "train": False, "sealed_flags": dict(SEALED)}
            cls = "photon"
        else:
            r = {"ok": True, "note": str(st.get("note", ""))[:120]}
            cls = "held"
        counts[cls] += 1
        prev = _close({"prev": prev, "op": op, "class": cls})
        receipts.append({"op": op, "class": cls, "close": prev,
                         "result_ok": bool(r.get("ok"))})
    return {"ok": True, **counts, "denominator": len(steps),
            "receipts": receipts, "close": prev,
            "deny_logged": len(DENY_LOG), "silent_deny": False}


def _synthetic(n=400):
    rows = []
    for i in range(n):
        row = []
        for j in range(DIM):
            if (i + j) % 17 == 0:
                row.append(None)
            elif i < 40:
                row.append((900 if j % 2 == 0 else -900) +
                           ((i + j) % 50))
            else:
                row.append(((i * 31 + j * 17) % 2001) - 1000)
        rows.append(row)
    query = [900 if j % 2 == 0 else -900 for j in range(DIM)]
    return query, rows


def bench(n=400):
    DENY_LOG.clear()
    query, rows = _synthetic(n)
    f = astra_filter(query, rows)
    a = align()
    steps = [{"op": "home", "module": m} for m in HOME_MODULES] + \
        [{"op": "swarm", "surface": s} for s in SWARM] + \
        [{"op": "lane", "lane": ln} for ln in LANES] + \
        [{"op": "astra", "query": query, "rows": rows[:32]},
         {"op": "align"}, {"op": "status"}, {"op": "note",
                                              "note": "configv00"}]
    sc = script(steps)
    payload = {"n": n, "etched": f["etched"], "photon": f["photon"],
               "held": f["held"], "denominator": f["denominator"],
               "edges": f["edges"], "pairs": len(a["pairs"]),
               "home_modules": a["home_modules"],
               "swarm_surfaces": a["swarm_surfaces"],
               "lanes": a["lanes"], "script_etched": sc["etched"],
               "script_photon": sc["photon"], "script_held": sc["held"],
               "script_denominator": sc["denominator"],
               "deny_logged": len(DENY_LOG), "silent_deny": 0,
               "synthetic": True, "config": CONFIG}
    payload["close"] = _close(payload)
    return payload


if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
