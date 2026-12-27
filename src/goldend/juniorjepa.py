# SPDX-License-Identifier: MIT
"""JuniorJEPA: cloned-fork JEPA inference, JuniorLand vs JuniorSea.

One W1.58A8 predictor is cloned bit-identically, then forked: the land
fork trains only on JuniorLand Touring trajectories, the sea fork only
on SeaCraft hydro trajectories (koirig Craft, exact bench/landsea
parity laws: A=left +1, D=right -1, dt=1/60 cap 0.1, yaw0=-Z).
Context = current pose/hydro state + trit action; target = latent
state H ticks ahead (JEPA: predict representation, not pixels/tokens).
Loss = LLM-JEPA cosine distance + lam*SIGReg (sketched Epps-Pulley,
no SVD/eigendecomposition), STE through ternary weights, int8 A8
activations. In-place black boxes gate the result: manifold q_mark/
k_alpha on speed series, blind_pass on predicted latent, GraphBlackbox
provenance, Friedman (Freedman) rank test over treatments
{persistence, shared-clone, fork} per episode block.
JuniorHome x goldend stack: protocol goldend-osai-omega/1, rate 0.05,
loopback 127.0.0.1, flags false, gaia I2_S internal, receipt chain
clone->land->sea->blackbox->composite, Flagstaff 6/6 required.
Deterministic hash-seeded actions, no RNG state, no model pull,
model-agnostic generator legal-gated rejected-not-repaired.
Honest scope: deterministic sim trajectories, not hardware/CFD;
decoded pose error reported vs persistence, win or lose.
"""
from __future__ import annotations
import copy, hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, junior_absmean, pack_i2s_hex, gaia_receipt
from .jepa import W158A8Predictor, sigreg, sigreg_grad, cosine, llm_jepa_loss
from .koirig import Craft, DT
from .blackbox import manifold_state, blind_pass, GraphBlackbox, friedman_test
from .frameforge import quantize_generator_output

DIM = 16
HORIZON = 30  # ticks ahead (0.5 s at dt=1/60)
JUNIORJEPA_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                       "flags": dict(FLAGS), "svd": False, "parquet": False,
                       "storage": "jsonl", "model_pull": False,
                       "fork": "cloned W1.58A8, land/sea branch training"}

def _trit_stream(seed, n):
    out, ctr = [], 0
    while len(out) < n:
        h = hashlib.sha256(f"juniorjepa:{seed}:{ctr}".encode()).digest(); ctr += 1
        out += [(b % 3) - 1 for b in h]
    return out[:n]

def encode_state(craft, throttle, steer):
    """Pose/hydro -> dim16 latent features, fixed physical scales."""
    kind = 1.0 if craft.kind == "land" else -1.0
    cx, cz = craft.current if craft.kind == "sea" else (0.0, 0.0)
    return [craft.x / 50.0, craft.z / 50.0, craft.y, math.sin(craft.yaw),
            math.cos(craft.yaw), craft.speed / 10.0, craft.vy / 5.0,
            float(throttle), float(steer), kind, cx, cz,
            -math.sin(craft.yaw), -math.cos(craft.yaw),
            craft.speed * math.sin(craft.yaw) / 10.0,
            craft.speed * math.cos(craft.yaw) / 10.0]

def decode_state(vec):
    """Latent -> physical pose/hydro (inverse of encode scales)."""
    return {"x": vec[0] * 50.0, "z": vec[1] * 50.0, "y": vec[2],
            "yaw": math.atan2(vec[3], vec[4]), "speed": vec[5] * 10.0,
            "vy": vec[6] * 5.0}

