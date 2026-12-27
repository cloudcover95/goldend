# SPDX-License-Identifier: MIT
"""JEPA inference for Goldend: LeJEPA SIGReg + LLM-JEPA cosine +
W1.58A8 ternary predictor + base-243/BITCOS format choice + two-stage
trit-coarse / A8-rerank retrieval.

Audit basis (2026-12-26): Gemini share link redirected to Google
sign-in signed-out (no content read); task spec + public LeJEPA /
LLM-JEPA descriptions only. Stale-claim guard: JuniorHome is already
indexed, base-243 already implemented (scaling.pack_trits5),
scaling/blackbox/omega/deferred-0 already in goldend; JEPA was the
only gap. Parquet forbidden: training logs are JSONL. Trit compute,
no SVD anywhere (SIGReg is sketched 1-D projections + Epps-Pulley
ECF, O(B*M), no eigendecomposition). model_pull=false, loopback,
flags false. External accuracy claims (ImageNet/NL-RX) are NOT
reproduced here; synthetic reproduce is labelled synthetic.
"""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, junior_absmean, gaia_receipt
from .scaling import pack_trits5, unpack_trits5

JEPA_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                 "flags": dict(FLAGS), "storage": "jsonl",
                 "parquet": False, "svd": False}

# --- deterministic hash-seeded gaussian stream (no RNG state) ---
def _gauss_stream(seed, n):
    out, ctr = [], 0
    while len(out) < n:
        h = hashlib.sha256(f"jepa:{seed}:{ctr}".encode()).digest(); ctr += 1
        for i in range(0, 32, 8):
            u1 = (int.from_bytes(h[i:i+4], "little") + 1) / 2**32
            u2 = int.from_bytes(h[i+4:i+8], "little") / 2**32
            r = math.sqrt(-2.0 * math.log(u1)); th = 2 * math.pi * u2
            out.append(r * math.cos(th))
            if len(out) < n: out.append(r * math.sin(th))
    return out[:n]

def _unit_dirs(dim, m, seed):
    g = _gauss_stream(seed, dim * m); dirs = []
    for j in range(m):
        v = g[j*dim:(j+1)*dim]; nrm = math.sqrt(sum(x*x for x in v)) or 1.0
        dirs.append([x / nrm for x in v])
    return dirs

# --- SIGReg: sketched Epps-Pulley vs N(0,1) along random unit dirs ---
_TGRID = [(-5.0 + 0.25 * i) for i in range(41)]  # quadrature nodes
def _ep_statistic(proj):
    """Epps-Pulley: int |ECF(t)-exp(-t^2/2)|^2 * exp(-t^2) dt approx.
    Collapsed/degenerate projections score >> N(0,1) projections."""
    b = len(proj); tot = 0.0
    for t in _TGRID:
        re = sum(math.cos(t * x) for x in proj) / b
        im = sum(math.sin(t * x) for x in proj) / b
        target = math.exp(-t * t / 2.0)
        tot += ((re - target) ** 2 + im * im) * math.exp(-t * t)
    return tot * 0.25  # dt

def sigreg(embeddings, n_proj=64, seed="sigreg"):
    """LeJEPA SIGReg. embeddings: list of equal-dim vectors.
    Returns mean EP statistic over sketched directions; ~0 iff every
    1-D projection is N(0,1) (isotropic Gaussian, anti-collapse)."""
    if not embeddings: raise ValueError("empty embeddings")
    dim = len(embeddings[0])
    if any(len(e) != dim for e in embeddings): raise ValueError("ragged")
    dirs = _unit_dirs(dim, n_proj, seed)
    stats = [_ep_statistic([sum(e[k] * u[k] for k in range(dim))
                            for e in embeddings]) for u in dirs]
    return {"sigreg": sum(stats) / len(stats), "n_proj": n_proj,
            "batch": len(embeddings), "dim": dim,
            "complexity": f"O(B*M)={len(embeddings)*n_proj}",
            "svd": False, "method": "sketched Epps-Pulley ECF vs N(0,1)"}

