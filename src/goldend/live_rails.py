# SPDX-License-Identifier: MIT
"""Goldend internalization of live JuniorHome antigravity-carbon rails (227d21aa).

Parity targets (read-only audit, no merge): backend_manifold_rail, sov_pio_rail,
sovereign_execution_bus, universal_asset_atml_rail, vision_text_engine,
ports/goldend_compute_bus. Trit compute only, no SVD, model-agnostic generator
callable(context)->floats|trits legal-gated/rejected-not-repaired, flags false.
"""
from __future__ import annotations
import hashlib, math
from collections import deque
from typing import Any, Callable, Dict, List, Sequence
from .core import PROTOCOL, RATE, BIND, FLAGS, junior_absmean, pack_i2s_hex, canonical_close, flagstaff_votes, ham_pq

LIVE_MAIN="227d21aa5a37c604fbbee566359374995b53c98e"; LOCAL_HEAD="e8da99c793db2df26e0b503edec2765ac95fe801"
RAILS=("backend_manifold","sov_pio","sovereign_bus","universal_asset_atml","vision_text","goldend_compute_bus")
HALT_PACKET="0x"+("0"*40)

def _receipt(note,pack_hex,prev="live227d"):
    votes=flagstaff_votes(note,prev,bytes.fromhex(pack_hex) if pack_hex else b"")
    return {"protocol":PROTOCOL,"rate":RATE,"bind":BIND,"flags":dict(FLAGS),"votes":votes,
            "ok":all(votes.values()),"close":canonical_close(prev,pack_hex,note),"live_main":LIVE_MAIN}

def _gen_trits(generator,context,n=8):
    if generator is None: return None
    out=list(generator(context))
    if out and all(isinstance(v,int) and v in (-1,0,1) for v in out): trits=out
    else: trits=junior_absmean([float(v) for v in out])["trits"]
    return (trits+[0]*n)[:n]

def backend_manifold(signal,workload="inference",temp_c=49.0,generator=None):
    """BackendRouter x ternary manifold: thermal route + 32-trit fold, Betti-lite b0."""
    backend="cpu_t0" if temp_c>=72 else "local_t1"  # THERMAL_GUARD sheds, never cloud
    pk=junior_absmean(list(signal)[:32]+[0.0]*max(0,32-len(list(signal))))
    trits=pk["trits"]; b0=1+sum(1 for a,b in zip(trits,trits[1:]) if a!=0 and b==0)
    gen=_gen_trits(generator,{"rail":"backend_manifold","workload":workload})
    if gen is not None and gen[0]==1 and temp_c>=84: return {"ok":False,"rejected":"thermal_survival","backend":backend}
    r=_receipt(f"live rail backend_manifold {backend} b0={b0}",pk["i2s_hex"])
    return {"ok":r["ok"],"backend":backend,"workload":workload,"model_pull":False,"b0":b0,
            "i2s_hex":pk["i2s_hex"],"i2s_hex_ms":pk["i2s_hex_ms"],"scale":pk["scale"],"receipt":r}

def sov_pio(imu=(0,0,0),sip_puff_kpa=0.0,gaze=(0,0),domain="hmi_assistive",generator=None):
    """Sov.PIO fusion: EMA-free deterministic damp, jerk+gaze halt, HID never on equity."""
    if domain.lower() in ("equity","stock","broker","trade"):
        return {"ok":False,"blocked":"hid_on_equity_forbidden","hid_on_equity":False,"probe_only":True}
    jerk=math.sqrt(sum(float(v)**2 for v in imu)); halt=jerk>9.0 and gaze[1]>0.9
    sig=[imu[0],imu[1],imu[2],sip_puff_kpa,gaze[0],gaze[1],jerk,0.0]
    pk=junior_absmean(sig)
    gen=_gen_trits(generator,{"rail":"sov_pio","halt":halt})
    if halt and gen is not None and gen[0]==1: return {"ok":False,"rejected":"halt_override","packet":HALT_PACKET}
    r=_receipt(f"live rail sov_pio halt={halt} jerk={jerk:.3f}",pk["i2s_hex"])
    return {"ok":r["ok"],"halt":halt,"packet":HALT_PACKET if halt else "EXEC:"+pk["i2s_hex"],
            "probe_only":True,"hid_on_equity":False,"i2s_hex":pk["i2s_hex"],"receipt":r}