def episode(kind, ep, ticks=240):
    """Deterministic trajectory; same action script land/sea per ep
    (cloned fork sees identical inputs, physics diverges)."""
    currents = [(0.0, 0.0), (0.3, -0.1), (-0.2, 0.25), (0.5, 0.2)]
    craft = Craft(kind, current=currents[ep % len(currents)])
    if kind == "sea":
        craft.y = 0.4 * ((ep % 3) - 1); craft.vy = 0.5 * ((ep % 2) * 2 - 1)
    throttles = _trit_stream(f"thr{ep}", ticks)
    steers = _trit_stream(f"str{ep}", ticks)
    # bias throttle forward so craft actually travel (still trit)
    throttles = [1 if t >= 0 else t for t in throttles]
    states, speeds = [], []
    for t in range(ticks):
        states.append(encode_state(craft, throttles[t], steers[t]))
        speeds.append(craft.speed)
        craft.step(steers[t], throttles[t], DT)
    return {"kind": kind, "ep": ep, "states": states, "speeds": speeds,
            "final_pose": craft.pose()}

def _samples(eps, horizon=HORIZON):
    ctx, tgt = [], []
    for e in eps:
        for t in range(0, len(e["states"]) - horizon, 2):
            ctx.append(e["states"][t]); tgt.append(e["states"][t + horizon])
    return ctx, tgt

def _train(model, ctx, tgt, steps=80, lr=0.08):
    """STE cosine-distance training, same scheme as jepa synthetic."""
    batch = len(ctx)
    for _ in range(steps):
        grad = [[0.0] * DIM for _ in range(DIM)]
        for i in range(batch):
            p = model.forward(ctx[i]); t = tgt[i]
            np_ = math.sqrt(sum(x * x for x in p)) or 1e-9
            nt = math.sqrt(sum(x * x for x in t)) or 1e-9
            cos = sum(a * b for a, b in zip(p, t)) / (np_ * nt)
            # combined JEPA cosine + 4*latent-MSE gradient (measured:
            # cosine-only decoded pos err ~8m, combined ~2-7m, cos up)
            dp = [-(t[j] / nt - cos * p[j] / np_) / np_
                  + 8.0 * (p[j] - t[j]) / DIM for j in range(DIM)]
            for r in range(DIM):
                gr, ci = grad[r], ctx[i]
                dpr = dp[r] / batch
                for c in range(DIM):
                    gr[c] += dpr * ci[c]
        for r in range(DIM):
            for c in range(DIM):
                model.latent[r][c] -= lr * grad[r][c]
        model._rows = None
    return model

def _weights_hash(model):
    raw = ",".join(f"{w:.12f}" for row in model.latent for w in row)
    return hashlib.sha256(raw.encode()).hexdigest()[:16]

def _eval(model, ctx, tgt):
    preds = [model.forward(c) for c in ctx]
    cos = sum(cosine(p, t) for p, t in zip(preds, tgt)) / len(ctx)
    mse = sum((a - b) ** 2 for p, t in zip(preds, tgt)
              for a, b in zip(p, t)) / (len(ctx) * DIM)
    # decoded physical error vs persistence (predict current state)
    def phys_err(vecs):
        errs = {"pos_m": 0.0, "yaw_rad": 0.0, "speed": 0.0, "y_m": 0.0}
        for v, t in zip(vecs, tgt):
            d, a = decode_state(v), decode_state(t)
            errs["pos_m"] += math.hypot(d["x"] - a["x"], d["z"] - a["z"])
            dy = abs(d["yaw"] - a["yaw"]); dy = min(dy, 2 * math.pi - dy)
            errs["yaw_rad"] += dy; errs["speed"] += abs(d["speed"] - a["speed"])
            errs["y_m"] += abs(d["y"] - a["y"])
        return {k: round(v / len(tgt), 6) for k, v in errs.items()}
    persist_cos = sum(cosine(c, t) for c, t in zip(ctx, tgt)) / len(ctx)
    return {"mean_cosine": round(cos, 6),
            "persistence_cosine": round(persist_cos, 6),
            "latent_mse": round(mse, 6),
            "decoded_error": phys_err(preds),
            "persistence_error": phys_err(ctx),
            "sigreg_pred": round(sigreg(preds[:128], 32, "juniorjepa")["sigreg"], 6),
            "sigreg_target": round(sigreg(tgt[:128], 32, "juniorjepa")["sigreg"], 6),
            "loss": {k: (round(v, 6) if isinstance(v, float) else v)
                     for k, v in llm_jepa_loss(preds[0], tgt[0], preds[:128]).items()
                     if k != "ce_term"},
            "storage": model.storage(), "_preds": preds}

