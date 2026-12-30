# SPDX-License-Identifier: MIT
"""Fetch/Drive/MemSys/Omega/AGI modernization: parsing channels + GEP.

GEP here = Gene Expression Programming (Ferreira): fixed-length linear
chromosomes (head: functions+terminals, tail: terminals only) decode
breadth-first to expression trees; every chromosome is syntactically
valid by construction (tail length = head*(max_arity-1)+1). Deterministic
seeded evolution, trit-quantized constants, fitness = -MSE, parsimony
penalty. No SVD, no network, flags false, model_pull=false.

Gates held: JuniorMemSys clone and JuniorOmega repo NOT read/processed/
edited (concepts only, as in memsys_infer/omega internalizations).
Registry28: Fetch6 notes, Drive17 cad, MemSys5 notes, Omega7 cad,
AGI_SDK15/JuniorAGI_SDK16 os. FrameForge slot23 pin:gated.

Parsing channels: typed, bounded, fail-closed parsers per surface
(json/jsonl/toml/csv/text/binary-opaque) -> normalized records ->
junior_absmean trit signature dim64 -> channel route by integer key
11*dot-9*ham vs channel centroids (fixed symmetric transform, filter
rule: never per-row select by scoring key for routing decisions that
feed training; route label is descriptive, abstain below horizon gate).
Efficient open-source compute stacks: T0 stdlib / T1 NumPy-optional /
T2 C11 optional, layout by zero-density (base243/BITCOS/CSR/I2_S hot),
labelled, watts_measured=false.
"""
from __future__ import annotations
import csv, hashlib, io, json, math, random, tomllib
from .core import PROTOCOL, RATE, BIND, FLAGS, junior_absmean, pack_i2s_hex, gaia_receipt
from .fetch import TritMesh, q_mark as fetch_q
from .drive import ingest_scan, collision_horizon
from .omega import HysteresisGate, TokenBucket, OMEGA_JOBS
from .agi import route as agi_route, PORTS

CHANNELS = {
 "fetch": {"slot": 6, "plane": "notes", "formats": ["text", "jsonl"],
           "gate": "offline trit mesh, fetch=false"},
 "drive": {"slot": 17, "plane": "cad", "formats": ["csv", "json", "text"],
           "gate": "sim only, collision horizon"},
 "memsys": {"slot": 5, "plane": "notes", "formats": ["jsonl", "toml", "text"],
            "gate": "concepts only, clone gated, curated!=retrieval"},
 "omega": {"slot": 7, "plane": "cad", "formats": ["json", "csv"],
           "gate": "concepts only, repo gated, jobs allowlist dry-run"},
 "agi": {"slot": 15, "plane": "os", "formats": ["json", "text", "toml"],
         "gate": "router ports, model_pull/ue5 locked false"},
}
MAX_BYTES = 262144
MAX_RECORDS = 4096
HORIZON_GATE = -320

def parse_channel(channel, fmt, payload):
    """Bounded fail-closed parse -> records list. Binary = opaque label."""
    if channel not in CHANNELS:
        raise ValueError(f"unknown channel {channel!r}")
    if fmt not in CHANNELS[channel]["formats"] + ["binary"]:
        raise ValueError(f"format {fmt!r} not allowed on {channel}")
    if isinstance(payload, (bytes, bytearray)):
        if len(payload) > MAX_BYTES: raise ValueError("payload over cap")
        if fmt == "binary":
            return [{"opaque": True, "bytes": len(payload),
                     "sha256": hashlib.sha256(bytes(payload)).hexdigest(),
                     "route": "binary_opaque_excluded_from_text"}]
        payload = bytes(payload).decode("utf-8")  # strict, fail-closed
    if not isinstance(payload, str): raise ValueError("payload must be str/bytes")
    if len(payload.encode()) > MAX_BYTES: raise ValueError("payload over cap")
    if fmt == "json":
        obj = json.loads(payload)
        recs = obj if isinstance(obj, list) else [obj]
    elif fmt == "jsonl":
        recs = [json.loads(ln) for ln in payload.splitlines() if ln.strip()]
    elif fmt == "toml":
        recs = [tomllib.loads(payload)]
    elif fmt == "csv":
        recs = list(csv.DictReader(io.StringIO(payload)))
    elif fmt == "text":
        recs = [{"text": ln} for ln in payload.splitlines() if ln.strip()]
    else:
        raise ValueError(fmt)
    if len(recs) > MAX_RECORDS: raise ValueError("records over cap")
    if not all(isinstance(r, dict) for r in recs):
        raise ValueError("records must be objects")
    return recs

