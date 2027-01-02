# SPDX-License-Identifier: MIT
"""switch — software switches as event horizons, phase as metadata.

Arrays substrate. A switch is not a bool: it is a trit
{-1 off/passed, 0 held, +1 on/etched} read against a horizon
threshold with a margin band, exactly the gate-320 shape.
Classes (horizon249 vocabulary, analogue labelled):
  singularity_abstain  absent / no present plane
  inside_horizon       score below horizon - band
  horizon_tie_held     score at horizon, or margin0 tie
  photon_sphere        etched inside the margin band
  accretion            etched, margin clear, vote incomplete
  escaped              etched, vote complete
Phase is a derived (vel, acc) quadrant in meta only; decide
never reads meta, stripping meta cannot change a decision.
Sealed switches (train/mint/socket/fetch/model_pull/
ue5_launch/ml_kem/parquet/JUNIOR_SVD) never flip here.
Unsealed flips need a proof receipt; nothing flips silently.
Pure integer, stdlib, no I/O. JUNIOR_SVD=0, train=false.
"""
from __future__ import annotations
import hashlib, json, re

SCHEMA = "switch-horizon/1"
PLANES = ("os", "vault", "notes", "media", "cad", "stock")
GATE = -320
FLAGS = {"mint": False, "socket": False, "fetch": False,
         "model_pull": False, "ue5_launch": False,
         "ml_kem": False, "parquet": False, "train": False}
JUNIOR_SVD = 0
SEALED = frozenset(list(FLAGS) + ["junior_svd", "bind_0000",
                                  "docker_sock"])
CLASSES = ("singularity_abstain", "inside_horizon",
           "horizon_tie_held", "photon_sphere", "accretion",
           "escaped")
# Measured 2027-01-02: goldend 152 py, 12 with zero switch
# tokens (FLAGS/enable/toggle/switch/pin/gate/sealed/train/
# fetch/socket/mint/model_pull/ue5_launch/ml_kem/JUNIOR_SVD/
# present_mask/vote_mask). 7 are package __init__; the 5
# substantive modules below inherit switches only via core.
NO_SWITCH = ("stonefield", "koirig", "rope_rotary121",
             "gamma_scale121", "__init__")
NO_SWITCH_INITS = ("harness", "converters", "pipelines",
                   "packers", "filters", "temporals", "actives")
CENSUS = {"goldend_py": 152, "no_switch_token": 12,
          "substantive": 4, "package_init": 8}
ROADMAP = (
 ("switch_registry", "every module slot/plane/present_mask + switch descriptor or explicit none"),
 ("horizon_class", "classify parity vs horizon249 classes, abstentions in denominator"),
 ("phase_meta", "derived quadrant in meta only, strip-meta decision invariant"),
 ("sealed_refusal", "sealed names refuse flip in code, not docs"),
 ("proof_flip", "unsealed flip only with proof receipt + prev_close chain"),
 ("no_switch_wire", "stonefield/koirig/rope_rotary121/gamma_scale121 inherit core FLAGS explicitly"),
 ("mcp_readonly", "descriptors + pure dispatch, descriptor is not a server"),
 ("ui_surface", "switch board read-only, weights_absent/train=false labelled, never stale-as-live"),
 ("c11_emit", "0 FP opcodes proof gate, not claimed"),
 ("bench_gate", "custody clean + template_copy beaten before any promotion claim"),
)
_NAME = re.compile(r"^[a-z][a-z0-9_]{0,63}$")
_PERSONAL = frozenset({"email", "address", "phone",
                       "places", "coords", "personal"})

def _int(v, what):
    if type(v) is bool or type(v) is not int:
        raise ValueError(what + " must be int")
    return v

