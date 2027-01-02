# SPDX-License-Identifier: MIT
"""narwhal309 - full script, canonical spelling narwhal
(both spellings clean on Cloud side, code uses narwhal).
Sparse single-anchor touch points on
dim64 rows. Flash pts yesterday, narwhals today: one
tusk, one touch. Touch once etches anchor+ring,
retouch recalls the layer reading one cell instead of
rescanning the body. FieldCore rings classify by gate
margin outside any phase pass; phase is a derived
descriptor label decide never reads. Weights enter as
context (gamma ledger, mount receipt, custody dials),
never identity. Synthetic labelled, weights_absent,
train=false, sealed flags false, JUNIOR_SVD=0.
Descriptive/paper, operator responsible. Staged only,
destined goldend on Cloud's word."""
from __future__ import annotations
import hashlib, json
SCHEMA="juniorcloud-narwhal/1"
SPELLING="narwhal"
EFFICIENCY_MILLI=3820  # 3.820x cells, synthetic bench308
DIM=64; GATE=-320; MAX_STEPS=64; JUNIOR_SVD=0
FLAGS={"mint":False,"socket":False,"fetch":False,
 "model_pull":False,"ue5_launch":False,"ml_kem":False,
 "train":False,"weights_present":False,"server":False,
 "bind":False,"spawn":False,"automated_git":False,
 "advice":False,"executed":False,"silent_deny":False,
 "git":False,"push":False,"promoted":False}
OPS=("touch","recall","ring","weights","status","note")
REFUSED=("train","fetch","socket","model_pull","ue5_launch",
 "mint","actuate","push","git","delete","share","bind",
 "spawn","advice","server","generate")