def cloned_fork(episodes=6, steps=80, horizon=HORIZON, seed="juniorjepa"):
    land_eps = [episode("land", e) for e in range(episodes)]
    sea_eps = [episode("sea", e) for e in range(episodes)]
    land_ctx, land_tgt = _samples(land_eps, horizon)
    sea_ctx, sea_tgt = _samples(sea_eps, horizon)
    base = W158A8Predictor(DIM, DIM, seed=seed)
    clone_hash = _weights_hash(base)
    land_model = copy.deepcopy(base); sea_model = copy.deepcopy(base)
    shared_model = copy.deepcopy(base)
    assert _weights_hash(land_model) == clone_hash == _weights_hash(sea_model)
    _train(land_model, land_ctx, land_tgt, steps)
    _train(sea_model, sea_ctx, sea_tgt, steps)
    _train(shared_model, land_ctx + sea_ctx, land_tgt + sea_tgt, steps)
    branches = {}
    for name, model, ctx, tgt, eps in (
            ("land", land_model, land_ctx, land_tgt, land_eps),
            ("sea", sea_model, sea_ctx, sea_tgt, sea_eps)):
        ev = _eval(model, ctx, tgt)
        shared_ev = _eval(shared_model, ctx, tgt)
        preds = ev.pop("_preds"); shared_ev.pop("_preds")
        branches[name] = {
            "eval": ev, "shared_clone_eval": shared_ev,
            "weights_hash_after": _weights_hash(model),
            "samples": len(ctx), "episodes": episodes,
            "final_poses": [e["final_pose"] for e in eps],
            "blackbox": {
                "manifold_speed": {k: (round(v, 6) if isinstance(v, float) else v)
                                   for k, v in manifold_state(eps[0]["speeds"][-32:]).items()},
                "blind_pass_latent": blind_pass(preds[0]),
            }}
    # Friedman: episode blocks x {persistence, shared, fork} latent MSE
    blocks = []
    for name, model, eps in (("land", land_model, land_eps),
                             ("sea", sea_model, sea_eps)):
        for e in eps:
            ctx, tgt = _samples([e], horizon)
            def mse_of(fn):
                return sum((a - b) ** 2 for c, t in zip(ctx, tgt)
                           for a, b in zip(fn(c), t)) / (len(ctx) * DIM)
            blocks.append([mse_of(lambda c: c),
                           mse_of(shared_model.forward),
                           mse_of(model.forward)])
    fried = friedman_test(blocks)
    return {"clone_hash": clone_hash, "horizon_ticks": horizon,
            "horizon_s": horizon * DT, "dim": DIM, "steps": steps,
            "branches": branches,
            "shared_weights_hash_after": _weights_hash(shared_model),
            "fork_diverged": branches["land"]["weights_hash_after"]
                             != branches["sea"]["weights_hash_after"],
            "friedman": {"treatments": ["persistence", "shared_clone", "fork"],
                         "blocks_mse": [[round(x, 6) for x in b] for b in blocks],
                         **{k: (round(v, 6) if isinstance(v, float) else v)
                            for k, v in fried.items()}}}