def record_values(rec):
    vals = []
    for v in rec.values():
        if isinstance(v, bool): vals.append(1.0 if v else -1.0)
        elif isinstance(v, (int, float)):
            if not math.isfinite(v): raise ValueError("non-finite rejected")
            vals.append(float(v))
        elif isinstance(v, str):
            h = hashlib.sha256(v.encode()).digest()
            vals.extend(((h[i] / 255.0) * 2 - 1) for i in range(4))
    return vals or [0.0]

def trit_signature(records, dim=64):
    # per-record junior_absmean, then trit-majority fold sign(sum):
    # fixed symmetric transform, avoids sum-cancellation zero collapse
    acc = [0] * dim
    for rec in records:
        if rec.get("opaque"): continue
        # hash-expand canonical record to dim floats (fetch vec style),
        # numeric values folded in; sparse records do not zero-collapse
        canon = json.dumps(rec, sort_keys=True, default=str)
        h = hashlib.sha256(canon.encode()).digest()
        vals = [((h[i % len(h)] / 255.0) * 2 - 1) for i in range(dim)]
        for i, v in enumerate(record_values(rec)):
            vals[i % dim] += 0.25 * max(-2.0, min(2.0, v))
        for i, t in enumerate(junior_absmean(vals)["trits"]):
            acc[i] += t
    trits = [1 if a > 0 else -1 if a < 0 else 0 for a in acc]
    return {"trits": trits, "i2s_hex": pack_i2s_hex(trits),
            "energy": sum(1 for t in trits if t), "zero_density": round(
                sum(1 for t in trits if t == 0) / dim, 4)}

def layout_for(z, hot=False):
    if hot: return "i2s_gaia"
    if z > 0.85: return "csr_ternary"
    if z >= 0.40: return "bitcos"
    return "base243"  # z<=0.375 wins; hysteresis band keeps base243

def route_key(q, r):
    dot = sum(a * b for a, b in zip(q, r))
    ham = sum(1 for a, b in zip(q, r) if a != b)
    return 11 * dot - 9 * ham

_CENTROIDS = {name: junior_absmean(
    [((hashlib.sha256(f"{name}:{i}".encode()).digest()[0] / 255.0) * 2 - 1)
     for i in range(64)])["trits"] for name in CHANNELS}

def channel_route(sig_trits):
    keys = {n: route_key(sig_trits, c) for n, c in _CENTROIDS.items()}
    best = max(keys, key=lambda n: keys[n])
    return {"keys": keys, "best": best, "best_key": keys[best],
            "abstain": keys[best] < HORIZON_GATE,
            "note": "descriptive label only, filter rule: no per-row "
                    "key selection into training/routing policy"}

# ---------------- GEP (Gene Expression Programming) ----------------
FUNCS = {"add": (2, lambda a, b: a + b), "sub": (2, lambda a, b: a - b),
         "mul": (2, lambda a, b: a * b),
         "pdiv": (2, lambda a, b: a / b if abs(b) > 1e-9 else 1.0),
         "neg": (1, lambda a: -a), "abs": (1, lambda a: abs(a))}
TERMINALS = ["x", "y", "c-1", "c0", "c1"]  # trit constants only

def tail_len(head):
    return head * (max(a for a, _ in FUNCS.values()) - 1) + 1

def decode(chrom, head):
    """Breadth-first K-expression decode; unused tail genes ignored."""
    if len(chrom) != head + tail_len(head):
        raise ValueError("chromosome length != head+tail")
    for i, g in enumerate(chrom):
        if i < head and g not in FUNCS and g not in TERMINALS:
            raise ValueError(f"bad head gene {g!r}")
        if i >= head and g not in TERMINALS:
            raise ValueError("tail must be terminals only")
    tree, queue, idx = [chrom[0]], [0], 1
    while queue:
        pos = queue.pop(0)
        arity = FUNCS[tree[pos]][0] if tree[pos] in FUNCS else 0
        for _ in range(arity):
            tree.append(chrom[idx]); queue.append(len(tree) - 1); idx += 1
    return tree  # prefix order via BFS positions is not prefix; see eval

def evaluate(chrom, head, x, y=0.0):
    # BFS decode to nested tuple, then eval (protected, finite-checked)
    if len(chrom) != head + tail_len(head):
        raise ValueError("chromosome length != head+tail")
    for i, g in enumerate(chrom):
        if i < head and g not in FUNCS and g not in TERMINALS:
            raise ValueError(f"bad head gene {g!r}")
        if i >= head and g not in TERMINALS:
            raise ValueError("tail must be terminals only")
    nodes, queue, idx = [chrom[0]], [0], 1
    children = {0: []}
    while queue:
        pos = queue.pop(0)
        arity = FUNCS[nodes[pos]][0] if nodes[pos] in FUNCS else 0
        for _ in range(arity):
            nodes.append(chrom[idx]); children[pos].append(len(nodes) - 1)
            children[len(nodes) - 1] = []; queue.append(len(nodes) - 1)
            idx += 1
    def ev(p):
        g = nodes[p]
        if g == "x": return float(x)
        if g == "y": return float(y)
        if g.startswith("c"): return float(g[1:])
        args = [ev(c) for c in children[p]]
        v = FUNCS[g][1](*args)
        if not math.isfinite(v): raise ValueError("non-finite rejected")
        return v
    return ev(0), idx  # value, expressed length

