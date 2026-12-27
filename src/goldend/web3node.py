# SPDX-License-Identifier: MIT
"""web3node internalized: juniors_trit_side MSB pack/side_commit/rate_step
+ omni_math q_mark/entropy-phase/splash/trajectory (stdlib, SVD mesh
restoration dropped per no-SVD rule, torch/scipy dropped). MSB pack is
labelled export; gaia LSB receipt separate. No chain: mint/socket/
layer_one locked false. Model-agnostic generator legal-gated."""
from __future__ import annotations
import hashlib, math, statistics
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output
_ENC={0:0,1:1,-1:2}; _DEC={0:0,1:1,2:-1}
BRANCHES={"A":(0.90,-1.5,1.5),"B":(0.75,-1.0,1.2),"C":(0.98,-2.5,2.5)}
PHASES=("EARLY_RECOVERY","BULL_MARKET","MARKET_TOP","EARLY_RECESSION",
 "FULL_RECESSION","BEAR_MARKET","LATE_BEAR_MARKET","MARKET_BOTTOM")
WEB3_PROTOCOL={"protocol":PROTOCOL,"rate":RATE,"bind":BIND,"flags":dict(FLAGS),
 "slot":13,"plane":"vault","chain":False,
 "generator":"callable(context)->floats|trits, model_pull=false"}
def msb_pack(trits):
 acc=bits=0; out=bytearray()
 for t in trits:
  if t not in _ENC: raise ValueError("trit must be -1, 0 or 1")
  acc=(acc<<2)|_ENC[t]; bits+=2
  if bits==8: out.append(acc); acc=bits=0
 if bits: out.append(acc<<(8-bits))
 return bytes(out)
def msb_unpack(data,n):
 out=[]
 for b in data:
  for s in (6,4,2,0): out.append(_DEC[(b>>s)&3])
 return out[:n]
def side_commit(prev,pk,text):
 return hashlib.sha256(prev.encode()+pk+text.encode()).hexdigest()[:16]
def rate_step(x): return x*RATE
def quantum_mark(z,cur_vol,base_vol,branch="A"):
 q_thr,z_buy,_=BRANCHES[branch]
 psi=(2*math.pi)**-0.25*math.exp(-(z**2)/4.0)
 delta=max(cur_vol-base_vol,0.0)
 a_hat=delta/max(base_vol,1e-9)+abs(z_buy)*0.1
 q=1.0-math.exp(-(abs(z)*a_hat))
 return {"q_mark":round(q,4),"psi_amplitude":round(psi,4),"horizon":q>=q_thr}
def entropy_phase(prices,velocity,mean_v,mean_a):
 def pstdev(xs): return statistics.pstdev(xs) if len(xs)>1 else 0.0
 ent=pstdev(prices[-10:])*pstdev(velocity)
 theta=math.atan2(mean_v,mean_a)
 if theta<0: theta+=2*math.pi
 idx=min(int(theta/(math.pi/4)),7)
 return ent,PHASES[idx],idx