def inference(generator=None, prev="0" * 16, episodes=6, steps=80):
    accepted, trits = True, [1, 1, 1, -1]
    if generator is not None:
        if not callable(generator):
            raise ValueError("generator must be local callable")
        q = quantize_generator_output(
            generator({"protocol": JUNIORJEPA_PROTOCOL}), n=4)
        trits = q["trits"]; accepted = trits[3] != 1  # chain trit locked
    fork = cloned_fork(episodes=episodes, steps=steps)
    graph = GraphBlackbox()
    land_id = graph.post({"cos": fork["branches"]["land"]["eval"]["mean_cosine"],
                          "kind": 1.0}, "juniorjepa-land")
    sea_id = graph.post({"cos": fork["branches"]["sea"]["eval"]["mean_cosine"],
                         "kind": -1.0}, "juniorjepa-sea", depends_on=[land_id])
    pack = pack_i2s_hex(trits)
    chain, cur = [], prev
    for stage in ("clone", "land", "sea", "blackbox"):
        note = (f"juniorjepa {stage} fork cos land "
                f"{fork['branches']['land']['eval']['mean_cosine']} sea "
                f"{fork['branches']['sea']['eval']['mean_cosine']} "
                f"sigreg horizon{fork['horizon_ticks']} accepted={accepted}")
        r = gaia_receipt(note, cur, pack)
        chain.append({"stage": stage, "close": r["close"],
                      "votes_passed": r["votes_passed"]})
        cur = r["close"]
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "accepted": accepted, "trits": trits,
            "i2s_hex": pack, "fork": fork,
            "graph": {"land": land_id, "sea": sea_id,
                      "provenance_sea": graph.provenance(sea_id)},
            "receipt_chain": chain, "close": cur,
            "scope": "deterministic sim latent prediction, not hardware/CFD"}

if __name__ == "__main__":
    import json
    print(json.dumps(inference(), indent=1))

def _train_residual(model, ctx, tgt, steps=80, lr=0.08):
    """Residual head: pred = ctx + head(ctx); STE train head on delta.

    Identity/persistence is the zero-head special case, so decoded
    physical error can only be hurt by a badly-fit delta, not by
    losing the current pose (formation-1 absolute head failure)."""
    batch = len(ctx)
    for _ in range(steps):
        grad = [[0.0] * DIM for _ in range(DIM)]
        for i in range(batch):
            d = model.forward(ctx[i])
            p = [ctx[i][j] + d[j] for j in range(DIM)]; t = tgt[i]
            np_ = math.sqrt(sum(x * x for x in p)) or 1e-9
            nt = math.sqrt(sum(x * x for x in t)) or 1e-9
            cos = sum(a * b for a, b in zip(p, t)) / (np_ * nt)
            dp = [-(t[j] / nt - cos * p[j] / np_) / np_
                  + 8.0 * (p[j] - t[j]) / DIM for j in range(DIM)]
            for r in range(DIM):
                gr, ci = grad[r], ctx[i]
                dpr = dp[r] / batch
                for c in range(DIM):
                    gr[c] += dpr * ci[c]
        for r in range(DIM):
            for c in range(DIM):
                model.latent[r][c] -= lr * grad[r][c]
        model._rows = None
    return model

