# SPDX-License-Identifier: MIT
"""shoretool - full script shore tooling from
public architecture only: shoreline route trees,
overlay mount, loader fail-closed, custody dials,
gate-320, shorearch. Public label
shore-inference-run/1. Weights absent, train=false,
sealed flags false, loopback rate 0.05,
JUNIOR_SVD=0. Descriptive/paper, operator
responsible."""
from __future__ import annotations
import hashlib, json
SCHEMA="juniorcloud-shoretool/1"
PUBLIC_LABEL="shore-inference-run/1"
DIM=64; GATE=-320; LOOPBACK="127.0.0.1"; RATE_MILLI=50
JUNIOR_SVD=0; MAX_STEPS=64; MAX_TEXT=4096; MAX_TOKENS=512
FLAGS={"mint":False,"socket":False,"fetch":False,
 "model_pull":False,"ue5_launch":False,"ml_kem":False,
 "train":False,"weights_present":False,"server":False,
 "bind":False,"spawn":False,"automated_git":False,
 "advice":False,"executed":False,"silent_deny":False,
 "git":False,"push":False,"promoted":False,
 "private_repo_read":False,"private_repo_copied":False}
TREES=("registry","planes","rails","dyno_ops",
 "land_sea_goldend","mcp_catalog","gate_paths")
ROUTE_BASE={"trees":7,"nodes":98,"edges":91,"etched":202,
 "photon":0,"passed":582,"denominator":784,"margin":40,
 "float_bytes":25088,"trit_bytes":1568}
MOUNT_STATES=("absent_held","mounted_unloaded","loaded_etched")
CUSTODY={"template_copy_milli":474,"run003_milli":393,
 "promotion":"held","clean_records":676,
 "source_share_milli":588,"source_cap_milli":500,
 "cap_pass":False,"adopted":False,"train":False}
OPS=("tokenize","quant","route","mount","custody",
 "eval","ledger","status","note")
REFUSED=("train","fetch","socket","model_pull","ue5_launch",
 "mint","actuate","push","git","delete","share","bind",
 "spawn","advice","read_private","copy_private","generate")
