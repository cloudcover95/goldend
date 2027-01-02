# SPDX-License-Identifier: MIT
"""shorearch - shore architecture from public
references only: shoreline route trees, overlay
mount states, loader fail-closed key map, custody
dials, gate-320. Public label shore-inference-run/1.
Weights absent, train=false, sealed flags false,
loopback rate 0.05, JUNIOR_SVD=0. Descriptive/
paper, operator responsible."""
from __future__ import annotations
import hashlib, json
SCHEMA="juniorcloud-shorearch/1"
PUBLIC_LABEL="shore-inference-run/1"
DIM=64; GATE=-320; LOOPBACK="127.0.0.1"; RATE_MILLI=50
JUNIOR_SVD=0
FLAGS={"mint":False,"socket":False,"fetch":False,
 "model_pull":False,"ue5_launch":False,"ml_kem":False,
 "train":False,"weights_present":False,"server":False,
 "bind":False,"spawn":False,"automated_git":False,
 "advice":False,"executed":False,"silent_deny":False,
 "git":False,"push":False,"promoted":False,
 "private_repo_read":False,"private_repo_copied":False}
# Public route trees (shoreline278): 7 trees, 98 nodes,
# 91 edges, dim64 rows, etched202/784, margin40.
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
OPS=("route","mount","custody","eval","status","note")
REFUSED=("train","fetch","socket","model_pull","ue5_launch",
 "mint","actuate","push","git","delete","share","bind",
 "spawn","advice","read_private","copy_private")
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
def score(a,b):
    if len(a)!=DIM or len(b)!=DIM: raise ValueError("dim64")
    agree=sum(1 for x,y in zip(a,b) if x==y and x!=0)
    opp=sum(1 for x,y in zip(a,b) if x==-y and x!=0)
    zero=sum(1 for x,y in zip(a,b) if x==0 or y==0)
    return 11*agree-29*opp-9*zero
def mount_state(manifest_ok=False,votes=0,injected=None,expected=None):
    # Loader265/overlay266: fail-closed, exact receipt only.
    if injected is not None and expected is not None:
        return "loaded_etched" if injected==expected else "absent_held"
    if manifest_ok and votes==6: return "mounted_unloaded"
    return "absent_held"
def architecture():
    return {"schema":SCHEMA,"public_label":PUBLIC_LABEL,
     "label_flip_landed":True,"dim":DIM,"gate":GATE,
     "trees":list(TREES),"route_base":dict(ROUTE_BASE),
     "mount_states":list(MOUNT_STATES),"custody":dict(CUSTODY),
     "private_repo":"scrapped, not read, not copied",
     "weights_absent":True,"train":False,"promoted":False,
     "loopback":LOOPBACK,"rate_milli":RATE_MILLI,
     "junior_svd":JUNIOR_SVD,"flags":dict(FLAGS),"git":False}
def _check_clean(obj):
    if isinstance(obj,dict):
        for k,v in obj.items():
            if k in ("personal","legal_name","places"): raise ValueError("personal key")
            _check_clean(v)
    elif isinstance(obj,(list,tuple)):
        for v in obj: _check_clean(v)
    elif isinstance(obj,float):
        raise ValueError("float refused")
def script(steps):
    if not isinstance(steps,(list,tuple)) or len(steps)>64:
        raise ValueError("bounded steps")
    for st in steps:
        if not isinstance(st,dict): raise ValueError("step dict")
        _check_clean(st)
        op=st.get("op")
        if op in REFUSED: raise ValueError(f"refused op {op}")
        if op not in OPS: raise ValueError(f"unknown op {op}")
    receipts=[]; deny_log=[]; prev="0"*16
    etched=photon=held=0
    for st in steps:
        op=st["op"]; rec={"op":op,"prev":prev,"label":PUBLIC_LABEL}
        if op=="route":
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
            a=st.get("a",[0]*DIM); b=st.get("b",[0]*DIM)
            s=score(list(a),list(b)); margin=s-GATE
            rec.update(score=s,margin=margin,gate=GATE,
                template_copy_milli=474,promotion="held")
            if margin>0: etched+=1
            elif margin==0: photon+=1  # tie photon-held
            else: held+=1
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
     "silent_deny":0,"weights_absent":True,"train":False,
     "public_label":PUBLIC_LABEL,"close":prev,"flags":dict(FLAGS)}
def bench(n=400):
    steps=[{"op":"route","tree":"registry"},
     {"op":"route","tree":"gate_paths"},
     {"op":"route","tree":"nope"},
     {"op":"mount"},
     {"op":"mount","manifest_ok":True,"votes":6},
     {"op":"mount","injected":"abc","expected":"abc"},
     {"op":"custody"},
     {"op":"eval","a":[1]*64,"b":[1]*64},
     {"op":"status"},{"op":"note","note":"shore arch"}]
    r=script(steps)
    # Synthetic rows scored vs route base etched share.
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
