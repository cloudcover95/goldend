# SPDX-License-Identifier: MIT
"""JuniorClimbs internalized: navmesh geo + sphere look-lock + ternary
embed. Parity: backend/navmesh_engine.py haversine r=3958.8mi, bearing,
compass16, goto rounding; backend/sphere_engine.py wrap360/angular_delta/
look_lock fov28 score=1-delta/fov+0.05*max(0,sim); bitnet_field_core
ternary_embed FNV dim32 + cosine_ternary, grade/condition/access labels.
Offline, model-agnostic generator proposes hotspot trits, legal-gated."""
from __future__ import annotations
import math
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output

EMBED_DIM = 32
CONDITION_LABELS = ["unknown", "dry", "seeping", "icy", "wind", "hot", "restriction"]
ACCESS_LABELS = ["unknown", "open", "caution", "private", "closed"]
GRADE_BINS = ["VB-V1", "V2-V4", "V5-V7", "V8-V10", "V11+", "5.easy", "5.10-5.11", "5.12+"]
CLIMBS_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                   "flags": dict(FLAGS), "slot": 9, "plane": "notes", "offline": True,
                   "generator": "callable(context)->floats|trits, model_pull=false"}

def haversine_mi(lat1, lon1, lat2, lon2):
    r = 3958.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(min(1.0, a)))

def bearing_deg(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    x = math.sin(dl) * math.cos(p2)
    y = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(x, y)) + 360.0) % 360.0

def compass(brng):
    dirs = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
            "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
    return dirs[int((brng + 11.25) // 22.5) % 16]

def goto(from_lat, from_lon, to_lat, to_lon):
    dist = haversine_mi(from_lat, from_lon, to_lat, to_lon)
    brng = bearing_deg(from_lat, from_lon, to_lat, to_lon)
    return {"distance_mi": round(dist, 3), "distance_ft": round(dist * 5280.0, 1),
            "bearing_deg": round(brng, 1), "compass": compass(brng),
            "from": [from_lat, from_lon], "to": [to_lat, to_lon], "offline": True}

def _fnv(text):
    h = 2166136261
    for ch in text.encode("utf-8"):
        h ^= ch
        h = (h * 16777619) & 0xFFFFFFFF
    return h

def ternary_embed(text, dim=EMBED_DIM):
    t = (text or "").lower()
    vec = [0] * dim
    if not t:
        return vec
    tokens = t.replace("/", " ").replace(",", " ").split()
    for i, tok in enumerate(tokens):
        h = _fnv(tok)
        idx = h % dim
        sign = -1 if (h >> 8) & 1 else 1
        if (h >> 3) & 7 == 0:
            vec[idx] = 0
        else:
            v = vec[idx] + sign
            vec[idx] = 1 if v > 0 else (-1 if v < 0 else 0)
        idx2 = (h // dim) % dim
        vec[idx2] = 1 if ((h >> 1) + i) & 1 else -1
    return vec

def cosine_ternary(a, b):
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = sum(x * x for x in a) ** 0.5
    nb = sum(y * y for y in b) ** 0.5
    return 0.0 if na == 0 or nb == 0 else dot / (na * nb)

def wrap360(deg):
    return deg % 360.0

def angular_delta(a, b):
    d = abs(wrap360(a) - wrap360(b)) % 360.0
    return min(d, 360.0 - d)

def look_lock(heading_deg, hotspots, fov_deg=28.0):
    heading = wrap360(heading_deg)
    head_emb = ternary_embed(f"heading {int(heading)} {compass(heading)}")
    ranked = []
    for hs in hotspots:
        delta = angular_delta(heading, float(hs.get("yaw_deg") or 0.0))
        sim = cosine_ternary(head_emb, ternary_embed(str(hs.get("name") or "")))
        score = max(0.0, 1.0 - delta / max(fov_deg, 1.0)) + 0.05 * max(0.0, sim)
        ranked.append({**hs, "delta_deg": round(delta, 1), "lock_score": round(score, 3)})
    ranked.sort(key=lambda r: r["delta_deg"])
    locked = ranked[0] if ranked and ranked[0]["delta_deg"] <= fov_deg else None
    return {"heading_deg": round(heading, 1), "compass": compass(heading),
            "locked": locked, "nearby": ranked[:6],
            "mode": "ar-lock" if locked else "scan", "bitnet": "ternary-heading-lock"}

def inference(heading_deg=0.0, hotspots=None, prev="0" * 16):
    hs = hotspots if hotspots is not None else [{"name": "dry arete", "yaw_deg": 10.0},
                                                {"name": "icy slab", "yaw_deg": 90.0}]
    lock = look_lock(heading_deg, hs)
    emb = ternary_embed(lock["locked"]["name"] if lock["locked"] else "scan")
    pack = pack_i2s_hex(emb)
    note = f"climbs heading={lock['heading_deg']} mode={lock['mode']} locked={bool(lock['locked'])} offline=true"
    return {"lock": lock, "embed_i2s_hex": pack, "receipt": gaia_receipt(note, prev, pack)}

def generate_route(generator, heading_deg=0.0, prev="0" * 16):
    """Any local generator -> 4 trits (yaw step, grade bin, access, condition);
    legal gate: access trit -1 (private/closed) rejected, never repaired."""
    if not callable(generator): raise ValueError("generator must be a local callable")
    q = quantize_generator_output(
        generator({"heading_deg": heading_deg, "protocol": CLIMBS_PROTOCOL}), n=4)
    t = q["trits"]
    legal = t[2] != -1
    note = f"climbs generate trits={t} legal={legal} model_pull=false"
    return {"accepted": legal, "trits": t, "i2s_hex": q["i2s_hex"],
            "grade_bin": GRADE_BINS[sum(t) % len(GRADE_BINS)],
            "receipt": gaia_receipt(note, prev, q["i2s_hex"])}
