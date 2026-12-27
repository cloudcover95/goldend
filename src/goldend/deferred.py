# SPDX-License-Identifier: MIT
"""Deferred19 parity, goldend-side (live repos untouched, no merge):
memsys_palace 3 + osai/mce 5 + activepieces 4 + temporal 7 = 19 live-only
symbols vs live 227d21aa. Semantics ported from live text (approved audit),
reimplemented trit-only: no SVD, no socket/fetch, header-only T67 (never
body), in-memory palace/ledger (no parquet/02_Assets), model-agnostic
generator legal-gated rejected-not-repaired, flags false, loopback."""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, junior_absmean, gaia_receipt
from .frameforge import quantize_generator_output

DEFERRED19 = {
 "ports/brain/memsys_palace.py": ["_record_transition", "delta_etch", "predict_future_patterns"],
 "ports/osai/mce.py": ["_mod", "evaluate_land_vs_sea", "goldend_bus_selftest",
                       "run_tripack_land_vs_sea", "t67_kinship_header_filter"],
 "ports/workflows/activepieces_trit_flows.py": ["_flt_lvs", "_goldend_sim", "_lvs_mce_act", "_t67_hdr_act"],
 "ports/workflows/temporal_trit_durable.py": ["_goldend_seal", "_land_goldend", "_mce_arbitrate",
   "_sea_poseidon", "_t67_hdr", "_temp_duty", "build_mce_land_vs_sea_goldend_steps"],
}
DEFERRED_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND, "flags": dict(FLAGS),
 "deferred_total": 19, "generator": "callable(context)->floats|trits, model_pull=false"}
LAND = {"capture_tick": 484, "score": 513.1583, "vehicle": "JuniorLand Touring"}
SEA = {"capture_tick": 561, "score": 427.9377}
_FORBIDDEN_BODY = {"body", "content", "payload_body", "text", "raw"}

def _text_trits(text, n=64):
    seed = hashlib.sha256(text.encode()).digest()
    vals = [((seed[i % 32] >> (i % 8)) & 3) - 1 for i in range(n)]
    return [max(-1, min(1, v)) for v in vals]
def _ham_hex(a, b):
    return sum(bin(int(x, 16) ^ int(y, 16)).count("1") for x, y in zip(a, b))

