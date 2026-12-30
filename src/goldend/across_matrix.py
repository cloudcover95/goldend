# SPDX-License-Identifier: MIT
"""Across-matrix inference/training math: meteor kinematics +
black-hole/event-horizon logics as a data tool (stdlib, trit only).

Generalizes Cloud's web3node first-formation math (7-in polarity
mesh, event-horizon fold, kinematic meteor seeded trit bias) from
a price series to any trit matrix in the Home ecosystem: rows are
records, columns coordinates, the other side of the matrix is a
set of centroid/query trits. Same objective everywhere:
key = 11*dot - 9*ham, pure distance D with 2*key = 11*eq - D
(goldend.trit_filter.pure_distance). No new objective, no SVD.

Formulations
------------
1. Across asymmetry: D(q,r) - D(r,q) = 11*(eq - er). Key is
   symmetric; D is not, because D charges the row side's energy.
   Reading the matrix from the other side shifts every distance
   by a known energy term -- exact, not an approximation.
2. Event horizon: for query mass eq and key gate g, horizon
   radius in D units is D_h = 11*eq - 2*g. Rows with D <= D_h are
   inside (signal folds, prediction emitted); a photon band
   D_h < D <= D_h + band orbits (max training weight: hardest
   informative rows); rows beyond escape (abstain / downweight).
   q_mark (web3node quantum_mark) sets how deep the horizon is:
   deeper q -> higher gate -> smaller D_h.
3. Kinematic meteor curriculum: each training row is a meteor at
   radius x0 = D(row, own centroid), initial velocity from its
   key delta across epochs (or seeded trit bias, hash-chain, as
   kinematic_meteor), attracted toward the centroid
   a = -gravity*mass/(x+eps) + trit_bias*0.5*gravity - drag*v|v|.
   Capture tick (x <= D_h) and escape velocity
   v_esc = sqrt(2*gravity*mass/max(x,1)) classify the row:
   captured = already learned, photon = boundary, escaped =
   outlier/noise candidate. Weight is a pure function of class
   and capture tick -- deterministic, receipt-sealed.
4. Training records: JSONL-ready dicts (row id, domain, D, key,
   horizon class, capture tick, weight) chained by gaia receipt,
   so a training set built this way is auditable row by row.

It is a data tool: horizon/meteor labels describe where a row
sits relative to a centroid under the trit objective. They do
not claim physics, and weights are a curriculum heuristic whose
value is measured in bench/across_matrix_bench.py, not asserted.
Flags false, loopback, model-agnostic, rejected-not-repaired.
"""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .trit_filter import pure_distance
from .web3node import quantum_mark, polarity_mesh_project

ACROSS_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                   "flags": dict(FLAGS), "plane": "os",
                   "tool": "across-matrix horizon/meteor data tool",
                   "generator": "callable(context)->floats|trits, model_pull=false"}

def _check_trits(v, name="vector"):
    v = list(v)
    if not v or any(t not in (-1, 0, 1) for t in v):
        raise ValueError(f"{name} must be non-empty trits, rejected not repaired")
    return v

def across_asymmetry(q, r):
    """Exact D(q,r)-D(r,q) = 11*(eq-er); key symmetric both sides."""
    q, r = _check_trits(q, "q"), _check_trits(r, "r")
    a, b = pure_distance(q, r), pure_distance(r, q)
    assert a["key"] == b["key"]
    assert a["D"] - b["D"] == 11 * (a["eq"] - a["er"])
    return {"D_qr": a["D"], "D_rq": b["D"], "key": a["key"],
            "eq": a["eq"], "er": a["er"], "delta_D": a["D"] - b["D"]}

def horizon_radius(eq, gate_key):
    """D_h: rows with D <= D_h are inside the horizon (key>=gate)."""
    if eq < 0: raise ValueError("eq >= 0")
    return 11 * eq - 2 * gate_key