class SovereignBus:
    """Fast compute ring cap256 vs batched consensus flush; JSONL/SQLite-WAL parity, parquet false."""
    def __init__(self,ring_cap=256,prev="6bcc5991f8dd432f"):
        self.ring=deque(maxlen=max(8,int(ring_cap))); self.tip=prev; self.submitted=0; self.parquet=False
    def submit(self,signal):
        pk=junior_absmean(list(signal)); frame={"i2s_hex":pk["i2s_hex"],"scale":pk["scale"],"n":pk["n"]}
        self.ring.append(frame); self.submitted+=1; return frame
    def flush(self):
        frames=list(self.ring); self.ring.clear()
        blob="".join(f["i2s_hex"] for f in frames)
        self.tip=canonical_close(self.tip,hashlib.sha256(blob.encode()).hexdigest()[:16],
                                 f"sovereign bus flush n={len(frames)} parquet=false")
        return {"ok":True,"flushed":len(frames),"tip":self.tip,"parquet":False,"submitted":self.submitted}

def universal_asset(depth,spread,imbalance,generator=None):
    """ATML/liquidity manifold: order-book trits, paper-only risk gate, mint/broker false."""
    pk=junior_absmean([depth,spread,imbalance,depth-spread,imbalance*depth,0,0,0])
    gen=_gen_trits(generator,{"rail":"universal_asset"})
    if gen is not None and (gen[1]==1 or gen[2]==1):  # mint/submit trits never +1
        return {"ok":False,"rejected":"mint_submit_forbidden","paper_only":True,"mint":False,"broker":False}
    r=_receipt(f"live rail universal_asset paper i2s={pk['i2s_hex']}",pk["i2s_hex"])
    return {"ok":r["ok"],"paper_only":True,"mint":False,"broker":False,"pool":"held",
            "hid_on_equity":False,"i2s_hex":pk["i2s_hex"],"receipt":r}

def vision_text(grid,tag_trits,generator=None):
    """Vision quantizer: multiplier-light spatial diffs -> 32 trits, ham vs tag."""
    rows=[[float(v) for v in row] for row in grid] or [[0.0]]
    flat=[v for row in rows for v in row]
    diffs=[flat[i+1]-flat[i] for i in range(len(flat)-1)] or [0.0]
    desc=(diffs+flat+[0.0]*32)[:32]; pk=junior_absmean(desc)
    tag=junior_absmean(list(tag_trits)+[0]*max(0,32-len(list(tag_trits))))
    gen=_gen_trits(generator,{"rail":"vision_text"})
    if gen is not None and gen[0]==1 and ham_pq(pk,tag)>48:
        return {"ok":False,"rejected":"tag_ham_too_far","ham":ham_pq(pk,tag)}
    r=_receipt(f"live rail vision_text ham={ham_pq(pk,tag)}",pk["i2s_hex"])
    return {"ok":r["ok"],"model_pull":False,"ham":ham_pq(pk,tag),"i2s_hex":pk["i2s_hex"],"receipt":r}

def compute_bus(frame):
    """Goldend 6-runtime bus filters: schema/quant-lock/land-sea fail-closed."""
    schema=frame.get("schema","junior://osai/gaia.system")
    if schema not in ("junior://osai/gaia.system","junior://osai/golden","junior://omega/job"):
        return {"ok":False,"rejected":"schema"}
    if frame.get("private") and not frame.get("consent"): return {"ok":False,"rejected":"private_unconsented"}
    if frame.get("area")=="external_cloud": return {"ok":False,"rejected":"external_unmediated"}
    hhmm=frame.get("hhmm","12:00")
    if frame.get("area")=="stock" and "07:05"<=hhmm<="09:05" and frame.get("action")=="trade":
        return {"ok":False,"rejected":"quant_lock_0705_0905_et","paper_only":True}
    pk=junior_absmean([float(v) for v in frame.get("signal",[1,-1,0,1])])
    r=_receipt(f"live rail compute_bus area={frame.get('area','os')}",pk["i2s_hex"])
    return {"ok":r["ok"],"runtimes":["vault","media","notes","stock","cad","os"],
            "partition":{"land":9,"sea":6,"land_x_sea":7},"i2s_hex":pk["i2s_hex"],"receipt":r}

def inference(generator=None):
    """All six live rails, one receipt each; deterministic."""
    bus=SovereignBus(); bus.submit([1,-2,3,0.5]); flushed=bus.flush()
    out={"backend_manifold":backend_manifold([((i*5+3)%11-5)*0.35 for i in range(32)],generator=generator),
         "sov_pio":sov_pio((0.1,0.2,0.0),0.5,(0.0,0.0),generator=generator),
         "sovereign_bus":flushed,
         "universal_asset":universal_asset(100.0,0.5,0.2,generator=generator),
         "vision_text":vision_text([[0,1,2],[3,4,5]],[1,0,-1,0],generator=generator),
         "goldend_compute_bus":compute_bus({"area":"cad","signal":[1,-1,0,1]})}
    out["ok"]=all(v.get("ok") for v in out.values()); out["live_main"]=LIVE_MAIN; out["local_head"]=LOCAL_HEAD
    return out
