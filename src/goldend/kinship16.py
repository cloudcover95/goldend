# SPDX-License-Identifier: MIT
"""16 kinship: variants+filters codified from web3node blackbox inference
math across JuniorLLM surfaces, in goldend.

Design: 16 variants = 2^4 kinship axes, each axis a named relation bit
inherited from an existing surface (no new math invented):
  b0 polarity  web3node polarity_mesh_project sign (event-horizon fold)
  b1 horizon   web3node quantum_mark horizon gate (q>=branch thr or |z|>=2)
  b2 phase     web3node entropy_phase 8-phase parity (even/odd phase idx)
  b3 route     blackbox route: hadamard_cascade vs bitwise_sparse_route
Kin degree between variants = Hamming distance of axis bits (0=self,
1=sibling, 2=cousin, 3=distant, 4=antipode). Filters per variant, all
trit/integer, no SVD, multiplier-free scoring:
  F1 junior_absmean (Winsor-P95) quantization of transformed values
  F2 integer scorer key 11*dot-9*ham vs seed centroid, gate >=-320 (dim64)
  F3 q_mark/horizon (web3node), F4 entropy-phase parity (web3node)
  F5 kinship ham to sibling variants (blackbox trit_tda ham discipline)
Transform: stellation-style fib-stride permutation + polarity sign, then
blackbox route. JuniorLLM surface: text -> trigram-FNV trit embed dim64
(scorer-compatible), run all 16, kinship poll tally (non-binding, as
kernel/kinship + kinship_poll: pin=sha256[:16], custodial/binding false),
TOP3 by key, trit-majority fold sign(a+b-c). Generator model-agnostic,
legal-gated rejected-not-repaired (non-finite -> rejected). Loopback,
flags false, rate 0.05, chain/mint/socket/model_pull false.
"""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, junior_absmean, pack_i2s_hex, gaia_receipt
from .web3node import quantum_mark, entropy_phase, sovereign_state, polarity_mesh_project
from .blackbox import hadamard_cascade, bitwise_sparse_route

AXES = ("polarity", "horizon", "phase", "route")
FIB = (1, 2, 3, 5, 8, 13, 21, 34)
GATE_KEY = -320  # dim64 integer scorer gate, exact form 11*dot-9*ham
KIN = {0: "self", 1: "sibling", 2: "cousin", 3: "distant", 4: "antipode"}
KINSHIP16_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
    "flags": dict(FLAGS), "variants": 16, "axes": list(AXES),
    "custodial": False, "binding": False, "chain": False,
    "generator": "callable(context)->floats|trits, model_pull=false"}

def variant_axes(idx):
    if not 0 <= int(idx) < 16: raise ValueError("variant 0..15")
    return {AXES[b]: (int(idx) >> b) & 1 for b in range(4)}

def kin_degree(a, b):
    d = bin(int(a) ^ int(b)).count("1")
    return {"degree": d, "relation": KIN[d]}

def kinship_pin(name, relation="peer"):
    """kernel/kinship pin form: sha256(domain|name|relation)[:16]."""
    return hashlib.sha256(f"kinship16|{name}|{relation}".encode()).hexdigest()[:16]

def embed_text(text, dim=64):
    """JuniorLLM/scorer surface: trigram FNV-1a -> signed counts -> absmean."""
    t = " " + str(text).lower() + " "
    acc = [0.0] * dim
    for i in range(len(t) - 2):
        h = 2166136261
        for ch in t[i:i+3]:
            h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
        acc[h % dim] += 1.0 if (h >> 8) & 1 else -1.0
    return acc

def _transform(values, idx):
    ax = variant_axes(idx); n = len(values)
    stride = FIB[idx % 8]
    v = [float(values[(i * stride) % n]) for i in range(n)]  # stellation stride
    if ax["polarity"]: v = [-x for x in v]                  # web3node polarity
    if ax["route"]:  # blackbox sparse: trit-route gate sign, magnitude kept
        w = junior_absmean(v)["trits"]
        gate = bitwise_sparse_route(v, [w])[0] if any(w) else 0.0
        s = 1.0 if gate > 0 else -1.0 if gate < 0 else 0.0
        v = [s * abs(x) for x in v]
    else:
        v = hadamard_cascade(v)                              # blackbox WHT
    return v