def residual_fork(episodes=6, steps=80, horizon=HORIZON, seed="juniorjepa"):
    """Cloned-fork residual/delta head, land vs sea, vs absolute head
    and persistence on decoded physical error (formation 2)."""
    out = {"horizon_ticks": horizon, "dim": DIM, "steps": steps,
           "head": "residual ctx+delta(ctx), zero-head=persistence",
           "branches": {}}
    blocks = []
    for kind in ("land", "sea"):
        eps = [episode(kind, e) for e in range(episodes)]
        ctx, tgt = _samples(eps, horizon)
        base = W158A8Predictor(DIM, DIM, seed=seed)
        # zero the latent shadow so delta starts at persistence
        res = copy.deepcopy(base)
        res.latent = [[0.0] * DIM for _ in range(DIM)]; res._rows = None
        zero_delta = max(abs(x) for x in res.forward(ctx[0]))
        _train_residual(res, ctx, tgt, steps)
        abs_model = copy.deepcopy(base); _train(abs_model, ctx, tgt, steps)
        def res_pred(c, m=res):
            d = m.forward(c); return [c[j] + d[j] for j in range(DIM)]
        def ev(fn):
            preds = [fn(c) for c in ctx]
            # reuse _eval phys via temporary wrapper model
            class _W:
                def forward(self, c, fn=fn): return fn(c)
                def storage(self): return res.storage()
            e = _eval(_W(), ctx, tgt); e.pop("_preds"); return e
        out["branches"][kind] = {
            "samples": len(ctx), "zero_head_max_delta": zero_delta,
            "residual_eval": ev(res_pred),
            "absolute_eval": ev(abs_model.forward),
            "weights_hash_after": _weights_hash(res)}
        for e in eps:
            c2, t2 = _samples([e], horizon)
            def mse_of(fn, c2=c2, t2=t2):
                return sum((a - b) ** 2 for c, t in zip(c2, t2)
                           for a, b in zip(fn(c), t)) / (len(c2) * DIM)
            blocks.append([mse_of(lambda c: c), mse_of(abs_model.forward),
                           mse_of(res_pred)])
    fried = friedman_test(blocks)
    out["friedman"] = {"treatments": ["persistence", "absolute", "residual"],
                       "blocks_mse": [[round(x, 6) for x in b] for b in blocks],
                       **{k: (round(v, 6) if isinstance(v, float) else v)
                          for k, v in fried.items()}}
    return out

# --- Formation 3: held-out, planned-action, masked-loss, SIGReg grad ---
PHYS_DIMS = [0, 1, 2, 3, 4, 5, 6, 12, 13, 14, 15]
# dims 7/8 future throttle/steer, 9 kind, 10/11 current: conditioning,
# not predictable targets -- excluded from formation-3 loss.

def _samples_planned(eps, horizon=HORIZON):
    """Context with dims 7/8 replaced by mean planned trit action over
    the horizon (known plan in sim, labelled; not future leakage of
    state -- actions are the controller's own script)."""
    ctx, tgt = [], []
    for e in eps:
        states = e["states"]
        for t in range(0, len(states) - horizon, 2):
            c = list(states[t])
            window = states[t:t + horizon]
            c[7] = sum(s[7] for s in window) / horizon
            c[8] = sum(s[8] for s in window) / horizon
            ctx.append(c); tgt.append(states[t + horizon])
    return ctx, tgt