# --- memsys_palace 3 -------------------------------------------------------
class MemoryPalace:
    """In-memory wing/hall/room; delta-etch sha skip + Markov/ham predict
    exact live formula score=0.65*markov+0.35*(1-drift/128)."""
    def __init__(self):
        self.rooms, self.etch_digests, self.transition_counts = [], {}, {}
        self._last_room_path, self.triples = None, []
    def _record_transition(self, room_path):
        if self._last_room_path and self._last_room_path != room_path:
            b = self.transition_counts.setdefault(self._last_room_path, {})
            b[room_path] = b.get(room_path, 0) + 1
            self.triples.append((self._last_room_path, "precedes", room_path))
        self._last_room_path = room_path
    def store(self, wing, hall, room, content, q_mark=1.0):
        hx = pack_i2s_hex(_text_trits(content))
        entry = {"protocol": PROTOCOL, "wing": wing, "hall": hall, "room": room,
                 "i2s_hex": hx, "q_mark": round(float(q_mark), 4), "content": content[:2000]}
        self.rooms.append(entry)
        rpath = f"{wing}/{hall}/{room}"
        self.etch_digests[rpath] = hashlib.sha256(content.encode()).hexdigest()
        self._record_transition(rpath)
        self.triples.append((f"{wing}/{hall}", "contains", room))
        return entry
    def delta_etch(self, wing, hall, room, content, q_mark=1.0):
        rpath = f"{wing}/{hall}/{room}"
        digest = hashlib.sha256(content.encode()).hexdigest()
        if self.etch_digests.get(rpath) == digest:
            self._record_transition(rpath)
            return {"protocol": PROTOCOL, "status": "skipped_unchanged",
                    "path": rpath, "sha256_16": digest[:16]}
        self.rooms = [r for r in self.rooms
                      if f"{r['wing']}/{r['hall']}/{r['room']}" != rpath]
        stored = self.store(wing, hall, room, content, q_mark=q_mark)
        return {"protocol": PROTOCOL, "status": "delta_etched", "path": rpath,
                "sha256_16": digest[:16], "i2s_hex": stored["i2s_hex"]}
    def predict_future_patterns(self, seed_path_or_query, horizon=3):
        by_path = {f"{r['wing']}/{r['hall']}/{r['room']}": r for r in self.rooms}
        if seed_path_or_query in by_path:
            anchor, anchor_hex = seed_path_or_query, by_path[seed_path_or_query]["i2s_hex"]
        elif by_path:
            q = pack_i2s_hex(_text_trits(seed_path_or_query))
            anchor = min(by_path, key=lambda p: _ham_hex(q, by_path[p]["i2s_hex"]))
            anchor_hex = by_path[anchor]["i2s_hex"]
        else:
            anchor, anchor_hex = "", pack_i2s_hex(_text_trits(seed_path_or_query))
        trans = self.transition_counts.get(anchor, {})
        total = float(sum(trans.values()) or 1.0)
        cands = []
        for path, room in by_path.items():
            if path == anchor: continue
            mp = trans.get(path, 0) / total
            drift = _ham_hex(anchor_hex, room["i2s_hex"])
            score = round(0.65 * mp + 0.35 * max(0.0, 1.0 - drift / 128.0), 6)
            cands.append({"predicted_path": path, "score": score,
                          "transition_prob": round(mp, 4), "bit_drift_distance": drift,
                          "i2s_prefix": room["i2s_hex"][:16]})
        cands.sort(key=lambda c: (-c["score"], c["bit_drift_distance"], c["predicted_path"]))
        h = max(1, int(horizon))
        return {"protocol": PROTOCOL, "anchor": anchor or seed_path_or_query,
                "horizon": h, "predictions": cands[:h]}

# --- osai/mce 5 -------------------------------------------------------------
_MOD_ALLOW = {"goldend.deferred", "goldend.omega", "goldend.junioragi", "goldend.blackbox"}
def _mod(name):
    """Allowlist module resolver; arbitrary import rejected (live: importlib)."""
    if name not in _MOD_ALLOW:
        return {"ok": False, "module": name, "reason": "not_allowlisted", "fetch": False}
    return {"ok": True, "module": name, "fetch": False}
def _quant_window(et_hhmm):
    try:
        h, m = (int(x) for x in str(et_hhmm).split(":"))
    except Exception:
        return False
    return (7, 5) <= (h, m) < (9, 5)
def evaluate_land_vs_sea(temp_c=50.0, et_hhmm="10:30", prev="0"*16):
    thermal_ok = float(temp_c) < 72.0
    quant = _quant_window(et_hhmm)
    cross = _ham_hex(pack_i2s_hex(_text_trits("land")), pack_i2s_hex(_text_trits("sea")))
    votes = [True, True, thermal_ok, True, True, not quant]
    pack = pack_i2s_hex([1, -1, 1 if thermal_ok else -1, -1 if quant else 1])
    note = f"mce land484 sea561 temp={temp_c} quant={quant} flagstaff={all(votes)}"
    return {"ok": all(votes), "flagstaff_and_pass": all(votes), "votes": votes,
            "land": dict(LAND), "sea": dict(SEA), "margin_ticks": SEA["capture_tick"] - LAND["capture_tick"],
            "cross_domain_ham_pq": cross, "temp_c": float(temp_c), "quant_window": quant,
            "i2s_hex": pack, "receipt": gaia_receipt(note, prev, pack)}