def _dot_ham(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    ham = sum(1 for x, y in zip(a, b) if x != y)
    return dot, ham

def run_variant(values, idx, centroid_trits=None, prices=None):
    """One kinship variant: transform -> F1 absmean -> F2 scorer -> F3/F4."""
    vals = [float(x) for x in values]
    if not vals or any(not math.isfinite(x) for x in vals):
        return {"variant": int(idx), "accepted": False,
                "reason": "non-finite/empty rejected-not-repaired"}
    ax = variant_axes(idx)
    q = junior_absmean(_transform(vals, idx))
    trits = q["trits"]
    cent = centroid_trits or junior_absmean(vals)["trits"]
    dot, ham = _dot_ham(trits, cent)
    key = 11 * dot - 9 * ham
    # F3/F4 from web3node state when a price series is supplied, else from
    # value-series z/vol proxies (labelled); horizon/phase axes gate signal.
    if prices and len(prices) >= 4:
        st = sovereign_state(prices)
        z, qm, phase_idx = st["z"], st["q"], st["phase_idx"]
    else:
        mu = sum(vals) / len(vals)
        sd = math.sqrt(sum((x - mu) ** 2 for x in vals) / len(vals)) or 1e-12
        z = (vals[-1] - mu) / sd
        qm = quantum_mark(z, 1.0 + abs(z) * 0.1, 1.0)
        vel = [vals[i] - vals[i-1] for i in range(1, len(vals))] or [0.0]
        _, _, phase_idx = entropy_phase(vals, vel, sum(vel)/len(vel), 0.0)
    horizon = bool(qm["horizon"] or abs(z) >= 2.0)
    phase_ok = (phase_idx % 2) == ax["phase"]
    vote = (1 if sum(trits) > 0 else -1 if sum(trits) < 0 else 0)
    if ax["horizon"] and not horizon: vote = 0       # horizon-gated kin
    if ax["phase"] and phase_idx % 2: vote = -vote   # phase-shifted kin
    return {"variant": int(idx), "axes": ax, "accepted": True,
            "pin": kinship_pin(f"variant{idx}", KIN[bin(idx).count("1")]),
            "trits": trits, "i2s_hex": q["i2s_hex"], "energy": q["energy"],
            "dot": dot, "ham_centroid": ham, "key": key,
            "gate_pass": key >= GATE_KEY, "z": round(z, 6),
            "q_mark": qm["q_mark"], "horizon": horizon,
            "phase_idx": phase_idx, "phase_ok": phase_ok, "vote": vote}

def kinship16(values, prices=None, prev="0" * 16):
    """All 16 variants + F5 sibling ham + poll tally + TOP3 majority fold."""
    vals = [float(x) for x in values]
    if not vals or any(not math.isfinite(x) for x in vals):
        note = "kinship16 rejected non-finite input legal-gated"
        return {"accepted": False, "variants": [], "receipt": gaia_receipt(note, prev, "")}
    cent = junior_absmean(vals)["trits"]
    vs = [run_variant(vals, i, cent, prices) for i in range(16)]
    sib_ham = {}
    for v in vs:  # F5: mean ham to degree-1 siblings
        sibs = [u for u in vs if kin_degree(v["variant"], u["variant"])["degree"] == 1]
        v["sibling_ham_mean"] = round(
            sum(_dot_ham(v["trits"], s["trits"])[1] for s in sibs) / len(sibs), 4)
    tally = {str(t): sum(1 for v in vs if v["vote"] == t) for t in (-1, 0, 1)}
    top3 = sorted(vs, key=lambda v: (-v["key"], v["variant"]))[:3]
    fold = [ (lambda s: 1 if s > 0 else -1 if s < 0 else 0)(
        top3[0]["trits"][i] + top3[1]["trits"][i] - top3[2]["trits"][i])
        for i in range(len(vals)) ]
    poll_vote = max((-1, 0, 1), key=lambda t: (tally[str(t)], -abs(t)))
    pack = pack_i2s_hex(fold)
    note = (f"kinship16 tally={tally} top3={[v['variant'] for v in top3]} "
            f"poll={poll_vote} binding=false chain=false")
    return {"accepted": True, "protocol": KINSHIP16_PROTOCOL, "variants": vs,
            "tally": tally, "poll_vote": poll_vote, "binding": False,
            "custodial": False, "top3": [v["variant"] for v in top3],
            "fold_trits": fold, "fold_i2s_hex": pack,
            "gate_pass_count": sum(1 for v in vs if v["gate_pass"]),
            "receipt": gaia_receipt(note, prev, pack)}

def select_variants(variants, gate_only=False, axis=None, axis_value=None,
                    min_key=None):
    """Filter stack over run variants, ranked by integer key desc.

    gate_only applies F2 (key>=GATE_KEY); axis/axis_value restricts to one
    kinship axis bit (variant ablation); min_key is an explicit F2 floor.
    Pure selection, no re-scoring, no repair of rejected variants."""
    if axis is not None and axis not in AXES: raise ValueError(f"axis {AXES}")
    out = [v for v in variants if v.get("accepted")]
    if gate_only: out = [v for v in out if v["gate_pass"]]
    if axis is not None:
        out = [v for v in out if v["axes"][axis] == int(axis_value or 0)]
    if min_key is not None: out = [v for v in out if v["key"] >= min_key]
    return sorted(out, key=lambda v: (-v["key"], v["variant"]))

def fold_variants(variants):
    """TOP3 trit-majority fold sign(a+b-c) over ranked variants.

    Same fold as kinship16() when given its top3; with <3 variants the
    missing rows are zero trits (labelled by members count), never padded
    with invented kin. Returns fold trits + members + i2s hex."""
    ranked = select_variants(variants)[:3]
    if not ranked: return {"members": [], "fold_trits": [], "fold_i2s_hex": ""}
    n = len(ranked[0]["trits"]); signs = (1, 1, -1)
    fold = []
    for i in range(n):
        s = sum(signs[j] * ranked[j]["trits"][i] for j in range(len(ranked)))
        fold.append(1 if s > 0 else -1 if s < 0 else 0)
    return {"members": [v["variant"] for v in ranked], "fold_trits": fold,
            "fold_i2s_hex": pack_i2s_hex(fold)}

def _route_argmax(trits, centroids):
    keys = {}
    for name, cent in centroids.items():
        dot, ham = _dot_ham(trits, list(cent))
        keys[name] = 11 * dot - 9 * ham
    best = max(sorted(keys), key=lambda k: keys[k]) if keys else None
    return best, keys

def route_prior(values, centroids, prev="0" * 16):
    """JuniorLLM routing prior: kinship16 fold vs named trit centroids.

    centroids: {name: trit row dim==len(values)}. Scores the TOP3 fold and,
    as the un-transformed baseline, junior_absmean(values) trits, both by
    integer key 11*dot-9*ham. Agreement flag is fold-vs-baseline only;
    neither route is a label or a claim. Non-finite input rejected."""
    vals = [float(x) for x in values]
    if not vals or any(not math.isfinite(x) for x in vals) or not centroids:
        note = "kinship16 route_prior rejected non-finite/empty legal-gated"
        return {"accepted": False, "receipt": gaia_receipt(note, prev, "")}
    for name, cent in centroids.items():
        if len(cent) != len(vals) or any(t not in (-1, 0, 1) for t in cent):
            raise ValueError(f"centroid {name}: trit row dim {len(vals)} required")
    r = kinship16(vals, prev=prev)
    fold_route, fold_keys = _route_argmax(r["fold_trits"], centroids)
    base_route, base_keys = _route_argmax(junior_absmean(vals)["trits"], centroids)
    gate_fold = fold_variants(select_variants(r["variants"], gate_only=True))
    gate_route, _ = (_route_argmax(gate_fold["fold_trits"], centroids)
                     if gate_fold["members"] else (None, {}))
    note = (f"kinship16 route_prior fold={fold_route} base={base_route} "
            f"gate={gate_route} poll={r['poll_vote']} binding=false chain=false")
    return {"accepted": True, "fold_route": fold_route, "fold_keys": fold_keys,
            "baseline_route": base_route, "baseline_keys": base_keys,
            "gate_only_route": gate_route, "gate_only_members": gate_fold["members"],
            "agree_fold_baseline": fold_route == base_route,
            "top3": r["top3"], "tally": r["tally"], "poll_vote": r["poll_vote"],
            "gate_pass_count": r["gate_pass_count"], "binding": False,
            "custodial": False, "receipt": gaia_receipt(note, prev, r["fold_i2s_hex"])}

def route_prior_text(text, centroids, prev="0" * 16):
    """Text surface: trigram-FNV embed dim64 -> route_prior."""
    return route_prior(embed_text(text), centroids, prev=prev)

def kinship16_text(text, prev="0" * 16):
    """JuniorLLM surface: text embed dim64 -> 16 kinship."""
    return kinship16(embed_text(text), prev=prev)

def generate_kinship(generator, prev="0" * 16):
    """Model-agnostic generator -> 16 kinship; legal-gated, never repaired."""
    if not callable(generator): raise ValueError("generator must be a local callable")
    out = generator({"protocol": KINSHIP16_PROTOCOL})
    try:
        vals = [float(x) for x in out]
    except (TypeError, ValueError):
        vals = []
    if not vals or any(not math.isfinite(x) for x in vals):
        note = "kinship16 generator rejected non-finite legal-gated"
        return {"accepted": False, "receipt": gaia_receipt(note, prev, "")}
    r = kinship16(vals, prev=prev); r["generator"] = "local callable, model_pull=false"
    return r

def inference(prev="0" * 16):
    prices = [100.0, 101.0, 99.0, 102.0, 104.0, 103.0, 105.0, 107.0]
    mesh = polarity_mesh_project([0.1, -0.2, 0.3, 0.0, 0.5, -0.1, 0.2])
    r = kinship16(embed_text("juniorllm web3node blackbox kinship"), prices, prev)
    return {"accepted": r["accepted"], "tally": r["tally"],
            "poll_vote": r["poll_vote"], "top3": r["top3"],
            "gate_pass_count": r["gate_pass_count"],
            "mesh_polarity": mesh["polarity"], "fold_i2s_hex": r["fold_i2s_hex"],
            "receipt": r["receipt"]}
