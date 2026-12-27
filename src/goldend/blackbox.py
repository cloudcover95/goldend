# SPDX-License-Identifier: MIT
"""Legacy blackbox inference, internalized trit-only (no SVD/MLX/pull).

Audit verdict: goldend had NO blackbox module. Legacy surfaces were
BitNet-mlx blackbox_ops (Hadamard, sparse trit route, Laplacian spectral
TDA), proprietary_blackbox (SVD manifold + mlx_lm model load/generate),
private_blackbox MemSysGuardian/daemon, JuniorHome graph_memory_blackbox,
EngrTools/Stock sovereign_blackbox_brain (random weights, parquet log),
JuniorStock strategy_container (SVD alpha) + loopback client, omni_svd_tda.
Kept: exact Hadamard/sparse-route/manifold q_mark/k_alpha arithmetic,
graph trit query/provenance, deterministic brain/strategy/client gates.
Dropped, labelled: SVD/eigen (replaced ham/Betti/Frobenius), MLX/Metal,
mlx_lm load+generate (model_pull=false), random weights (hash-derived),
parquet/02_Assets, socket client (loopback-validated local callable).
Model-agnostic generator legal-gated rejected-not-repaired.
Freedman=Friedman rank test (spelling noted) of gate treatments over
codebase-derived Flagstaff blocks; perceptron trains vote->pass."""
from __future__ import annotations
import hashlib, json, math
from .core import PROTOCOL, RATE, BIND, FLAGS, junior_absmean, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output

BLACKBOX_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
    "flags": dict(FLAGS), "svd": False, "model_pull": False,
    "generator": "callable(context)->floats|trits, rejected-not-repaired"}
LEGACY_AUDIT = [
 {"surface": "BitNet-mlx blackbox_ops.hadamard_cascade", "status": "internalized_exact"},
 {"surface": "BitNet-mlx blackbox_ops.bitwise_sparse_route", "status": "internalized_exact"},
 {"surface": "BitNet-mlx laplacian_spectral_tda", "status": "replaced_no_eigen_ham_betti_frob"},
 {"surface": "proprietary_blackbox manifold SVD", "status": "replaced_trit_drift_qmark_kalpha_kept"},
 {"surface": "SovereignBitNetInference mlx_lm load/generate", "status": "dropped_model_pull_false"},
 {"surface": "private_blackbox MemSysGuardian/daemon", "status": "replaced_drift_gate_no_daemon"},
 {"surface": "JuniorHome graph_memory_blackbox", "status": "internalized_trit_query_provenance"},
 {"surface": "sovereign_blackbox_brain random/parquet", "status": "replaced_hash_weights_no_parquet"},
 {"surface": "JuniorStock strategy_container SVD alpha", "status": "replaced_absmean_blind_pass"},
 {"surface": "bitnet_blackbox_client socket", "status": "replaced_loopback_local_callable"},
 {"surface": "omni_svd_tda / omni_math", "status": "dropped_svd_trit_only"},
]

def _vec(v):
    out = [float(x) for x in v]
    if not out or any(not math.isfinite(x) for x in out):
        raise ValueError("finite non-empty vector required")
    return out

def hadamard_cascade(x):
    """Exact legacy WHT: pad rows? Legacy pads seq axis; here 1-D vector,
    pad to 2^k, butterfly a+b/a-b, scale 1/sqrt(N), truncate."""
    v = _vec(x); n = len(v); target = 1 << math.ceil(math.log2(n)) if n > 1 else 1
    h = v + [0.0] * (target - n); step = 1
    while step < target:
        for i in range(0, target, step * 2):
            for j in range(i, i + step):
                a, b = h[j], h[j + step]; h[j], h[j + step] = a + b, a - b
        step *= 2
    s = math.sqrt(target)
    return [round(y / s, 12) for y in h[:n]]

def bitwise_sparse_route(x, w_trits, g_pos=None, g_neg=None):
    """Legacy: x@(w>0).T*g_p.T - x@(w<0).T*g_n.T, exact trit route.
    w_trits rows=outputs. Gains per output, default 1."""
    v = _vec(x); rows = [[int(t) for t in r] for r in w_trits]
    if not rows or any(len(r) != len(v) or any(t not in (-1, 0, 1) for t in r) for r in rows):
        raise ValueError("w rows must be trits matching x")
    gp = _vec(g_pos) if g_pos is not None else [1.0] * len(rows)
    gn = _vec(g_neg) if g_neg is not None else [1.0] * len(rows)
    if len(gp) != len(rows) or len(gn) != len(rows): raise ValueError("gain length")
    return [gp[i] * sum(v[j] for j, t in enumerate(r) if t == 1)
            - gn[i] * sum(v[j] for j, t in enumerate(r) if t == -1)
            for i, r in enumerate(rows)]