RINGS=("etched","photon","held")
def junior_absmean(row):
    vals=[abs(int(v)) for v in row]; n=len(vals)
    if n==0: return []
    cap=sorted(vals)[((n-1)*95)//100]
    total=sum(min(v,cap) for v in vals)
    if total==0: return [0]*n
    return [(1 if v>0 else -1) if 2*min(abs(v),cap)*n>total else 0
            for v in row]
def gamma_ledger(row):
    """Exact integer gamma context: (sum_capped, n),
    never averaged gammas."""
    vals=[abs(int(v)) for v in row]; n=len(vals)
    if n==0: return {"sum_capped":0,"n":0,"gamma_milli":0}
    cap=sorted(vals)[((n-1)*95)//100]
    total=sum(min(v,cap) for v in vals)
    return {"sum_capped":total,"n":n,
            "gamma_milli":(total*1000)//n if n else 0}
def pack_gaia(trits):
    out=0
    for i,t in enumerate(trits):
        if t not in (-1,0,1): raise ValueError("trit")
        out|=({0:0,1:1,-1:2}[t])<<(2*i)
    return out
def pack_ms(trits):
    out=0
    for i,t in enumerate(trits):
        if t not in (-1,0,1): raise ValueError("trit")
        out|=({-1:0,0:1,1:2}[t])<<(2*i)
    return out
def score(a,b,mask=None):
    if len(a)!=DIM or len(b)!=DIM: raise ValueError("dim64")
    if mask is None: mask=[1]*DIM
    if len(mask)!=DIM: raise ValueError("mask dim64")
    agree=opp=zero=0
    for x,y,m in zip(a,b,mask):
        if not m: continue
        if x==y and x!=0: agree+=1
        elif x==-y and x!=0: opp+=1
        else: zero+=1
    return 11*agree-29*opp-9*zero
def ring_classify(margin,phase=None):
    """FieldCore ring by gate margin only. Phase is a
    derived descriptor label; decide never reads it."""
    if margin>0: return "etched"
    if margin==0: return "photon"
    return "held"
def anchor(row,mask=None):
    """Single sparse touch point: present cell of max
    magnitude, tie lowest index. Absent (mask 0) is
    never measured as zero. Returns None if no present
    nonzero cell."""
    if len(row)!=DIM: raise ValueError("dim64")
    if mask is None: mask=[1]*DIM
    if len(mask)!=DIM: raise ValueError("mask dim64")
    best=None
    for i,(v,m) in enumerate(zip(row,mask)):
        if not m or v==0: continue
        if best is None or abs(v)>abs(row[best]): best=i
    return best
def touch(row,mask=None,ref=None):
    """Touch once: scan present cells, etch anchor,
    sign, ring vs ref (default self). cells_read is
    the present count actually scanned."""
    if mask is None: mask=[1]*DIM
    present=sum(1 for m in mask if m)
    a=anchor(row,mask)
    if a is None:
        return {"anchor":None,"sign":0,"ring":"held",
                "margin":GATE,"cells_read":present,
                "present":present,"etched":False}
    trits=junior_absmean(row)
    s=score(trits,ref if ref is not None else trits,mask)
    margin=s-GATE
    return {"anchor":a,"sign":1 if row[a]>0 else -1,
            "ring":ring_classify(margin),"score":s,
            "margin":margin,"cells_read":present,
            "present":present,
            "etched":margin>0,"photon":margin==0}
def recall(row,receipt):
    """Retouch: read only the etched anchor cell.
    Same sign recalls the layer; flipped/absent sign
    is a new layer, held, never silently etched."""
    a=receipt.get("anchor")
    if a is None or not (0<=a<DIM):
        return {"recalled":False,"ring":"held","cells_read":0,
                "reason":"no anchor etched"}
    sign=1 if row[a]>0 else (-1 if row[a]<0 else 0)
    ok=sign==receipt.get("sign") and sign!=0
    return {"recalled":ok,"anchor":a,"sign":sign,
            "ring":receipt.get("ring","held") if ok else "held",
            "cells_read":1}
def weights_context(row,mount="absent",custody=None):
    """Weights as context around the body: gamma
    ledger, mount state, custody dials. Loaded-etched
    only on exact receipt; absent stays held."""
    if mount not in ("absent","mounted_unloaded","loaded_etched"):
        raise ValueError("mount state")
    return {"gamma":gamma_ledger(row),"mount":mount,
            "weights_absent":mount=="absent",
            "custody":custody or {"template_copy_milli":474,
                "run003_milli":393,"promotion_held":True,
                "source_cap_milli":500},
            "identity_from_weights":False}
def inventory():
    return {"schema":SCHEMA,"dim":DIM,"gate":GATE,
     "rings":list(RINGS),"ops":list(OPS),
     "anchor":"single present max-magnitude, tie lowest",
     "recall_cells":1,"rescan_cells":DIM,
     "phase_decides":False,"weights_absent":True,
     "spelling":SPELLING,"efficiency_milli":EFFICIENCY_MILLI,
     "train":False,"synthetic":True,"junior_svd":JUNIOR_SVD,
     "flags":dict(FLAGS),"git":False}
def _check_clean(obj):
    if isinstance(obj,dict):
        for k,v in obj.items():
            if k in ("personal","legal_name","places"):
                raise ValueError("personal key")
            _check_clean(v)
    elif isinstance(obj,(list,tuple)):
        for v in obj: _check_clean(v)
    elif isinstance(obj,float):
        raise ValueError("float refused")
def script(steps):
    if not isinstance(steps,(list,tuple)) or len(steps)>MAX_STEPS:
        raise ValueError("bounded steps")
    for st in steps:
        if not isinstance(st,dict): raise ValueError("step dict")
        _check_clean(st)
        op=st.get("op")
        if op in REFUSED: raise ValueError(f"refused op {op}")
        if op not in OPS: raise ValueError(f"unknown op {op}")
    receipts=[]; deny_log=[]; prev="0"*16
    etched=photon=held=0; layers={}
    for st in steps:
        op=st["op"]; rec={"op":op,"prev":prev}
        if op=="touch":
            row=list(st.get("row",[1000]+[0]*(DIM-1)))
            mask=st.get("mask")
            t=touch(row,mask)
            rec.update(t)
            if t["anchor"] is None:
                d={"path":"touch.anchor",
                   "reason":"no present nonzero cell"}
                deny_log.append(d); rec.update(allow=False,**d)
                held+=1
            else:
                layers.setdefault(t["anchor"],[]).append(t)
                rec["layer_depth"]=len(layers[t["anchor"]])
                if t["ring"]=="etched": etched+=1
                elif t["ring"]=="photon": photon+=1
                else: held+=1
        elif op=="recall":
            row=list(st.get("row",[1000]+[0]*(DIM-1)))
            a=st.get("anchor")
            base=(layers.get(a) or [{"anchor":a,
                "sign":st.get("sign",1),"ring":"etched"}])[-1]
            r=recall(row,base); rec.update(r)
            if r["recalled"]:
                etched+=1; rec["layer_depth"]=len(layers.get(a,[]))
            else:
                d={"path":f"recall.{a}",
                   "reason":r.get("reason","sign flipped or absent")}
                deny_log.append(d); rec.update(allow=False,**d)
                held+=1
        elif op=="ring":
            margin=int(st.get("margin",0))
            rec.update(margin=margin,
                ring=ring_classify(margin,st.get("phase")),
                phase=st.get("phase"),phase_decides=False)
            if margin>0: etched+=1
            elif margin==0: photon+=1
            else: held+=1
        elif op=="weights":
            row=list(st.get("row",[1000]*DIM))
            rec.update(weights_context(row,
                st.get("mount","absent")))
            if rec["weights_absent"]: held+=1
            else: etched+=1
        elif op=="status":
            rec.update(weights_absent=True,train=False,spelling=SPELLING,
                efficiency_milli=EFFICIENCY_MILLI,synthetic=True,
                layers=sum(len(v) for v in layers.values()),git=False); etched+=1
        else:
            rec.update(note=str(st.get("note",""))[:120])
            etched+=1
        blob=json.dumps(rec,sort_keys=True,
            separators=(",",":")).encode()
        rec["close"]=hashlib.sha256(blob).hexdigest()[:16]
        prev=rec["close"]; receipts.append(rec)
    return {"receipts":receipts,"etched":etched,"photon":photon,
     "held":held,"denominator":len(steps),"deny_log":deny_log,
     "silent_deny":0,"weights_absent":True,"train":False,
     "close":prev,"flags":dict(FLAGS)}
def _synthetic_row(i):
    # deterministic synthetic milli row, labelled as such
    return [((i*31+j*17)%2001)-1000 if (i+j)%3 else 0
            for j in range(DIM)]
def bench(n=400,passes=4):
    """Efficiency: per body, first touch scans present
    cells, each recall pass reads 1 anchor cell; full
    rescan reads DIM every pass. Denominator kept."""
    etched=photon=held=0; touch_cells=0; recalled=0
    for i in range(n):
        row=_synthetic_row(i)
        t=touch(row); touch_cells+=t["cells_read"]
        if t["ring"]=="etched": etched+=1
        elif t["ring"]=="photon": photon+=1
        else: held+=1
        for _ in range(passes-1):
            r=recall(row,t); touch_cells+=r["cells_read"]
            if r["recalled"]: recalled+=1
    rescan_cells=n*passes*DIM
    steps=[{"op":"touch"},{"op":"recall","anchor":0},
     {"op":"ring","margin":40},{"op":"ring","margin":0},
     {"op":"ring","margin":-9},{"op":"weights"},
     {"op":"status"},{"op":"note","note":"narwhal touch"}]
    r=script(steps)
    rec=dict(inventory(),n=n,passes=passes,etched=etched,
        photon=photon,held=held,denominator=n,
        recalled=recalled,recall_denominator=n*(passes-1),
        touch_cells=touch_cells,rescan_cells=rescan_cells,
        saved_cells=rescan_cells-touch_cells,
        efficiency_milli=(rescan_cells*1000)//touch_cells
            if touch_cells else 0,
        script_etched=r["etched"],script_photon=r["photon"],
        script_held=r["held"],
        script_denominator=r["denominator"],
        deny_logged=len(r["deny_log"]),silent_deny=0)
    blob=json.dumps(rec,sort_keys=True,
        separators=(",",":")).encode()
    rec["close"]=hashlib.sha256(blob).hexdigest()[:16]
    return rec
if __name__=="__main__":
    print(json.dumps(bench(),sort_keys=True))