def gate_from_qmark(z, cur_vol, base_vol, branch="A",
                    gate_lo=-320, gate_hi=0):
    """Deeper q_mark -> higher (stricter) key gate, linear in q.
    gate_lo is the standing scorer gate at dim64; scale by caller
    for other dims. Returns (gate_key, q dict)."""
    q = quantum_mark(z, cur_vol, base_vol, branch)
    gate = round(gate_lo + q["q_mark"] * (gate_hi - gate_lo))
    return gate, q

def horizon_class(D, D_h, band=110):
    """inside / photon (orbiting band) / escaped. band in D units
    (110 = 10 agreeing coords of key headroom at dim64 scale)."""
    if band < 0: raise ValueError("band >= 0")
    if D <= D_h: return "inside"
    if D <= D_h + band: return "photon"
    return "escaped"

def horizon_partition(query, rows, gate_key=-320, band=110):
    """Partition matrix rows [(name,trits)] vs query by horizon.
    Inside rows fold through the 7-in polarity mesh (partition
    statistics as features, Cloud's fold); signal emitted only
    when at least one row is inside, else abstain (0)."""
    q = _check_trits(query, "query")
    eq = sum(t != 0 for t in q)
    D_h = horizon_radius(eq, gate_key)
    parts = {"inside": [], "photon": [], "escaped": []}
    for row in rows:
        name, r = row if isinstance(row, tuple) else (None, row)
        d = pure_distance(q, _check_trits(r, "row"))
        parts[horizon_class(d["D"], D_h, band)].append(
            {"name": name, "D": d["D"], "key": d["key"], "ham": d["ham"]})
    for v in parts.values(): v.sort(key=lambda x: x["D"])
    n = max(1, len(rows))
    feats = [len(parts["inside"]) / n - 0.5,
             len(parts["photon"]) / n - 0.5,
             len(parts["escaped"]) / n - 0.5,
             (parts["inside"][0]["key"] / 704.0) if parts["inside"] else -0.5,
             eq / max(1, len(q)) - 0.5,
             gate_key / 320.0 if gate_key else 0.0,
             band / 110.0 - 0.5]
    mesh = polarity_mesh_project(feats)
    signal = mesh["polarity"] if parts["inside"] else 0
    note = (f"across horizon gate={gate_key} D_h={D_h} "
            f"in={len(parts['inside'])} photon={len(parts['photon'])} "
            f"esc={len(parts['escaped'])} signal={signal}")
    return {"gate_key": gate_key, "D_h": D_h, "band": band, "eq": eq,
            "partition": parts,
            "counts": {k: len(v) for k, v in parts.items()},
            "mesh": mesh, "signal": signal,
            "receipt": gaia_receipt(note, "0" * 16, mesh["i2s_hex"])}

def _seeded_trit(seed, i):
    return (hashlib.sha256(f"{seed}:{i}".encode()).digest()[0] % 3) - 1