def _gram(rows):  # rows x cols -> cols x cols
    return [[sum(r[i] * r[j] for r in rows) for j in range(len(rows[0]))]
            for i in range(len(rows[0]))]

def trit_tda(w_orig, w_recon, ham_radius=20):
    """No-eigen replacement: Frobenius gram penalty (legacy term exact),
    spectral term replaced by trit ham + Betti b0/b1 on threshold graph."""
    a = [_vec(r) for r in w_orig]; b = [_vec(r) for r in w_recon]
    if len(a) != len(b) or len(a[0]) != len(b[0]): raise ValueError("shape")
    ga, gb = _gram(a), _gram(b); n = len(ga)
    num = math.sqrt(sum((ga[i][j] - gb[i][j]) ** 2 for i in range(n) for j in range(n)))
    den = math.sqrt(sum(ga[i][j] ** 2 for i in range(n) for j in range(n))) + 1e-9
    ta = junior_absmean([x for r in a for x in r]); tb = junior_absmean([x for r in b for x in r])
    ham = bin(ta["pos_mask"] ^ tb["pos_mask"]).count("1") + bin(ta["neg_mask"] ^ tb["neg_mask"]).count("1")
    # Betti on recon trit graph: edge if column ham <= radius (cap64 cols)
    cols = [[r[j] for r in b] for j in range(min(n, 64))]; m = len(cols)
    parent = list(range(m))
    def find(z):
        while parent[z] != z: parent[z] = parent[parent[z]]; z = parent[z]
        return z
    edges = 0
    for i in range(m):
        for j in range(i + 1, m):
            if sum(1 for u, w in zip(cols[i], cols[j]) if (u > 0) != (w > 0) or (u < 0) != (w < 0)) <= ham_radius:
                edges += 1; parent[find(i)] = find(j)
    b0 = len({find(i) for i in range(m)}); b1 = max(0, edges - m + b0)
    return {"frob_penalty": num / den, "ham": ham, "betti_b0": b0, "betti_b1": b1,
            "edges": edges, "svd": False, "eigen": False,
            "penalty": num / den + 0.25 * ham / max(1, ta["n"])}

def manifold_state(series, h_bar=0.01, nu=1.0, lambda_=2.0, eta=0.01):
    """Legacy q_mark/k_alpha exact (single series); SVD identity_drift
    replaced by trit drift of absmean pack vs sign pack (labelled)."""
    x = _vec(series)
    if len(x) < 3: raise ValueError("need >=3")
    mu = sum(x) / len(x); sd = max(math.sqrt(sum((v - mu) ** 2 for v in x) / len(x)), 1e-8)
    z = [(v - mu) / sd for v in x]
    rets = [(x[i + 1] - x[i]) / max(x[i], 1e-8) for i in range(len(x) - 1)]
    def std(v):
        m = sum(v) / len(v); return math.sqrt(sum((y - m) ** 2 for y in v) / len(v))
    base_vol = std(rets); mom = rets[-1]
    growth = (lambda_ / 2.0) * mom ** 2
    lap = nu * abs(z[-1] - z[-1])  # single-series manifold_mean == z[-1]
    local_eta = std(rets[-10:]) + eta
    k_alpha = growth / (lap + local_eta + 1e-8)
    q = 1.0 - math.exp(-abs(z[-1]) * (local_eta / max(base_vol, h_bar)))
    pack = junior_absmean(x); sign = [1 if v > mu else -1 if v < mu else 0 for v in x]
    drift = sum(1 for a, b in zip(pack["trits"], sign) if a != b) / len(x)
    return {"z_score": z[-1], "k_alpha": k_alpha, "q_mark": q,
            "trit_drift": drift, "identity_drift": None, "svd": False,
            "i2s_hex": pack["i2s_hex"]}

class GraphBlackbox:
    """Graph memory: hash ids, trit vectors, ham query, provenance."""
    def __init__(self): self.nodes = {}
    def post(self, data, produced_by="goldend", depends_on=()):
        raw = json.dumps(data, sort_keys=True, default=str).encode()
        nid = hashlib.sha256(raw).hexdigest()[:16]
        vals = [float(v) for v in data.values() if isinstance(v, (int, float))] or [float(len(raw))]
        pack = junior_absmean(vals)
        self.nodes[nid] = {"id": nid, "data": data, "by": produced_by,
                           "deps": list(depends_on), "trits": pack["trits"],
                           "i2s_hex": pack["i2s_hex"]}
        return nid
    def query_similar(self, values, top_k=5):
        q = junior_absmean(_vec(values))["trits"]
        def ham(t):
            n = max(len(q), len(t))
            return sum(1 for i in range(n)
                       if (q[i] if i < len(q) else 0) != (t[i] if i < len(t) else 0))
        return sorted(({"id": k, "ham": ham(v["trits"])} for k, v in self.nodes.items()),
                      key=lambda r: (r["ham"], r["id"]))[:top_k]
    def provenance(self, nid, max_depth=8):
        out, seen, frontier = [], set(), [nid]
        for _ in range(max_depth + 1):
            nxt = []
            for cur in frontier:
                if cur in seen or cur not in self.nodes: continue
                seen.add(cur); out.append(cur); nxt += self.nodes[cur]["deps"]
            frontier = nxt
        return out