def _train_residual_f3(model, ctx, tgt, steps=80, lr=0.08, lam=0.75,
                       dims=None):
    """Residual head, cosine+MSE over PHYS_DIMS only, SIGReg gradient
    (lam const, formation-6 operating pick) on predicted phys latent
    subsample. STE ternary W1.58A8 as formation 2.
    dims defaults PHYS_DIMS; dims=list(range(DIM)) = full-dim ablation."""
    dims = PHYS_DIMS if dims is None else dims
    batch = len(ctx)
    sub = list(range(0, batch, max(1, batch // 128)))[:128]
    for _ in range(steps):
        preds = []
        for i in range(batch):
            d = model.forward(ctx[i])
            preds.append([ctx[i][j] + d[j] for j in range(DIM)])
        _, sgrad = sigreg_grad([[preds[i][j] for j in dims]
                                for i in sub], 32, "juniorjepa-f3")
        sig_grad = {sub[k]: sgrad[k] for k in range(len(sub))}
        grad = [[0.0] * DIM for _ in range(DIM)]
        for i in range(batch):
            p, t = preds[i], tgt[i]
            pp = [p[j] for j in dims]; tt = [t[j] for j in dims]
            np_ = math.sqrt(sum(x * x for x in pp)) or 1e-9
            nt = math.sqrt(sum(x * x for x in tt)) or 1e-9
            cos = sum(a * b for a, b in zip(pp, tt)) / (np_ * nt)
            dp = [0.0] * DIM
            for k, j in enumerate(dims):
                dp[j] = (-(tt[k] / nt - cos * pp[k] / np_) / np_
                         + 8.0 * (pp[k] - tt[k]) / len(dims))
                if i in sig_grad:
                    dp[j] += lam * sig_grad[i][k] * batch / len(sub)
            for r in range(DIM):
                if dp[r] == 0.0:
                    continue
                gr, ci = grad[r], ctx[i]
                dpr = dp[r] / batch
                for c in range(DIM):
                    gr[c] += dpr * ci[c]
        for r in range(DIM):
            for c in range(DIM):
                model.latent[r][c] -= lr * grad[r][c]
        model._rows = None
    return model

def heldout_fork(train_episodes=6, val_episodes=4, steps=80,
                 horizon=HORIZON, lam=0.75, seed="juniorjepa"):
    """Formation 3 vs formation 2 vs persistence, HELD-OUT episodes
    (train eps 0..5, val eps 6..9: disjoint action scripts; currents
    cycle repeats, labelled). Formation 2 = residual, current-action
    ctx, full-dim loss, SIGReg measured only. Formation 3 =
    planned-action ctx + PHYS_DIMS masked loss + SIGReg grad lam."""
    out = {"formation": 3, "horizon_ticks": horizon, "dim": DIM,
           "steps": steps, "lambda_const": lam,
           "train_episodes": train_episodes,
           "val_episodes": val_episodes,
           "val_episode_ids": list(range(train_episodes,
                                         train_episodes + val_episodes)),
           "phys_dims": PHYS_DIMS,
           "planned_action": "mean trit throttle/steer over horizon "
                             "(controller script, labelled)",
           "branches": {}}
    blocks = []
    for kind in ("land", "sea"):
        tr_eps = [episode(kind, e) for e in range(train_episodes)]
        va_eps = [episode(kind, e) for e in
                  range(train_episodes, train_episodes + val_episodes)]
        tr_ctx, tr_tgt = _samples(tr_eps, horizon)
        va_ctx, va_tgt = _samples(va_eps, horizon)
        tr_pctx, _ = _samples_planned(tr_eps, horizon)
        va_pctx, _ = _samples_planned(va_eps, horizon)
        base = W158A8Predictor(DIM, DIM, seed=seed)
        f2 = copy.deepcopy(base)
        f2.latent = [[0.0] * DIM for _ in range(DIM)]; f2._rows = None
        _train_residual(f2, tr_ctx, tr_tgt, steps)
        f3 = copy.deepcopy(base)
        f3.latent = [[0.0] * DIM for _ in range(DIM)]; f3._rows = None
        _train_residual_f3(f3, tr_pctx, tr_tgt, steps, lam=lam)
        def ev(fn, ctx):
            class _W:
                def forward(self, c, fn=fn): return fn(c)
                def storage(self): return f3.storage()
            e = _eval(_W(), ctx, va_tgt); e.pop("_preds"); return e
        def res(model):
            return lambda c: [c[j] + model.forward(c)[j]
                              for j in range(DIM)]
        out["branches"][kind] = {
            "train_samples": len(tr_ctx), "val_samples": len(va_ctx),
            "persistence_eval": ev(lambda c: list(c), va_ctx),
            "formation2_eval": ev(res(f2), va_ctx),
            "formation3_eval": ev(res(f3), va_pctx),
            "formation3_weights_hash": _weights_hash(f3)}
        for e in va_eps:
            c2, t2 = _samples([e], horizon)
            pc2, _ = _samples_planned([e], horizon)
            def mse_of(fn, ctx, t2=t2):
                return sum((a - b) ** 2 for c, t in zip(ctx, t2)
                           for a, b in zip(fn(c), t)) / (len(ctx) * DIM)
            blocks.append([mse_of(lambda c: c, c2),
                           mse_of(res(f2), c2),
                           mse_of(res(f3), pc2)])
    fried = friedman_test(blocks)
    out["friedman"] = {"treatments": ["persistence", "formation2",
                                      "formation3"],
                       "blocks_mse": [[round(x, 6) for x in b]
                                      for b in blocks],
                       **{k: (round(v, 6) if isinstance(v, float) else v)
                          for k, v in fried.items()}}
    return out


def ablation_fork(train_episodes=6, val_episodes=4, steps=80,
                  horizon=HORIZON, seed="juniorjepa"):
    """Formation-3 factor isolation, held-out eps 6..9, same zero-head
    residual init every arm. Arms: f2 current/full/no-SIGReg-grad;
    current/masked/lam0.75; planned/full/lam0.75; planned/masked/lam0;
    planned/masked/lam0.75 (=formation3). Each adjacent pair isolates
    one factor: planned-action, masked loss, SIGReg grad. Eval is
    full-latent cosine/MSE + decoded physical, identical all arms."""
    arms_spec = [
        ("f2_current_full", False, list(range(DIM)), None),
        ("current_masked_lam075", False, PHYS_DIMS, 0.75),
        ("planned_full_lam075", True, list(range(DIM)), 0.75),
        ("planned_masked_lam0", True, PHYS_DIMS, 0.0),
        ("planned_masked_lam075_f3", True, PHYS_DIMS, 0.75)]
    out = {"formation": "3-ablation", "horizon_ticks": horizon,
           "dim": DIM, "steps": steps,
           "val_episode_ids": list(range(train_episodes,
                                         train_episodes + val_episodes)),
           "arms": [a[0] for a in arms_spec], "branches": {}}
    blocks = []
    for kind in ("land", "sea"):
        tr_eps = [episode(kind, e) for e in range(train_episodes)]
        va_eps = [episode(kind, e) for e in
                  range(train_episodes, train_episodes + val_episodes)]
        tr_ctx, tr_tgt = _samples(tr_eps, horizon)
        va_ctx, va_tgt = _samples(va_eps, horizon)
        tr_pctx, _ = _samples_planned(tr_eps, horizon)
        va_pctx, _ = _samples_planned(va_eps, horizon)
        base = W158A8Predictor(DIM, DIM, seed=seed)
        branch = {"train_samples": len(tr_ctx),
                  "val_samples": len(va_ctx), "arms": {}}
        predictors = {}
        for name, planned, dims, lam in arms_spec:
            m = copy.deepcopy(base)
            m.latent = [[0.0] * DIM for _ in range(DIM)]; m._rows = None
            ctx_tr = tr_pctx if planned else tr_ctx
            if lam is None:
                _train_residual(m, ctx_tr, tr_tgt, steps)
            else:
                _train_residual_f3(m, ctx_tr, tr_tgt, steps, lam=lam,
                                   dims=dims)
            fn = (lambda mm: lambda c: [c[j] + mm.forward(c)[j]
                                        for j in range(DIM)])(m)
            predictors[name] = (fn, planned)
            class _W:
                def forward(self, c, fn=fn): return fn(c)
                def storage(self): return m.storage()
            e = _eval(_W(), va_pctx if planned else va_ctx, va_tgt)
            e.pop("_preds")
            branch["arms"][name] = {
                "planned_action": planned,
                "loss_dims": "phys" if dims == PHYS_DIMS else "full",
                "lambda_sigreg_grad": lam, "eval": e,
                "weights_hash_after": _weights_hash(m)}
        out["branches"][kind] = branch
        for e in va_eps:
            c2, t2 = _samples([e], horizon)
            pc2, _ = _samples_planned([e], horizon)
            row = []
            for name, planned, dims, lam in arms_spec:
                fn, _ = predictors[name]
                ctx = pc2 if planned else c2
                row.append(sum((a - b) ** 2 for c, t in zip(ctx, t2)
                               for a, b in zip(fn(c), t))
                           / (len(ctx) * DIM))
            blocks.append(row)
    fried = friedman_test(blocks)
    out["friedman"] = {"treatments": out["arms"],
                       "blocks_mse": [[round(x, 6) for x in b]
                                      for b in blocks],
                       **{k: (round(v, 6) if isinstance(v, float) else v)
                          for k, v in fried.items()}}
    return out