def meteor_row(D0, D_h, mass, seed="meteor", steps=60, v0=0.0,
               gravity=0.35, drag=0.02, bias=0):
    """One training row as kinematic meteor falling toward its
    centroid horizon. x0=D0 (D units, scaled /10 internally so
    gravity constants match web3node kinematic_meteor), seeded
    trit bias stream, quadratic drag. Capture when x<=D_h/10.
    Deterministic: same inputs -> identical trajectory/weight."""
    if bias not in (-1, 0, 1): raise ValueError("bias trit")
    if steps < 1 or steps > 3600: raise ValueError("steps 1..3600")
    if not all(math.isfinite(float(x)) for x in (D0, D_h, mass, v0)):
        raise ValueError("finite inputs, rejected not repaired")
    # radius beyond horizon, D units/20: photon band (110) -> <=5.5,
    # far escaped rows start tens of units out; capture at x<=0.
    x, v = (D0 - D_h) / 20.0, float(v0)
    r_h = 0.0
    captured = 0 if x <= r_h else None
    traj = [round(x, 6)]
    for t in range(steps):
        if captured is not None: break
        a = (-gravity * min(max(mass, 1) / 64.0, 2.0)
             + bias * gravity + _seeded_trit(seed, t) * 0.5 * gravity
             - drag * v * abs(v) * 0.01)
        v += a; x += v * 0.1
        traj.append(round(x, 6))
        if x <= r_h: captured = t + 1
    v_esc = math.sqrt(2.0 * gravity * max(mass, 1) / max(x, 1.0))
    cls = ("inside" if D0 <= D_h else
           "photon" if D0 <= D_h + 110 else "escaped")
    # curriculum weight: photon band hardest-informative, late
    # capture next, already-inside low, escaped lowest (noise cand.)
    if cls == "photon": w = 1.0
    elif cls == "inside": w = 0.25
    elif captured is not None: w = 0.5 + 0.5 * captured / steps
    else: w = 0.1
    return {"D0": D0, "D_h": D_h, "mass": mass, "class": cls,
            "captured_tick": captured, "final_x": round(x, 6),
            "final_v": round(v, 6), "v_escape": round(v_esc, 6),
            "weight": round(w, 6), "trajectory": traj}

def across_matrix(centroids, rows):
    """Full D/key matrix, centroids side x rows side, plus the
    transpose reading (argmin per row vs argmin per centroid).
    centroids/rows: [(name,trits)]. Exact integer D throughout."""
    cents = [(n, _check_trits(t, "centroid")) for n, t in centroids]
    rws = [(n, _check_trits(t, "row")) for n, t in rows]
    D = [[pure_distance(c, r)["D"] for _, r in rws] for _, c in cents]
    K = [[pure_distance(c, r)["key"] for _, r in rws] for _, c in cents]
    row_best = [min(range(len(cents)), key=lambda i: D[i][j])
                for j in range(len(rws))]
    cent_best = [min(range(len(rws)), key=lambda j: D[i][j])
                 for i in range(len(cents))]
    return {"centroids": [n for n, _ in cents], "rows": [n for n, _ in rws],
            "D": D, "key": K,
            "row_best_centroid": [cents[i][0] for i in row_best],
            "centroid_best_row": [rws[j][0] for j in cent_best]}

def training_records(centroids, rows, gate_key=-320, band=110,
                     seed="across", prev="0" * 16):
    """JSONL-ready curriculum records: each row vs its named
    centroid (row = (id, domain, trits)), horizon class + meteor
    capture + weight, receipt-chained. Data tool output."""
    cents = {n: _check_trits(t, "centroid") for n, t in centroids}
    out, chain = [], prev
    for rid, domain, trits in rows:
        if domain not in cents: raise ValueError(f"unknown domain {domain}")
        c = cents[domain]
        d = pure_distance(c, _check_trits(trits, "row"))
        D_h = horizon_radius(d["eq"], gate_key)
        m = meteor_row(d["D"], D_h, mass=d["eq"],
                       seed=f"{seed}:{rid}", bias=0)
        rec = {"id": rid, "domain": domain, "D": d["D"], "key": d["key"],
               "ham": d["ham"], "D_h": D_h, "class": m["class"],
               "captured_tick": m["captured_tick"], "weight": m["weight"],
               "prev": chain}
        note = (f"across train id={rid} domain={domain} D={d['D']} "
                f"class={m['class']} w={m['weight']}")
        rec["receipt"] = gaia_receipt(note, chain, pack_i2s_hex(trits[:64]))
        chain = rec["receipt"]["close"]
        out.append(rec)
    return {"records": out, "chain_tip": chain,
            "counts": {c: sum(1 for r in out if r["class"] == c)
                       for c in ("inside", "photon", "escaped")}}