def sigreg_grad(embeddings, n_proj=64, seed="sigreg"):
    """Analytic d(SIGReg)/d(embeddings), same sketched EP statistic
    as sigreg(). Per direction u, x_i=e_i.u, B=len:
      S_u = dt * sum_t w_t[(re_t-g_t)^2 + im_t^2],
      w_t=exp(-t^2), g_t=exp(-t^2/2),
      re_t=mean cos(t x_i), im_t=mean sin(t x_i)
      dS_u/dx_i = dt*sum_t w_t*2t[(re_t-g_t)(-sin(t x_i)/B)
                                   + im_t(cos(t x_i)/B)]
    SIGReg = mean_u S_u, so d/de_i = mean_u dS_u/dx_i * u.
    O(B*M*|T|), no SVD. Returns (value, grad list-of-lists)."""
    if not embeddings: raise ValueError("empty embeddings")
    dim = len(embeddings[0])
    if any(len(e) != dim for e in embeddings): raise ValueError("ragged")
    b = len(embeddings)
    dirs = _unit_dirs(dim, n_proj, seed)
    grad = [[0.0] * dim for _ in range(b)]
    total = 0.0
    for u in dirs:
        proj = [sum(e[k] * u[k] for k in range(dim)) for e in embeddings]
        dproj = [0.0] * b
        for t in _TGRID:
            re = sum(math.cos(t * x) for x in proj) / b
            im = sum(math.sin(t * x) for x in proj) / b
            target = math.exp(-t * t / 2.0)
            w = math.exp(-t * t)
            total += ((re - target) ** 2 + im * im) * w
            coef = 2.0 * t * w * 0.25 / b / n_proj  # dt, mean dirs
            for i, x in enumerate(proj):
                dproj[i] += coef * ((re - target) * -math.sin(t * x)
                                    + im * math.cos(t * x))
        for i in range(b):
            gi, di = grad[i], dproj[i]
            for k in range(dim):
                gi[k] += di * u[k]
    return total * 0.25 / n_proj, grad

def cosine(a, b):
    na = math.sqrt(sum(x*x for x in a)); nb = math.sqrt(sum(x*x for x in b))
    if na < 1e-12 or nb < 1e-12: return 0.0
    return sum(x*y for x, y in zip(a, b)) / (na * nb)

def llm_jepa_loss(pred, target, embeddings=None, lam=0.05, n_proj=64):
    """LLM-JEPA: cosine distance pred-vs-target embedding +
    lam*SIGReg(embeddings). CE/next-token term is external to this
    module (host LLM); zero extra inference FLOPs only holds when
    the JEPA head is training-only/discarded at inference."""
    cos_d = 1.0 - cosine(pred, target)
    sig = sigreg(embeddings, n_proj)["sigreg"] if embeddings else 0.0
    return {"cosine_distance": cos_d, "sigreg": sig, "lambda": lam,
            "loss": cos_d + lam * sig,
            "ce_term": "external (host next-token loss), not computed here"}

# --- W1.58A8 predictor: ternary weights, int8 activations ---
def quantize_a8(vec):
    scale = max((abs(x) for x in vec), default=0.0) / 127.0 or 1.0
    q = [max(-127, min(127, round(x / scale))) for x in vec]
    return q, scale