def t67_kinship_header_filter(hdr=None, degree=16, removal=1, payload=None):
    meta = dict(payload or {})
    leaked = sorted(k for k in meta if k.lower() in _FORBIDDEN_BODY)
    base = {"filter": "t67_kinship_header", "fetch": False, "body_included": False}
    if leaked: return {**base, "ok": False, "reason": f"body_payload_forbidden:{','.join(leaked)}"}
    if meta.get("fetch") or meta.get("download") or meta.get("docker_socket"):
        return {**base, "ok": False, "reason": "remote_fetch_or_socket_forbidden"}
    token = (hdr or "f" * 64).strip().lower()
    if len(token) != 64 or any(c not in "0123456789abcdef" for c in token):
        return {**base, "ok": False, "reason": "invalid_64hex_hdr"}
    if degree < 16:
        return {**base, "ok": False, "reason": "t13_t66_closed_require_t67_plus"}
    return {**base, "ok": True, "op": "sixteenth-cousins-once-removed",
            "degree": int(degree), "removal": int(removal), "hdr_prefix": token[:16]}
def goldend_bus_selftest(prev="0"*16):
    ev, hdr = evaluate_land_vs_sea(prev=prev), t67_kinship_header_filter()
    ok = bool(ev["flagstaff_and_pass"] and hdr["ok"])
    pack = pack_i2s_hex([1, 1, 1, -1])
    note = f"goldend bus selftest ok={ok} land484 sea561 header-only"
    return {"ok": ok, "land_vs_sea": ev, "t67": hdr, "i2s_hex": pack,
            "receipt": gaia_receipt(note, prev, pack)}
def run_tripack_land_vs_sea(temp_c=50.0, prev="0"*16):
    steps = [t67_kinship_header_filter(hdr="d" * 64), evaluate_land_vs_sea(temp_c=temp_c, prev=prev)]
    pack = pack_i2s_hex([1, -1, 0, 1])
    note = f"tripack land-vs-sea goldend temp={temp_c} deterministic baseline"
    return {"ok": all(s.get("ok") for s in steps), "steps": steps, "i2s_hex": pack,
            "receipt": gaia_receipt(note, prev, pack)}

# --- activepieces 4 ----------------------------------------------------------
def _flt_lvs(p):
    p = dict(p or {})
    if any(k.lower() in _FORBIDDEN_BODY for k in p):
        return {"ok": False, "reason": "body_payload_forbidden", "fetch": False}
    return {"ok": True, "frame_trits": junior_absmean(
        [float(p.get(k, 0.0)) for k in ("land", "sea", "temp_c", "ticks")])["trits"],
        "fetch": False, "body_included": False}
def _goldend_sim(p):
    ticks = max(1, min(3600, int((p or {}).get("ticks", 8))))
    trits = [1 if (i % 3) else -1 for i in range(min(ticks, 64))]
    return {"ok": True, "tier": "T0", "ticks": ticks, "i2s_hex": pack_i2s_hex(trits),
            "scale_knockback": round(1.0 / math.sqrt(ticks), 6)}
def _t67_hdr_act(p):
    p = dict(p or {})
    return t67_kinship_header_filter(hdr=str(p.get("hdr") or "e" * 64),
        degree=int(p.get("degree", 16)), removal=int(p.get("removal", 1)), payload=p)
def _lvs_mce_act(p):
    p = dict(p or {})
    r = evaluate_land_vs_sea(temp_c=float(p.get("temp_c", 50.0)),
                             et_hhmm=str(p.get("et_hhmm", "10:30")))
    return {"ok": r["flagstaff_and_pass"], "cross_ham_pq": r["cross_domain_ham_pq"],
            "close": r["receipt"]["close"]}
PIECES = {"piece:goldend-bus": {"filter_land_sea_frame": _flt_lvs,
          "goldend_sim_step": _goldend_sim, "t67_kinship_hdr": _t67_hdr_act,
          "evaluate_land_vs_sea_mce": _lvs_mce_act}}