def _hash_weights(seed, n):
    out = []
    for i in range(n):
        h = hashlib.sha256(f"{seed}:{i}".encode()).digest()
        out.append(((h[0] << 8 | h[1]) / 32768.0 - 1.0) * 0.1)
    return out

def sovereign_infer(task_type, values, threshold=0.5):
    """Deterministic brain: hash weights (not random), trit forward."""
    v = _vec(values); w = _hash_weights(task_type, len(v))
    score = sum(a * b for a, b in zip(v, w))
    pack = junior_absmean(v)
    return {"task": task_type, "score": score, "trit": 1 if score > threshold else -1 if score < -threshold else 0,
            "threshold": threshold, "i2s_hex": pack["i2s_hex"], "random": False}

def blind_pass(values, threshold=0.65):
    """Strategy container without SVD: absmean projection, mean|alpha|."""
    v = _vec(values); pack = junior_absmean(v)
    alpha = [t * abs(x) for t, x in zip(pack["trits"], v)]
    return {"alpha_mean_abs": sum(abs(a) for a in alpha) / len(alpha),
            "active": pack["active"], "threshold": threshold,
            "pass": pack["active"] / len(v) >= threshold, "svd": False,
            "i2s_hex": pack["i2s_hex"]}

def local_client(values, base_url="http://127.0.0.1:8001", generator=None):
    if not (base_url.startswith("http://127.0.0.1") or base_url.startswith("http://localhost")):
        raise ValueError("loopback only")
    return {"base_url": base_url, "socket": False,
            "result": sovereign_infer("client", values)}

# --- Freedman/Friedman + Flagstaff training ---
def _ranks(row):
    order = sorted(range(len(row)), key=lambda i: row[i]); ranks = [0.0] * len(row); i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and row[order[j + 1]] == row[order[i]]: j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1): ranks[order[k]] = avg
        i = j + 1
    return ranks

def _gammaincc(a, x):
    """Regularized upper incomplete gamma Q(a,x), series/cont-fraction."""
    if x < 0 or a <= 0: raise ValueError("gamma domain")
    if x == 0: return 1.0
    if x < a + 1:  # series for P, return 1-P
        ap, s, d = a, 1.0 / a, 1.0 / a
        for _ in range(500):
            ap += 1; d *= x / ap; s += d
            if abs(d) < abs(s) * 1e-14: break
        return max(0.0, 1.0 - s * math.exp(-x + a * math.log(x) - math.lgamma(a)))
    tiny = 1e-300; b, c, d = x + 1 - a, 1 / tiny, 1.0 / (x + 1 - a); h = d
    for i in range(1, 500):
        an = -i * (i - a); b += 2; d = an * d + b
        if abs(d) < tiny: d = tiny
        c = b + an / c
        if abs(c) < tiny: c = tiny
        d = 1 / d; delta = d * c; h *= delta
        if abs(delta - 1) < 1e-14: break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h

def friedman_test(blocks):
    """Friedman (Freedman) rank test: blocks x treatments, lower=better
    assumed by caller ranking raw scores ascending. Tie-corrected."""
    rows = [_vec(r) for r in blocks]; n, k = len(rows), len(rows[0])
    if n < 2 or k < 2 or any(len(r) != k for r in rows): raise ValueError("blocks x treatments")
    rank_rows = [_ranks(r) for r in rows]
    sums = [sum(r[j] for r in rank_rows) for j in range(k)]
    chi = 12.0 / (n * k * (k + 1)) * sum(s * s for s in sums) - 3 * n * (k + 1)
    ties = 0.0
    for r in rows:
        for v in set(r):
            t = r.count(v); ties += t ** 3 - t
    denom = 1 - ties / (n * k * (k * k - 1)) if ties else 1.0
    chi = max(0.0, chi / denom) if denom > 0 else 0.0
    return {"test": "friedman", "alias": "freedman", "n_blocks": n, "k_treatments": k,
            "rank_sums": sums, "mean_ranks": [s / n for s in sums],
            "chi_square": chi, "df": k - 1,
            "p_value": _gammaincc((k - 1) / 2, chi / 2),
            "kendall_w": chi / (n * (k - 1)) if n * (k - 1) else 0.0}

