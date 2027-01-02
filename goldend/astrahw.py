"""Stage317 JuniorAstra hardware layer.

Constellation filter (stage315/316) layered across the hardware
stack: M4, Windows workstation, Pi5, Zero 2 W, Pico, ESP32, Teensy,
Tobii, GL.iNet, Starlink, Victron, Elegoo. Every tier is a
descriptor only: hardware_present=false, wired=false, actuate=false,
no device opened, no watts measured (45W envelope is a bound label,
watts=false). Stars are dim64 integer-milli rows with present_mask;
filter gate-320 margin, tie photon-held; phase/species derived
metadata decide never reads. Staged for git, no commit: goldend core
best fit, JuniorHome rails integrate descriptor candidate.
"""
import hashlib, json

DIM = 64
GATE = -320
PLANES = 6
PLANE_CANDIDATE = "narwhal"
REGISTRY = {"slots": 28, "pin_live": 22}
CONFIG = "configv00"
ENVELOPE_WATTS_MILLI = 45000
HEADS = {"JuniorHome": "dfef9879", "goldend": "f43f5bc9",
         "JuniorMemSys": "d2e154f8", "BitNet-mlx": "952ce530",
         "JuniorDrive": "202d5d49", "JuniorAGI": "c7ce60fc",
         "web3node": "f2a10ea0"}
# tier: (class, max_stars, cells_budget, bound_watts_milli label)
HARDWARE = {
    "m4": ("compute", 4096, 262144, 45000),
    "windows": ("compute", 4096, 262144, 45000),
    "pi5": ("compute", 1024, 65536, 15000),
    "zero2w": ("compute", 256, 16384, 5000),
    "pico": ("mcu_hid", 16, 1024, 1000),
    "esp32": ("mcu_radio", 32, 2048, 2000),
    "teensy": ("mcu_hid", 32, 2048, 1000),
    "tobii": ("sensor", 64, 4096, 2500),
    "glinet": ("network", 64, 4096, 5000),
    "starlink": ("network", 64, 4096, 45000),
    "victron": ("power", 16, 1024, 45000),
    "elegoo": ("fab", 16, 1024, 45000),
}
OPS = ("tier", "filter", "anchor", "stage", "status", "note")
REFUSED = ("train", "fetch", "generate", "private_read", "private_copy",
           "registry_flip", "plane_flip", "mint", "socket", "model_pull",
           "ue5_launch", "ml_kem", "actuate", "wired", "device_open",
           "flash", "git_commit", "delete", "server_start")
SEALED = {k: False for k in ("mint", "socket", "fetch", "model_pull",
          "ue5_launch", "ml_kem", "train", "actuate", "wired",
          "hardware_present")}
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


def score(a, b):
    """Mask scorer 11A-29O-9Z over jointly present cells, gate-320."""
    dot = ham = 0
    for x, y in zip(a, b):
        if x == 0 or y == 0:
            continue
        if x == y:
            dot += 1
        else:
            ham += 1
    key = 11 * dot - 9 * ham
    margin = key - GATE
    state = "etched" if margin > 0 else "photon" if margin == 0 else "held"
    return {"key": key, "margin": margin, "state": state,
            "agree": dot, "disagree": ham}


def tier(name):
    if name not in HARDWARE:
        return _deny(f"tier/{name}", "unknown_tier")
    cls, max_stars, cells, bound = HARDWARE[name]
    return {"ok": True, "tier": name, "class": cls,
            "max_stars": max_stars, "cells_budget": cells,
            "bound_watts_milli": bound,
            "envelope_watts_milli": ENVELOPE_WATTS_MILLI,
            "within_envelope": bound <= ENVELOPE_WATTS_MILLI,
            "hardware_present": False, "wired": False,
            "actuate": False, "watts_measured": False}


def filter_tier(name, rows, ref):
    """Constellation filter bounded per tier; over-budget stars held
    in denominator, deny-logged, never silently dropped."""
    t = tier(name)
    if not t.get("ok"):
        return t
    bad = _check_row(ref, "ref")
    if bad:
        return bad
    ref_trits = junior_absmean(ref)["trits"]
    etched = photon = held = edges = 0
    kept = []
    for i, row in enumerate(rows):
        if i >= t["max_stars"] or (i + 1) * DIM > t["cells_budget"]:
            held += 1
            _deny(f"tier/{name}/star/{i}", "tier_budget_held")
            continue
        bad = _check_row(row, f"star/{i}")
        if bad:
            held += 1
            continue
        s = score(junior_absmean(row)["trits"], ref_trits)
        if s["state"] == "etched":
            etched += 1
            kept.append(i)
        elif s["state"] == "photon":
            photon += 1
        else:
            held += 1
    edges = len(kept) * (len(kept) - 1) // 2
    return {"ok": True, "tier": name, "etched": etched,
            "photon": photon, "held": held,
            "denominator": len(rows), "edges": edges,
            "hardware_present": False, "watts_measured": False}