# --- temporal 7 ---------------------------------------------------------------
def build_mce_land_vs_sea_goldend_steps(temp_c_override=None, prev="0"*16):
    temp = 50.0 if temp_c_override is None else float(temp_c_override)
    def _t67_hdr(_ctx):
        r = t67_kinship_header_filter(hdr="d" * 64)
        return {"ok": r["ok"], "op": r["op"], "fetch": False, "body_included": False}
    def _temp_duty(_ctx):
        state = "THERMAL_GUARD" if temp >= 72 else "NOMINAL"
        return {"ok": temp < 84, "governor_state": state,
                "max_workers": 1 if temp >= 72 else 4}
    def _land_goldend(_ctx):
        pack = pack_i2s_hex(_text_trits("temporal durable goldend 60hz land step")[:16])
        note = "temporal land goldend hephaestus ticks=10 elev=true"
        r = gaia_receipt(note, prev, pack)
        return {"ok": True, "i2s_hex": pack, "close": r["close"]}
    def _sea_poseidon(_ctx):
        pack = pack_i2s_hex([1 if math.sin((i + 2) * 1.6180339887) > 0 else -1
                             for i in range(32)])
        return {"ok": True, "arc_key_16": hashlib.sha256(pack.encode()).hexdigest()[:16],
                "i2s_hex": pack}
    def _mce_arbitrate(_ctx):
        r = evaluate_land_vs_sea(temp_c=temp, prev=prev)
        return {"ok": r["flagstaff_and_pass"], "cross_ham_pq": r["cross_domain_ham_pq"],
                "close": r["receipt"]["close"]}
    def _goldend_seal(ctx):
        keys = sorted((ctx or {}).get("results", {}))
        pack = pack_i2s_hex(_text_trits(",".join(keys))[:16]) if keys else "24"
        note = f"temporal goldend seal steps={len(keys)} chain in-memory"
        r = gaia_receipt(note, prev, pack)
        return {"ok": True, "tip": r["close"], "steps_sealed": keys}
    return [
        {"name": "t67_kinship_hdr_filter", "fn": _t67_hdr, "compensate": None},
        {"name": "thermal_temp_duty_filter", "fn": _temp_duty, "compensate": None},
        {"name": "land_goldend_hephaestus", "fn": _land_goldend,
         "compensate": lambda _c: {"rolled_back": "land_goldend_hephaestus"}},
        {"name": "sea_poseidon_stellations", "fn": _sea_poseidon,
         "compensate": lambda _c: {"quarantined": "sea_poseidon_cavity"}},
        {"name": "mce_land_vs_sea_arbitration", "fn": _mce_arbitrate, "compensate": None},
        {"name": "goldend_osai_close_seal", "fn": _goldend_seal, "compensate": None},
    ]
def run_temporal_steps(temp_c_override=None, prev="0"*16):
    results, chain = {}, prev
    for step in build_mce_land_vs_sea_goldend_steps(temp_c_override, prev):
        out = step["fn"]({"results": results})
        results[step["name"]] = out
        chain = hashlib.sha256(f"{chain}:{step['name']}:{out.get('ok')}".encode()).hexdigest()[:16]
    return {"ok": all(v.get("ok") for v in results.values()), "results": results, "tip": chain}

def inference(generator=None, prev="0"*16):
    palace = MemoryPalace()
    palace.store("os", "kernel", "runtimes", "flagstaff six planes")
    palace.store("media", "landsea", "touring", "juniorland touring capture 484")
    skip = palace.delta_etch("os", "kernel", "runtimes", "flagstaff six planes")
    pred = palace.predict_future_patterns("os/kernel/runtimes", horizon=3)
    bus, temporal = goldend_bus_selftest(prev), run_temporal_steps(prev=prev)
    pieces = {k: fn({})["ok"] for k, fn in PIECES["piece:goldend-bus"].items()}
    accepted, trits = True, [1, 1, 0, -1]
    if generator is not None:
        if not callable(generator): raise ValueError("generator must be local callable")
        trits = quantize_generator_output(generator({"protocol": DEFERRED_PROTOCOL}), n=4)["trits"]
        accepted = trits[3] != 1  # chain/fetch trit locked
    pack = pack_i2s_hex(trits)
    note = f"deferred19 parity palace skip={skip['status']} bus={bus['ok']} temporal={temporal['ok']}"
    return {"deferred_total": 19, "palace_skip": skip, "predictions": pred["predictions"],
            "bus_ok": bus["ok"], "temporal_ok": temporal["ok"], "temporal_tip": temporal["tip"],
            "pieces_ok": pieces, "accepted": accepted, "trits": trits, "i2s_hex": pack,
            "receipt": gaia_receipt(note, prev, pack)}