def flagstaff_dataset():
    """Codebase-derived blocks: 18 goldend modules x invariant scenarios.
    Label = Flagstaff AND (all 6 votes). Features = 6 vote trits.
    Deterministic perturbations, no fabricated measurements."""
    modules = ["agi","blackbox","climbs","coach","crispy","deck","drive","engrtools",
               "fetch","frameforge","live_rails","poker","pythonsuite","quant",
               "scaling","sol","stock","stocksnode","web3node"]
    samples = []
    for mi, m in enumerate(modules):
        for scen in range(8):
            votes = [1] * 6
            if scen:  # flip scen-1 votes in rotation
                for t in range(scen - 1 if scen <= 6 else 6):
                    votes[(mi + t) % 6] = -1
                if scen == 7: votes = [-1] * 6
            samples.append({"module": m, "scenario": scen, "votes": votes,
                            "label": 1 if all(v == 1 for v in votes) else -1})
    return samples

def train_flagstaff(epochs=50):
    """Perceptron vote-trits -> Flagstaff pass. Exact separable AND."""
    data = flagstaff_dataset(); w = [0.0] * 6; bias = 0.0; hist = []
    for ep in range(epochs):
        errors = 0
        for s in data:
            pred = 1 if sum(a * b for a, b in zip(w, s["votes"])) + bias >= 0 else -1
            if pred != s["label"]:
                errors += 1
                for i in range(6): w[i] += s["label"] * s["votes"][i]
                bias += s["label"]
        hist.append(errors)
        if errors == 0: break
    correct = sum(1 for s in data
                  if (1 if sum(a * b for a, b in zip(w, s["votes"])) + bias >= 0 else -1) == s["label"])
    return {"samples": len(data), "epochs_run": len(hist), "errors": hist,
            "weights": w, "bias": bias, "accuracy": correct / len(data)}

def gate_treatments():
    """Rank gate strategies per module block by error count (lower better):
    flagstaff_and, majority, any_vote, blackbox_perceptron."""
    data = flagstaff_dataset(); model = train_flagstaff()
    w, bias = model["weights"], model["bias"]
    strategies = {
        "flagstaff_and": lambda v: 1 if all(x == 1 for x in v) else -1,
        "majority": lambda v: 1 if sum(v) > 0 else -1,
        "any_vote": lambda v: 1 if any(x == 1 for x in v) else -1,
        "blackbox_perceptron": lambda v: 1 if sum(a * b for a, b in zip(w, v)) + bias >= 0 else -1,
    }
    blocks, names = [], list(strategies)
    for m in sorted({s["module"] for s in data}):
        rows = [s for s in data if s["module"] == m]
        blocks.append([sum(1 for s in rows if strategies[n](s["votes"]) != s["label"])
                       for n in names])
    return {"treatments": names, "blocks_errors": blocks,
            "friedman": friedman_test(blocks), "training": model}

def inference(values=(100.0, 101.0, 99.0, 102.0, 104.0, 103.0, 105.0, 107.0),
              generator=None, prev="0" * 16):
    v = _vec(values)
    accepted, trits = True, [1, 1, 1, -1]
    if generator is not None:
        if not callable(generator): raise ValueError("generator must be local callable")
        q = quantize_generator_output(generator({"protocol": BLACKBOX_PROTOCOL}), n=4)
        trits = q["trits"]; accepted = trits[3] != 1  # chain/mint trit locked
    g = GraphBlackbox(); a = g.post({"x": 1.0, "y": -2.0}, "audit")
    b = g.post({"x": 2.0, "y": 1.0}, "audit", depends_on=[a])
    gates = gate_treatments()
    pack = pack_i2s_hex(trits)
    note = (f"blackbox legacy audit {len(LEGACY_AUDIT)} surfaces friedman "
            f"chi={gates['friedman']['chi_square']:.4f} acc={gates['training']['accuracy']} "
            f"accepted={accepted} svd=false model_pull=false")
    return {"accepted": accepted, "audit": LEGACY_AUDIT,
            "hadamard": hadamard_cascade(v),
            "route": bitwise_sparse_route(v, [[1, -1, 0, 1, 0, -1, 1, 0][:len(v)],
                                              [-1, 1, 1, 0, -1, 0, 0, 1][:len(v)]]),
            "tda": trit_tda([v, list(reversed(v))], [v, v]),
            "manifold": manifold_state(v),
            "graph": {"query": g.query_similar([1.0, -2.0]), "provenance": g.provenance(b)},
            "brain": sovereign_infer("legacy", v), "blind": blind_pass(v),
            "client": local_client(v), "gates": gates,
            "trits": trits, "i2s_hex": pack, "receipt": gaia_receipt(note, prev, pack)}