def inference(prev="0" * 16):
    """Smoke surface: 7-in web3node trit row vs itself/other side."""
    q = [1, 0, -1, -1, 1, 0, 1]
    part = horizon_partition(q, [("self", q), ("flip", [-t for t in q]),
                                 ("zero", [0] * 7)], gate_key=-35, band=22)
    note = f"across inference counts={part['counts']} signal={part['signal']}"
    return {"counts": part["counts"], "signal": part["signal"],
            "asymmetry": across_asymmetry(q, [0] * 7),
            "receipt": gaia_receipt(note, prev, part["mesh"]["i2s_hex"])}

# --- full web3node inference surface, across-matrix reading --------
# Every web3node surface applied to a data series derived from the
# matrix (e.g. per-domain key series across corpus rows, volumes =
# tokens_est): inference/side_commit, quantum_mark, entropy_phase,
# trajectory_matrix, liquidity_splash, sovereign_state,
# polarity_mesh_project, event_horizon_fold, kinematic_meteor,
# backtest_synthetic, scaling_rail, generate_side legal gate.
# Series transforms are labelled proxies, not market data.
from .web3node import (inference as _w3_inference, entropy_phase,
                       trajectory_matrix, liquidity_splash,
                       sovereign_state, event_horizon_fold,
                       kinematic_meteor, backtest_synthetic,
                       scaling_rail, generate_side, msb_pack)

def web3node_surface(series, volumes=None, seed="across",
                     generator=None, prev="0" * 16):
    """Full web3node inference+ surface on one positive series.
    generator: optional local callable for generate_side legal
    gate (chain trit +1 never legal); default abstain generator."""
    p = [float(x) for x in series]
    if len(p) < 8 or any(not math.isfinite(x) or x <= 0 for x in p):
        raise ValueError("series >=8 positive finite, rejected not repaired")
    vols = [float(v) for v in volumes] if volumes else [1.0] * len(p)
    if len(vols) != len(p): raise ValueError("volumes length mismatch")
    st = sovereign_state(p, vols)
    vel = [p[i] - p[i - 1] for i in range(1, len(p))]
    acc = [vel[i] - vel[i - 1] for i in range(1, len(vel))]
    ent, phase, idx = entropy_phase(
        p, vel, sum(vel) / len(vel), sum(acc) / len(acc))
    traj = trajectory_matrix(p)
    fold = event_horizon_fold(p, vols, prev=prev)
    gen = generator or (lambda ctx: [0, 0, 0, 0])
    surface = {
        "inference": _w3_inference(prev=prev),
        "quantum_mark": st["q"],
        "entropy_phase": {"entropy": round(ent, 6), "phase": phase,
                          "phase_idx": idx},
        "trajectory_matrix": {"rows": len(traj),
                              "cols": len(traj[0]) if traj else 0},
        "liquidity_splash": liquidity_splash(vols, vel),
        "sovereign_state": {k: (round(v, 6) if isinstance(v, float) else v)
                            for k, v in st.items() if k != "q"},
        "polarity_mesh": fold["mesh"],
        "event_horizon_fold": {"horizon": fold["horizon"],
                               "signal": fold["signal"],
                               "chain": fold["chain"],
                               "receipt": fold["receipt"]},
        "kinematic_meteor": {k: v for k, v in
                             kinematic_meteor(seed=seed, bias=1).items()
                             if k not in ("trits", "trajectory")},
        "backtest_synthetic": backtest_synthetic(seed=seed, prev=prev),
        "scaling_rail": scaling_rail("4B", prev=prev),
        "generate_side": generate_side(gen, prev=prev),
        "msb_pack_hex": msb_pack(fold["mesh"]["trits"]).hex(),
        "label": "series is a labelled data proxy, not market data; "
                 "paper only, chain/broker/mint false",
    }
    note = (f"across web3node surface phase={phase} "
            f"horizon={fold['horizon']} signal={fold['signal']} "
            f"q={st['q']['q_mark']}")
    surface["receipt"] = gaia_receipt(note, prev, fold["mesh"]["i2s_hex"])
    return surface