def trajectory_matrix(prices):
 L=len(prices); M=min(40,L//2)
 if L>M+10: return [list(prices[i:i+M]) for i in range(L-M+1)]
 diffs=[0.0]+[prices[i]-prices[i-1] for i in range(1,L)]
 return [[p,d] for p,d in zip(prices,diffs)]
def liquidity_splash(volumes,velocities,rvol=None):
 if len(volumes)<5: return {"splash_ratio":0.0,"viscosity":0.0}
 impact=volumes[-1]*abs(velocities[-1])
 if rvol: impact*=rvol[-1]+1e-9
 mean=sum(volumes)/len(volumes)
 tail=volumes[-5:]
 visc=statistics.pstdev(tail)/(sum(tail)/len(tail)+1e-9)
 return {"splash_ratio":impact/(mean+1e-9),"viscosity":visc}
def inference(trits=(1,0,-1,-1,1,0,1),z=1.6463,cur_vol=0.30,base_vol=0.20,prev="0"*16):
 pk=msb_pack(list(trits)); commit=side_commit(prev,pk,"juniors")
 q=quantum_mark(z,cur_vol,base_vol)
 gaia=pack_i2s_hex(list(trits))
 note=f"web3node msb={pk.hex()} commit={commit} q={q['q_mark']} chain=false"
 return {"msb_hex":pk.hex(),"gaia_hex":gaia,"commit":commit,"q":q,
  "rate_step":rate_step(1.0),"receipt":gaia_receipt(note,prev,gaia)}
def generate_side(generator,prev="0"*16):
 """4 trits (side,commit,rate,chain); chain trit +1 never legal."""
 if not callable(generator): raise ValueError("generator must be a local callable")
 q=quantize_generator_output(generator({"protocol":WEB3_PROTOCOL}),n=4)
 t=q["trits"]; legal=t[3]!=1
 note=f"web3node generate trits={t} legal={legal} mint=false socket=false"
 return {"accepted":legal,"trits":t,"i2s_hex":q["i2s_hex"],
  "receipt":gaia_receipt(note,prev,q["i2s_hex"])}

def scaling_rail(label="4B",generator=None,prev="0"*16):
    """Web3 rail flip: scale config + side_commit, chain locked false."""
    from .scaling import flip
    f=flip(label,generator=generator,prev=prev)
    pk=msb_pack(f["trits"]); commit=side_commit(prev,pk,f"scaling:{label}")
    return {"accepted":f["accepted"],"label":label,"msb_hex":pk.hex(),
            "gaia_hex":f["i2s_hex"],"commit":commit,"budget":f["budget"],
            "tile":f["tile"],"chain":False,"receipt":f["receipt"]}

# --- SovereignEngine / event-horizon fold / kinematic meteor -------------
# Notion sovereign node formalized: velocity/accel/z mesh fold, vol/efficiency,
# 8-phase, swarm AttnRes; Cloud event-horizon folds = 7-in polarity mesh
# projection + kinematic meteor seeded random-bias accel. Trit deterministic,
# seeded hash-chain PRNG (no random module state), no SVD, chain locked.
from .core import junior_absmean as _absmean
_PHI = 1.618033988749895
def _seeded_trits(seed, n):
    """Deterministic trit stream: sha256(seed:i) bytes -> trits in {-1,0,1}."""
    out, i = [], 0
    while len(out) < n:
        d = hashlib.sha256(f"{seed}:{i}".encode()).digest(); i += 1
        out += [(b % 3) - 1 for b in d]
    return out[:n]
def sovereign_state(prices, volumes=None):
    """Velocity/accel/z/vol/efficiency/8-phase from a price series."""
    p = [float(x) for x in prices]
    if len(p) < 4: raise ValueError("need >=4 prices")
    if any(not math.isfinite(x) or x <= 0 for x in p): raise ValueError("prices positive finite")
    vel = [p[i] - p[i-1] for i in range(1, len(p))]
    acc = [vel[i] - vel[i-1] for i in range(1, len(vel))]
    rets = [vel[i] / p[i] for i in range(len(vel))]
    mu = statistics.fmean(rets); sd = statistics.pstdev(rets) or 1e-12
    z = (rets[-1] - mu) / sd
    vols = [float(v) for v in volumes] if volumes else [1.0] * len(p)
    cur_vol = statistics.fmean(vols[-5:]); base_vol = statistics.fmean(vols) or 1e-12
    path = sum(abs(v) for v in vel)
    eff = abs(p[-1] - p[0]) / path if path else 0.0  # Kaufman efficiency
    ent, phase, idx = entropy_phase(p, vel, statistics.fmean(vel), statistics.fmean(acc))
    return {"velocity": vel[-1], "accel": acc[-1], "z": z, "cur_vol": cur_vol,
            "base_vol": base_vol, "vol_ratio": cur_vol / base_vol,
            "efficiency": eff, "entropy": ent, "phase": phase, "phase_idx": idx,
            "q": quantum_mark(z, cur_vol / base_vol, 1.0)}
def polarity_mesh_project(features):
    """7-in polarity mesh: cyclic-shift projections with golden polarity,
    junior_absmean-quantized to 7 trits; AttnRes trit weights 2^trit."""
    f = [float(x) for x in features]
    if len(f) != 7: raise ValueError("7-in polarity mesh needs exactly 7 features")
    if any(not math.isfinite(x) for x in f): raise ValueError("features finite")
    proj = []
    for node in range(7):
        s = 0.0
        for k in range(7):
            pol = 1.0 if ((node * (k + 1)) % 3) else -1.0
            s += pol * f[(k + node) % 7] / (1.0 + 0.1 * k)
        proj.append(s)
    q = _absmean(proj); trits = q["trits"]
    raw = [2.0 ** t for t in trits]; tot = sum(raw)
    attn = [round(w / tot, 6) for w in raw]  # swarm AttnRes, softmax-free
    fold = sum(a * t for a, t in zip(attn, trits))
    return {"projections": [round(x, 6) for x in proj], "trits": trits,
            "i2s_hex": q["i2s_hex"], "attn_res": attn, "fold_score": round(fold, 6),
            "polarity": 1 if fold > 0.05 else -1 if fold < -0.05 else 0}
def event_horizon_fold(prices, volumes=None, prev="0"*16):
    """Fold sovereign state through 7-in polarity mesh; horizon when q_mark
    crosses branch-A threshold or |z|>=2. Receipt-sealed, chain=false."""
    st = sovereign_state(prices, volumes)
    feats = [st["velocity"], st["accel"], st["z"], st["vol_ratio"] - 1.0,
             st["efficiency"] - 0.5, st["phase_idx"] / 7.0 - 0.5,
             st["entropy"]]
    mesh = polarity_mesh_project(feats)
    horizon = bool(st["q"]["horizon"] or abs(st["z"]) >= 2.0)
    signal = mesh["polarity"] if horizon else 0
    note = (f"event horizon fold z={st['z']:.4f} q={st['q']['q_mark']} "
            f"phase={st['phase']} fold={mesh['fold_score']} horizon={horizon}")
    return {"state": {k: (round(v, 6) if isinstance(v, float) else v)
                      for k, v in st.items() if k != "q"},
            "q": st["q"], "features": [round(x, 6) for x in feats], "mesh": mesh,
            "horizon": horizon, "signal": signal, "chain": False,
            "receipt": gaia_receipt(note, prev, mesh["i2s_hex"])}
def kinematic_meteor(seed="meteor", steps=60, bias=1, gravity=0.35, drag=0.02,
                     v0=8.0, horizon_r=4.0):
    """Seeded meteor: accel = bias*gravity + trit_stream*0.5*gravity,
    drag quadratic; capture when radius<=horizon_r (event horizon)."""
    if bias not in (-1, 0, 1): raise ValueError("bias trit")
    if steps < 1 or steps > 3600: raise ValueError("steps 1..3600")
    trits = _seeded_trits(seed, steps)
    x, v, captured, traj = 20.0, -abs(float(v0)), None, []
    for t in range(steps):
        a = bias * gravity + trits[t] * 0.5 * gravity - drag * v * abs(v) * 0.01
        v += a; x += v * 0.1
        traj.append(round(x, 6))
        if abs(x) <= horizon_r and captured is None: captured = t
    pack = pack_i2s_hex(trits[:64])
    note = f"kinematic meteor seed={seed} steps={steps} bias={bias} captured={captured}"
    return {"seed": str(seed), "steps": steps, "bias": bias, "trits": trits,
            "final_x": round(x, 6), "final_v": round(v, 6),
            "captured_tick": captured, "trajectory": traj, "i2s_hex": pack,
            "receipt": gaia_receipt(note, "0"*16, pack)}
def backtest_synthetic(seed="synthetic", n=240, prev="0"*16):
    """Seeded synthetic regime series; fold signal held 1 step, paper only.
    Deterministic: same seed -> identical pnl/hits/close."""
    trits = _seeded_trits(seed, n)
    prices, vols, p = [100.0], [1.0], 100.0
    for t in range(n):
        regime = 0.0015 if (t // 60) % 2 == 0 else -0.0012
        r = regime + trits[t] * 0.004 + 0.002 * math.sin(t / 9.0)
        p *= (1.0 + r); prices.append(p); vols.append(1.0 + abs(trits[t]) * 0.7)
    pnl = bh = hits = trades = 0.0
    for t in range(20, n - 1):
        sig = event_horizon_fold(prices[:t+1], vols[:t+1])["signal"]
        nxt = prices[t+2] / prices[t+1] - 1.0
        bh += nxt
        if sig:
            trades += 1; pnl += sig * nxt; hits += 1 if sig * nxt > 0 else 0
    meteor = kinematic_meteor(seed=seed, steps=60, bias=1)
    note = f"backtest synthetic seed={seed} pnl={pnl:.6f} trades={int(trades)} paper=true"
    pack = pack_i2s_hex(trits[:64])
    return {"seed": str(seed), "n": n, "pnl": round(pnl, 6), "buy_hold": round(bh, 6),
            "trades": int(trades), "hit_rate": round(hits / trades, 4) if trades else 0.0,
            "meteor_captured_tick": meteor["captured_tick"], "paper": True,
            "broker": False, "chain": False,
            "receipt": gaia_receipt(note, prev, pack)}