def fitness(chrom, head, samples, parsimony=0.001):
    try:
        mse = sum((evaluate(chrom, head, x, y)[0] - t) ** 2
                  for x, y, t in samples) / len(samples)
        expressed = evaluate(chrom, head, samples[0][0], samples[0][1])[1]
    except (ValueError, OverflowError):
        return -1e18
    return -mse - parsimony * expressed

def evolve(samples, head=6, pop=64, gens=60, seed=20261227, mut=0.08):
    rng = random.Random(seed)
    tl = tail_len(head)
    def rand_chrom():
        return ([rng.choice(list(FUNCS) + TERMINALS) for _ in range(head)]
                + [rng.choice(TERMINALS) for _ in range(tl)])
    population = [rand_chrom() for _ in range(pop)]
    best, best_f = None, -1e18
    for gen in range(gens):
        scored = sorted(((fitness(c, head, samples), c) for c in population),
                        key=lambda s: -s[0])
        if scored[0][0] > best_f: best_f, best = scored[0][0], list(scored[0][1])
        elites = [c for _, c in scored[:8]]
        nxt = [list(c) for c in elites]
        while len(nxt) < pop:
            a, b = rng.choice(elites), rng.choice(elites)
            cut = rng.randrange(1, head + tl)
            child = a[:cut] + b[cut:]  # one-point crossover, validity kept
            for i in range(len(child)):
                if rng.random() < mut:
                    child[i] = rng.choice(
                        list(FUNCS) + TERMINALS if i < head else TERMINALS)
            nxt.append(child)
        population = nxt
    return {"chromosome": best, "fitness": best_f, "head": head,
            "tail": tl, "pop": pop, "gens": gens, "seed": seed,
            "expressed": evaluate(best, head, samples[0][0],
                                   samples[0][1])[1]}

COMPUTE_STACKS = {
 "T0_stdlib": "python stdlib only, deterministic, sea austere",
 "T1_numpy_optional": "bitplane popcount, labelled optional",
 "T2_c11_optional": "stars_landsea_kernel parity-exact, build on target",
 "layout": "hot i2s_gaia / base243 z<=0.375 / bitcos z>=0.40 / csr z>0.85",
 "open_source": "MIT stdlib, zero required deps, no vendor lock",
}

def modernize(channel="fetch", fmt="text",
              payload="juniorhome trit pack\nfetch drive memsys omega agi",
              prev="0" * 16):
    recs = parse_channel(channel, fmt, payload)
    sig = trit_signature(recs)
    route = channel_route(sig["trits"])
    mesh = TritMesh(); etch = mesh.etch(payload if isinstance(payload, str)
                                        else channel)
    drive = ingest_scan([0.0, 1.0, -1.0, 0.5], [5.0, 5.1, 4.9])
    gate = HysteresisGate(0.2, 0.9); states = gate.run([0, 0.6, 1.0, 0.1])
    bucket = TokenBucket(4, 1.0)
    agi = agi_route("goldend companion")
    samples = [(x / 4.0, 0.0, (x / 4.0) ** 2 + x / 4.0) for x in range(-8, 9)]
    gep = evolve(samples)
    note = (f"gep_channels {channel}/{fmt} recs={len(recs)} "
            f"layout={layout_for(sig['zero_density'])} "
            f"gep_fitness={gep['fitness']:.6f} gates held")
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "channel": channel,
            "channel_meta": CHANNELS[channel], "records": len(recs),
            "signature": sig, "layout": layout_for(sig["zero_density"]),
            "route": route, "fetch_etch": etch, "fetch_q": fetch_q(1.8),
            "drive": drive, "omega_gate_states": states,
            "omega_jobs": OMEGA_JOBS, "omega_bucket": bucket.try_consume(0.0),
            "agi_route": agi, "agi_ports": PORTS, "gep": gep,
            "compute_stacks": COMPUTE_STACKS,
            "memsys_gate": "concepts only, clone not read/processed/edited",
            "omega_gate": "concepts only, repo not read/processed/edited",
            "watts_measured": False,
            "receipt": gaia_receipt(note, prev, sig["i2s_hex"])}

def inference(prev="0" * 16):
    return modernize(prev=prev)