def _clean(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in _PERSONAL:
                raise ValueError("personal key refused: " + str(k))
            if k == "mce":
                raise ValueError("bare mce refused")
            if k in ("sealed", "present", "vote_complete",
                     "cloud_word", "read_only", "spawn",
                     "fetch", "socket") and type(v) is bool:
                continue
            _clean(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _clean(v)
    elif type(obj) is float or type(obj) is bool:
        raise ValueError("float/bool refused")

def switch(name, slot, plane, default_trit=0, horizon=GATE,
           band=40):
    """Validated switch descriptor. slot None = probe-only."""
    if not isinstance(name, str) or not _NAME.match(name):
        raise ValueError("bad switch name")
    if slot is not None:
        _int(slot, "slot")
        if not 1 <= slot <= 28:
            raise ValueError("slot out of registry 28")
    if plane not in PLANES:
        raise ValueError("bad plane")
    _int(default_trit, "default_trit")
    if default_trit not in (-1, 0, 1):
        raise ValueError("default_trit must be trit")
    _int(horizon, "horizon"); _int(band, "band")
    if band < 0:
        raise ValueError("band negative")
    return {"name": name, "slot": slot, "plane": plane,
            "default_trit": default_trit, "horizon": horizon,
            "band": band, "sealed": name in SEALED,
            "schema": SCHEMA}

def phase_meta(vel_milli, acc_milli):
    """Derived quadrant label. Metadata only, never read by decide."""
    _int(vel_milli, "vel"); _int(acc_milli, "acc")
    if vel_milli == 0 and acc_milli == 0:
        return "unphased"
    if vel_milli == 0:
        return "ghost"
    if vel_milli > 0:
        return "thrust_up" if acc_milli >= 0 else "drift_up"
    return "thrust_down" if acc_milli <= 0 else "drift_down"

def classify(sw, score, present=True, vote_complete=False,
             margin=None):
    """Horizon class + trit decision for one switch reading."""
    _clean(sw)
    if type(present) is not bool or type(vote_complete) is not bool:
        raise ValueError("present/vote_complete must be bool boundary")
    if not present or score is None:
        return {"class": "singularity_abstain", "trit": 0,
                "decision": "held", "name": sw["name"]}
    _int(score, "score")
    if margin is not None:
        _int(margin, "margin")
    h, band = sw["horizon"], sw["band"]
    if score == h or margin == 0:
        cls, trit, dec = "horizon_tie_held", 0, "photon"
    elif score < h:
        cls, trit, dec = "inside_horizon", -1, "passed"
    elif score <= h + band:
        cls, trit, dec = "photon_sphere", 1, "etched"
    elif not vote_complete:
        cls, trit, dec = "accretion", 1, "etched"
    else:
        cls, trit, dec = "escaped", 1, "etched"
    return {"class": cls, "trit": trit, "decision": dec,
            "name": sw["name"], "score": score, "horizon": h,
            "margin_to_horizon": score - h}

def decide(packet):
    """Packet: switch, score, present, vote_complete, margin, meta.
    Meta (phase included) is carried, never read."""
    _clean({k: v for k, v in packet.items() if k != "meta"})
    meta = packet.get("meta") or {}
    _clean(meta)
    out = classify(packet["switch"], packet.get("score"),
                   packet.get("present", True),
                   packet.get("vote_complete", False),
                   packet.get("margin"))
    out["meta"] = dict(meta)
    out["flags"] = dict(FLAGS)
    out["junior_svd"] = JUNIOR_SVD
    return out

def flip_check(sw, to_trit, proof_close=None, cloud_word=False):
    """Read-only: would this flip be allowed? Never flips."""
    _clean(sw); _int(to_trit, "to_trit")
    if to_trit not in (-1, 0, 1):
        raise ValueError("to_trit must be trit")
    if sw["name"] in SEALED or sw.get("sealed"):
        return {"allowed": False, "reason": "sealed",
                "name": sw["name"]}
    if not proof_close or not re.match(r"^[0-9a-f]{16,64}$",
                                       str(proof_close)):
        return {"allowed": False, "reason": "proof_receipt_required",
                "name": sw["name"]}
    if not cloud_word:
        return {"allowed": False, "reason": "cloud_word_required",
                "name": sw["name"]}
    return {"allowed": True, "reason": "proof+cloud_word",
            "name": sw["name"], "to_trit": to_trit}

def receipt(rows, prev_close=None):
    _clean(rows)
    body = {"schema": SCHEMA, "rows": rows,
            "prev_close": prev_close, "flags": FLAGS,
            "junior_svd": JUNIOR_SVD}
    canon = json.dumps(body, sort_keys=True,
                       separators=(",", ":")).encode()
    close = hashlib.sha256(canon).hexdigest()
    return {"close_256": close, "close": close[:16],
            "prev_close": prev_close, "n": len(rows)}

def roadmap():
    return {"schema": SCHEMA, "done": 0,
            "items": [{"id": i, "proof": p, "done": False}
                      for i, p in ROADMAP],
            "census": dict(CENSUS), "no_switch": list(NO_SWITCH),
            "no_switch_inits": list(NO_SWITCH_INITS),
            "flags": dict(FLAGS), "junior_svd": JUNIOR_SVD,
            "registry": "28/22", "goldend_slot": 28}

def descriptors():
    return [{"name": "switch." + n, "read_only": True,
             "transport": ["stdio", "loopback"],
             "spawn": False, "fetch": False, "socket": False}
            for n in ("roadmap", "classify", "decide",
                      "flip_check")]

def dispatch(name, args):
    _clean(args)
    if name == "switch.roadmap":
        return roadmap()
    if name == "switch.classify":
        return classify(args["switch"], args.get("score"),
                        args.get("present", True),
                        args.get("vote_complete", False),
                        args.get("margin"))
    if name == "switch.decide":
        return decide(args)
    if name == "switch.flip_check":
        return flip_check(args["switch"], args["to_trit"],
                          args.get("proof_close"),
                          args.get("cloud_word", False))
    raise ValueError("unknown tool " + str(name))

def bench(n=400, seed=263):
    """Synthetic labelled. Counts sum to n, abstentions in it."""
    _int(n, "n"); _int(seed, "seed")
    sw = switch("bench_gate", 28, "os")
    counts = {c: 0 for c in CLASSES}
    rows = []
    x = seed
    for i in range(n):
        x = (1103515245 * x + 12345) % 2147483648
        score = (x % 1401) - 700
        present = (i % 17) != 0
        vote = (x % 3) == 0
        r = classify(sw, score, present, vote)
        counts[r["class"]] += 1
        rows.append([r["class"], r["trit"]])
    rec = receipt(rows)
    return {"n": n, "counts": counts, "close": rec["close"],
            "close_256": rec["close_256"], "synthetic": True,
            "flags": dict(FLAGS)}

if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