class W158A8Predictor:
    """Linear JEPA predictor, weights ternary via junior_absmean
    (Winsor-P95, threshold 0.5*scale) per row, activations int8.
    Forward = integer add/sub of int8 (multiplier-free in weights),
    dequant by scale_w*scale_a. Latent fp weights kept for STE."""
    def __init__(self, dim_in, dim_out, seed="w158a8"):
        g = _gauss_stream(seed, dim_in * dim_out)
        s = 1.0 / math.sqrt(dim_in)
        self.latent = [[g[r*dim_in+c] * s for c in range(dim_in)]
                       for r in range(dim_out)]
        self.dim_in, self.dim_out = dim_in, dim_out
        self._rows = None
    def ternary_rows(self):
        if self._rows is None:
            self._rows = [(lambda q: (q["trits"], q["scale"]))(
                junior_absmean(row)) for row in self.latent]
        return self._rows
    def forward(self, x):
        qa, sa = quantize_a8(x); out = []
        for trits, sw in self.ternary_rows():
            acc = 0  # integer: sum of +/- int8, zeros skipped
            for t, a in zip(trits, qa):
                if t == 1: acc += a
                elif t == -1: acc -= a
            out.append(acc * sw * sa)
        return out
    def zero_fraction(self):
        tr = [t for trits, _ in self.ternary_rows() for t in trits]
        return sum(1 for t in tr if t == 0) / max(1, len(tr))
    def storage(self):
        n = self.dim_in * self.dim_out; z = self.zero_fraction()
        fmt = choose_format(z)
        return {"params": n, "zero_fraction": round(z, 4),
                "format": fmt["format"], "bits_per_weight": fmt["bpw"],
                "bytes": math.ceil(n * fmt["bpw"] / 8),
                "fp16_bytes": n * 2, "a8_activation_bytes": self.dim_in}