def junior_absmean(row):
    vals=[abs(int(v)) for v in row]; n=len(vals)
    if n==0: return []
    cap=sorted(vals)[((n-1)*95)//100]
    total=sum(min(v,cap) for v in vals)
    if total==0: return [0]*n
    return [(1 if v>0 else -1) if 2*min(abs(v),cap)*n>total else 0
            for v in row]
def pack_gaia(trits):
    out=0
    for i,t in enumerate(trits):
        if t not in (-1,0,1): raise ValueError("trit")
        out|=({0:0,1:1,-1:2}[t])<<(2*i)
    return out
def pack_ms(trits):
    # MS boundary only: -1->00 0->01 +1->10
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
        if not m: continue  # absent never measured as zero
        if x==y and x!=0: agree+=1
        elif x==-y and x!=0: opp+=1
        else: zero+=1
    return 11*agree-29*opp-9*zero
def tokenize(text):
    if not isinstance(text,str): raise ValueError("text str")
    if len(text)>MAX_TEXT: raise ValueError("bounded text")
    words=text.lower().split()[:MAX_TOKENS]
    ids=[]; row=[0]*DIM; mask=[0]*DIM
    for w in words:
        h=hashlib.sha256(w.encode()).digest()
        tid=int.from_bytes(h[:4],"little")%100000
        ids.append(tid)
        lane=h[4]%DIM; sign=1 if h[5]%2==0 else -1
        row[lane]+=sign*1000; mask[lane]=1
    return {"tokens":len(ids),"ids_head":ids[:8],
     "row_milli":row,"present_mask":mask,
     "present":sum(mask),"dim":DIM}
def mount_state(manifest_ok=False,votes=0,injected=None,expected=None):
    if injected is not None and expected is not None:
        return "loaded_etched" if injected==expected else "absent_held"
    if manifest_ok and votes==6: return "mounted_unloaded"
    return "absent_held"
def architecture():
    return {"schema":SCHEMA,"public_label":PUBLIC_LABEL,
     "dim":DIM,"gate":GATE,"trees":list(TREES),
     "route_base":dict(ROUTE_BASE),
     "mount_states":list(MOUNT_STATES),"custody":dict(CUSTODY),
     "ops":list(OPS),"private_repo":"scrapped, not read, not copied",
     "weights_absent":True,"train":False,"promoted":False,
     "loopback":LOOPBACK,"rate_milli":RATE_MILLI,
     "junior_svd":JUNIOR_SVD,"flags":dict(FLAGS),"git":False}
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
    elif isinstance(obj,bool):
        pass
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
    etched=photon=held=0; ledger=[]
    for st in steps:
        op=st["op"]; rec={"op":op,"prev":prev,"label":PUBLIC_LABEL}
        if op=="tokenize":
            t=tokenize(str(st.get("text","")))
            rec.update(tokens=t["tokens"],present=t["present"],
                ids_head=t["ids_head"])
            if t["tokens"]>0: etched+=1
            else: held+=1
        elif op=="quant":
            row=list(st.get("row",[0]*DIM))
            if len(row)!=DIM:
                d={"path":"quant.row","reason":"dim64 required"}
                deny_log.append(d); rec.update(allow=False,**d); held+=1
            else:
                trits=junior_absmean(row)
                rec.update(trits_head=trits[:8],
                    gaia_head=pack_gaia(trits[:4]),
                    ms_head=pack_ms(trits[:4]),
                    nonzero=sum(1 for t in trits if t!=0))
                etched+=1
        elif op=="route":
            tree=st.get("tree","")
            if tree in TREES:
                rec.update(tree=tree,base=dict(ROUTE_BASE)); etched+=1
            else:
                d={"path":str(tree),"reason":"unknown route tree"}
                deny_log.append(d); rec.update(allow=False,**d); photon+=1
        elif op=="mount":
            state=mount_state(bool(st.get("manifest_ok")),
                int(st.get("votes",0)),st.get("injected"),st.get("expected"))
            rec.update(state=state,weights_absent=state!="loaded_etched")
            if state=="loaded_etched": etched+=1
            elif state=="mounted_unloaded": photon+=1
            else: held+=1
        elif op=="custody":
            rec.update(dict(CUSTODY)); held+=1
        elif op=="eval":
            a=list(st.get("a",[0]*DIM)); b=list(st.get("b",[0]*DIM))
            mask=st.get("present_mask")
            s=score(a,b,list(mask) if mask is not None else None)
            margin=s-GATE
            rec.update(score=s,margin=margin,gate=GATE,
                template_copy_milli=474,promotion="held")
            if margin>0: etched+=1
            elif margin==0: photon+=1
            else: held+=1
        elif op=="ledger":
            entry={"prev":prev,"note":str(st.get("note",""))[:120],
                   "weights_absent":True,"train":False}
            blob=json.dumps(entry,sort_keys=True,
                separators=(",",":")).encode()
            entry["close"]=hashlib.sha256(blob).hexdigest()[:16]
            ledger.append(entry); rec.update(entry=entry); etched+=1
        elif op=="status":
            rec.update(weights_absent=True,train=False,
                private_repo="scrapped_not_read",git=False); etched+=1
        else:
            rec.update(note=str(st.get("note",""))[:120]); etched+=1
        blob=json.dumps(rec,sort_keys=True,separators=(",",":")).encode()
        rec["close"]=hashlib.sha256(blob).hexdigest()[:16]
        prev=rec["close"]; receipts.append(rec)
    return {"receipts":receipts,"etched":etched,"photon":photon,
     "held":held,"denominator":len(steps),"deny_log":deny_log,
     "silent_deny":0,"ledger":ledger,"weights_absent":True,
     "train":False,"public_label":PUBLIC_LABEL,"close":prev,
     "flags":dict(FLAGS)}
def bench(n=400):
    steps=[{"op":"tokenize","text":"shore route tree gate"},
     {"op":"quant","row":[1000]*32+[-1000]*32},
     {"op":"route","tree":"registry"},
     {"op":"route","tree":"nope"},
     {"op":"mount"},
     {"op":"mount","manifest_ok":True,"votes":6},
     {"op":"custody"},
     {"op":"eval","a":[1]*64,"b":[1]*64},
     {"op":"ledger","note":"shore tool"},
     {"op":"status"},{"op":"note","note":"lost tooling"}]
    r=script(steps)
    etched=(n*ROUTE_BASE["etched"])//ROUTE_BASE["denominator"]
    rec=dict(architecture(),n=n,etched=etched,passed=n-etched,
        held=0,denominator=n,script_etched=r["etched"],
        script_photon=r["photon"],script_held=r["held"],
        script_denominator=r["denominator"],
        deny_logged=len(r["deny_log"]),silent_deny=0)
    blob=json.dumps(rec,sort_keys=True,separators=(",",":")).encode()
    rec["close"]=hashlib.sha256(blob).hexdigest()[:16]
    return rec
if __name__=="__main__":
    print(json.dumps(bench(),sort_keys=True))