def anchor(row):
    """Narwhal anchor: single present max-magnitude cell, tie lowest."""
    bad = _check_row(row)
    if bad:
        return bad
    best = max((abs(v), -i) for i, v in enumerate(row) if v is not None)
    idx = -best[1]
    return {"ok": True, "anchor": idx, "sign": 1 if row[idx] > 0 else -1,
            "cells_read_recall": 1, "cells_read_rescan": DIM}


def stage_plan():
    """Git staging inventory, no commit. Goldend core best fit;
    JuniorHome rails integrate descriptor, no new mouthy file."""
    return {"ok": True, "commit": False,
            "order": [
                {"repo": "goldend", "head": HEADS["goldend"],
                 "files": ["src/goldend/astrahw.py",
                           "docs/ASTRAHW.md",
                           "tests/test_astrahw.py"],
                 "fit": "core constellation hardware layer"},
                {"repo": "JuniorHome", "head": HEADS["JuniorHome"],
                 "files": ["ports/rails/rails.py (integrate)",
                           "ports/rails/RAILS.md (section)"],
                 "fit": "rails descriptor only"}],
            "collisions": "none known local astrahw; verify at commit",
            "config": CONFIG, "registry": REGISTRY,
            "planes": PLANES, "plane_candidate": PLANE_CANDIDATE}


def status():
    return {"ok": True, "registry": REGISTRY, "planes": PLANES,
            "plane_candidate": PLANE_CANDIDATE, "config": CONFIG,
            "heads": HEADS, "tiers": sorted(HARDWARE),
            "weights_absent": True, "train": False, "sealed": SEALED,
            "hardware_present": False, "wired": False,
            "actuate": False, "watts_measured": False,
            "envelope_watts_milli": ENVELOPE_WATTS_MILLI,
            "silent_deny": False, "deny_logged": len(DENY_LOG)}


def _synth(i):
    return [None if (i + j) % 13 == 0 else ((i * 37 + j * 17) % 2001) - 1000
            for j in range(DIM)]


def bench(n=400):
    DENY_LOG.clear()
    ref = _synth(0)
    rows = [_synth(i) for i in range(n)]
    names = sorted(HARDWARE)
    per = {}
    etched = photon = held = edges = 0
    for k, name in enumerate(names):
        chunk = rows[k::len(names)]
        r = filter_tier(name, chunk, ref)
        per[name] = {x: r[x] for x in ("etched", "photon", "held",
                                       "denominator", "edges")}
        etched += r["etched"]; photon += r["photon"]
        held += r["held"]; edges += r["edges"]
    out = {"n": n, "tiers": len(names), "etched": etched,
           "photon": photon, "held": held, "denominator": n,
           "edges": edges, "per_tier": per,
           "deny_logged": len(DENY_LOG), "silent_deny": 0,
           "hardware_present": False, "watts_measured": False,
           "synthetic": True}
    out["close"] = hashlib.sha256(json.dumps(
        out, sort_keys=True).encode()).hexdigest()[:16]
    return out


def script(steps):
    if not isinstance(steps, (list, tuple)) or len(steps) > 64:
        return _deny("script", "steps_bounded_64")
    for st in steps:
        op = st.get("op") if isinstance(st, dict) else None
        if op in REFUSED:
            return _deny(f"script/{op}", "refused_op")
        if op not in OPS:
            return _deny(f"script/{op}", "unknown_op")
    receipts = []
    prev = "0" * 16
    for st in steps:
        op = st["op"]
        if op == "tier":
            r = tier(st.get("tier", ""))
        elif op == "filter":
            r = filter_tier(st.get("tier", ""), st.get("rows", []),
                            st.get("ref", _synth(0)))
        elif op == "anchor":
            r = anchor(st.get("row", _synth(1)))
        elif op == "stage":
            r = stage_plan()
        elif op == "status":
            r = status()
        else:
            r = {"ok": True, "note": str(st.get("note", ""))[:120]}
        body = json.dumps(r, sort_keys=True, default=str)
        prev = hashlib.sha256((prev + body).encode()).hexdigest()[:16]
        receipts.append({"op": op, "ok": bool(r.get("ok")),
                         "close": prev, "result": r})
    return {"ok": True, "receipts": receipts, "close": prev,
            "denominator": len(steps), "silent_deny": False}


if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