# --- base-243 (1.6 bpw) vs BITCOS bitmap+sign (2-z bpw) ---
def bitcos_pack(trits):
    """BITCOS: nonzero bitmap (1 bit/trit) + sign bit per nonzero.
    Stored bpw = 1 + (1-z) = 2-z before byte padding."""
    n = len(trits); bitmap = bytearray((n + 7) // 8); signs = []
    for i, t in enumerate(trits):
        if t not in (-1, 0, 1): raise ValueError("trit must -1,0,1")
        if t != 0:
            bitmap[i // 8] |= 1 << (i % 8); signs.append(1 if t > 0 else 0)
    sign_bytes = bytearray((len(signs) + 7) // 8)
    for i, s in enumerate(signs):
        if s: sign_bytes[i // 8] |= 1 << (i % 8)
    return bytes(bitmap) + bytes(sign_bytes)

def bitcos_unpack(data, n):
    nb = (n + 7) // 8; bitmap, sign_bytes = data[:nb], data[nb:]
    out, si = [], 0
    for i in range(n):
        if bitmap[i // 8] >> (i % 8) & 1:
            out.append(1 if (sign_bytes[si // 8] >> (si % 8) & 1) else -1)
            si += 1
        else: out.append(0)
    return out

def choose_format(zero_fraction, prev=None):
    """Crossover: BITCOS bpw 2-z equals base-243 1.6 at z=0.40
    exact. Practical switch band 0.375-0.40 with hysteresis (decode
    cost / header margin): z<=0.375 base243, z>=0.40 bitcos, inside
    band keep prev (default base243)."""
    z = float(zero_fraction)
    if not 0.0 <= z <= 1.0: raise ValueError("z in [0,1]")
    if z <= 0.375: fmt = "base243"
    elif z >= 0.40: fmt = "bitcos"
    else: fmt = prev if prev in ("base243", "bitcos") else "base243"
    bpw = 1.6 if fmt == "base243" else round(2.0 - z, 4)
    return {"format": fmt, "bpw": bpw, "zero_fraction": z,
            "base243_bpw": 1.6, "bitcos_bpw": round(2.0 - z, 4),
            "crossover_z_exact": 0.40, "hysteresis_band": [0.375, 0.40]}

def pack_weights(trits, prev=None):
    z = sum(1 for t in trits if t == 0) / max(1, len(trits))
    fmt = choose_format(z, prev)
    data = pack_trits5(trits) if fmt["format"] == "base243" \
        else bitcos_pack(trits)
    return {**fmt, "n": len(trits), "bytes": len(data),
            "actual_bpw": round(len(data) * 8 / max(1, len(trits)), 4),
            "data_hex": data.hex()}

def unpack_weights(packed):
    data = bytes.fromhex(packed["data_hex"]); n = packed["n"]
    return unpack_trits5(data, n) if packed["format"] == "base243" \
        else bitcos_unpack(data, n)

# --- two-stage retrieval: trit coarse, A8 rerank ---
def _trit_vec(vec):
    return junior_absmean(vec)["trits"]

def two_stage_retrieve(query, corpus, k=5, coarse_factor=8):
    """Stage1 integer trit dot (multiplier-free) shortlists
    k*coarse_factor; stage2 int8 A8 cosine reranks shortlist.
    Returns ranked indices + stage sizes; exact-fp recall is the
    caller's audit (see synthetic_reproduce)."""
    qt = _trit_vec(query); q8, _ = quantize_a8(query)
    q8n = math.sqrt(sum(a*a for a in q8)) or 1.0
    coarse = []
    for i, doc in enumerate(corpus):
        dt = _trit_vec(doc)
        coarse.append((sum(a*b for a, b in zip(qt, dt)), i))
    coarse.sort(reverse=True)
    short = [i for _, i in coarse[:max(k, k * coarse_factor)]]
    scored = []
    for i in short:
        d8, _ = quantize_a8(corpus[i])
        dn = math.sqrt(sum(a*a for a in d8)) or 1.0
        scored.append((sum(a*b for a, b in zip(q8, d8)) / (q8n * dn), i))
    scored.sort(reverse=True)
    return {"indices": [i for _, i in scored[:k]],
            "scores_a8": [round(s, 6) for s, _ in scored[:k]],
            "shortlist": len(short), "corpus": len(corpus),
            "stage1": "trit integer dot", "stage2": "int8 A8 cosine"}

# --- synthetic reproduce (labelled; not external claims) ---
def synthetic_reproduce(dim=16, batch=128, steps=200, lr=0.08, seed="jepa-syn"):
    """Context z_c ~ clustered gaussian; target z_t = shift(z_c)+noise.
    Train W1.58A8 predictor latent weights by STE (gradient of cosine
    distance wrt pred, straight-through ternary). Report cosine,
    SIGReg vs collapsed baseline, two-stage recall@5 vs exact fp."""
    g = _gauss_stream(seed, batch * dim * 3)
    ctx, tgt = [], []
    for i in range(batch):
        c = g[i*dim:(i+1)*dim]
        center = 1.5 if i % 2 else -1.5
        c = [x + (center if j == 0 else 0.0) for j, x in enumerate(c)]
        t = [c[(j + 1) % dim] * 0.8 + 0.1 * g[batch*dim + i*dim + j]
             for j in range(dim)]
        ctx.append(c); tgt.append(t)
    pred_model = W158A8Predictor(dim, dim, seed=seed)
    def mean_cos():
        return sum(cosine(pred_model.forward(ctx[i]), tgt[i])
                   for i in range(batch)) / batch
    cos0 = mean_cos()
    for step in range(steps):
        grad = [[0.0]*dim for _ in range(dim)]
        for i in range(batch):
            p = pred_model.forward(ctx[i]); t = tgt[i]
            np_ = math.sqrt(sum(x*x for x in p)) or 1e-9
            nt = math.sqrt(sum(x*x for x in t)) or 1e-9
            cos = sum(a*b for a, b in zip(p, t)) / (np_ * nt)
            # d(1-cos)/dp
            dp = [-(t[j]/nt - cos*p[j]/np_) / np_ for j in range(dim)]
            for r in range(dim):
                for cidx in range(dim):
                    grad[r][cidx] += dp[r] * ctx[i][cidx] / batch
        for r in range(dim):
            for cidx in range(dim):
                pred_model.latent[r][cidx] -= lr * grad[r][cidx]
        pred_model._rows = None
    cos1 = mean_cos()
    preds = [pred_model.forward(c) for c in ctx]
    sig_pred = sigreg(preds, 32, seed)["sigreg"]
    sig_tgt = sigreg(tgt, 32, seed)["sigreg"]
    collapsed = [[0.5]*dim for _ in range(batch)]
    sig_collapsed = sigreg(collapsed, 32, seed)["sigreg"]
    iso = [_gauss_stream(f"iso{i}", dim) for i in range(batch)]
    sig_iso = sigreg(iso, 32, seed)["sigreg"]
    # two-stage recall@5 vs exact fp cosine, queries = first 16 ctx
    recalls = []
    for qi in range(16):
        exact = sorted(range(batch),
                       key=lambda i: -cosine(ctx[qi], tgt[i]))[:5]
        got = two_stage_retrieve(ctx[qi], tgt, k=5)["indices"]
        recalls.append(len(set(exact) & set(got)) / 5)
    return {"label": "synthetic reproduce, not external benchmark",
            "dim": dim, "batch": batch, "steps": steps,
            "mean_cosine_before": round(cos0, 4),
            "mean_cosine_after": round(cos1, 4),
            "sigreg_pred": round(sig_pred, 6),
            "sigreg_target": round(sig_tgt, 6),
            "sigreg_collapsed": round(sig_collapsed, 6),
            "sigreg_isotropic_gaussian": round(sig_iso, 6),
            "two_stage_recall_at_5": round(sum(recalls)/len(recalls), 4),
            "predictor_storage": pred_model.storage(),
            "loss": llm_jepa_loss(preds[0], tgt[0], preds)}

def claim_audit():
    return [
        {"claim": "Gemini share content as JEPA spec source",
         "verdict": "unreadable_signin_wall",
         "detail": "share.gemini.google redirected to Google sign-in "
                   "signed-out 2026-12-26; implemented from task spec + "
                   "public LeJEPA/LLM-JEPA descriptions, no account asked"},
        {"claim": "JuniorHome needs indexing / parquet storage / base-243",
         "verdict": "stale_already_done_or_forbidden",
         "detail": "JuniorHome indexed; parquet forbidden (JSONL only); "
                   "base-243 already scaling.pack_trits5; scaling/"
                   "blackbox/omega/deferred-0 already goldend; JEPA gap only"},
        {"claim": "LeJEPA 79% ImageNet / LLM-JEPA NL-RX 51.95->71.10",
         "verdict": "external_unmeasured_here",
         "detail": "relayed public figures, not reproduced; synthetic "
                   "reproduce labelled, no accuracy claim transferred"},
        {"claim": "SIGReg anti-collapse without EMA/stop-grad, O(B*M)",
         "verdict": "derived_implemented",
         "detail": "sketched EP-ECF implemented stdlib, no SVD; "
                   "collapsed >> isotropic measured in synthetic"},
        {"claim": "LLM-JEPA zero extra inference FLOPs",
         "verdict": "conditional",
         "detail": "true only training-only head discarded; W1.58A8 "
                   "predictor at inference costs dim^2 add/sub + A8"},
        {"claim": "base-243 vs BITCOS crossover z .375/.40",
         "verdict": "derived",
         "detail": "BITCOS bitmap+sign bpw=2-z = 1.6 at z=0.40 exact; "
                   "0.375-0.40 hysteresis band for decode/header margin"},
        {"claim": "W1.58A8 = ternary weights + int8 activations",
         "verdict": "derived_implemented",
         "detail": "1.58=log2(3) entropy bpw; stored base-243 1.6 or "
                   "BITCOS 2-z; integer add/sub forward, STE training"},
    ]

def inference(seed="jepa-syn"):
    syn = synthetic_reproduce(seed=seed)
    note = (f"jepa sigreg cos {syn['mean_cosine_before']}->"
            f"{syn['mean_cosine_after']} recall5 "
            f"{syn['two_stage_recall_at_5']} format "
            f"{syn['predictor_storage']['format']}")
    receipt = gaia_receipt(note, prev="0000000000000000",
                           pack_hex=hashlib.sha256(
                               note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "synthetic": syn,
            "claims": claim_audit(), "receipt": receipt,
            "close": receipt["close"]}

if __name__ == "__main__":
    import json
    print(json.dumps(inference(), indent=1))
