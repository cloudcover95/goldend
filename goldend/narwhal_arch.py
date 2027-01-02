# SPDX-License-Identifier: MIT
"""narwhal311 - full narwhal architecture, inference-dense.
As capable and dense as the MCE/goldend/shore stack it
sits beside: anchor touch/recall/ring, weights context,
route trees, mount, custody, eval, MCE temporals and
actives, MCP read-only descriptors, close-linked
ledger, one bounded script. Plane narwhal candidate
7th labelled only, planes6 held, flips sealed. Public
label shore-inference-run/1; private contents never
read or copied. dim64 present_mask, gate-320 margin,
phase derived metadata decide never reads. Every deny
logged exact path+reason, silent_deny sealed false.
Synthetic labelled, weights_absent, train=false,
JUNIOR_SVD=0. Descriptive/paper, operator responsible.
Staged only, destined goldend/MemSys on Cloud's word,
no git."""
from __future__ import annotations
import hashlib, json
SCHEMA="juniorcloud-narwhal-arch/1"
PUBLIC_LABEL="shore-inference-run/1"
DIM=64; GATE=-320; MAX_STEPS=64; JUNIOR_SVD=0
PLANES=("os","vault","notes","media","cad","stock")
CANDIDATE_PLANE="narwhal"; CANDIDATE_INDEX=7
TIERS=("short","long","episodic")
RINGS=("etched","photon","held")
# MCE: temporals alignment/pin/custody, actives
# bounds/flags/receipt, ring strand closes the seven.
MCE_TEMPORALS=("alignment","pin","custody")
MCE_ACTIVES=("bounds","flags","receipt")
MCE_STRANDS=MCE_TEMPORALS+MCE_ACTIVES+("ring",)
ROUTE={"trees":7,"nodes":98,"edges":91,"etched":202,
       "photon":0,"passed":582,"denominator":784}
CUSTODY={"template_copy_milli":474,"run003_milli":393,
 "promotion_held":True,"clean_records":676,
 "source_share_milli":588,"source_cap_milli":500,
 "adopted":False}
FLAGS={"mint":False,"socket":False,"fetch":False,
 "model_pull":False,"ue5_launch":False,"ml_kem":False,
 "train":False,"weights_present":False,"server":False,
 "bind":False,"spawn":False,"automated_git":False,
 "advice":False,"executed":False,"silent_deny":False,
 "git":False,"push":False,"promoted":False,
 "registry_flip":False,"plane_flip":False,
 "private_read":False,"private_copy":False}
OPS=("touch","recall","ring","weights","route","mount",
     "custody","eval","mce","mcp","ledger","status","note")
REFUSED=("train","fetch","socket","model_pull","ue5_launch",
 "mint","actuate","push","git","delete","share","bind",
 "spawn","advice","server","generate","registry_flip",
 "plane_flip","private_read","private_copy","consolidate_drop")
MCP_TOOLS=tuple({"name":f"narwhal_{op}","read_only":True,
                 "server":False} for op in OPS)
def junior_absmean(row):
    vals=[abs(int(v)) for v in row]; n=len(vals)
    if n==0: return []
    cap=sorted(vals)[((n-1)*95)//100]
    total=sum(min(v,cap) for v in vals)
    if total==0: return [0]*n
    return [(1 if v>0 else -1) if 2*min(abs(v),cap)*n>total else 0
            for v in row]
def gamma_ledger(row):
    """Exact integer gamma context (sum_capped, n);
    never average gammas across shards."""
    vals=[abs(int(v)) for v in row]; n=len(vals)
    if n==0: return (0,0)
    cap=sorted(vals)[((n-1)*95)//100]
    return (sum(min(v,cap) for v in vals),n)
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
    """Ring by gate margin only; phase never decides."""
    if margin>0: return "etched"
    if margin==0: return "photon"
    return "held"
def anchor(row,mask=None):
    if len(row)!=DIM: raise ValueError("dim64")
    if mask is None: mask=[1]*DIM
    if len(mask)!=DIM: raise ValueError("mask dim64")
    best=None
    for i,(v,m) in enumerate(zip(row,mask)):
        if not m or v==0: continue
        if best is None or abs(v)>abs(row[best]): best=i
    return best
def mount_state(manifest=None,votes=0,injected=None,expected=None):
    """absent held / mounted_unloaded / loaded_etched
    only on exact injected==expected receipt."""
    if not manifest:
        return {"state":"absent_held","weights_absent":True}
    if injected is not None and expected is not None:
        if injected==expected:
            return {"state":"loaded_etched","weights_absent":False}
        return {"state":"mounted_unloaded","weights_absent":True,
                "reason":"receipt mismatch"}
    if votes>=6:
        return {"state":"mounted_unloaded","weights_absent":True}
    return {"state":"absent_held","weights_absent":True,
            "reason":"flagstaff not unanimous"}
class NarwhalArch:
    """Anchor index + inference surfaces. Bodies stay in
    palace/ledger; this layer touches anchors, recalls
    layers, classifies rings, carries weights context."""
    def __init__(self):
        self.index={}; self.deny_log=[]; self.prev="0"*16
    def _deny(self,path,reason):
        d={"path":path,"reason":reason}
        self.deny_log.append(d); return d
    def touch(self,rec):
        tier=rec.get("tier","short"); plane=rec.get("plane","os")
        if tier not in TIERS: raise ValueError(f"tier {tier}")
        if plane not in PLANES:
            raise ValueError(f"plane {plane} not in planes6")
        row=list(rec.get("row",[1000]*DIM)); mask=rec.get("mask")
        if mask is not None and len(mask)!=DIM:
            raise ValueError("mask dim64")
        m=mask or [1]*DIM
        present=sum(1 for x in m if x)
        a=anchor(row,m); rid=str(rec.get("id","rec"))[:64]
        if a is None:
            deny=self._deny(f"touch.{rid}.anchor",
                "no present nonzero cell")
            return {"id":rid,"anchor":None,"ring":"held",
                    "cells_read":present,"present":present,
                    "allow":False,**deny}
        trits=junior_absmean(row); s=score(trits,trits,m)
        margin=s-GATE; gamma=gamma_ledger(row)
        entry={"id":rid,"tier":tier,"plane":plane,"anchor":a,
               "sign":1 if row[a]>0 else -1,
               "ring":ring_classify(margin),"score":s,
               "margin":margin,"gamma_sum":gamma[0],
               "gamma_n":gamma[1],"present":present,
               "layer_plane":CANDIDATE_PLANE,
               "label":PUBLIC_LABEL}
        blob=json.dumps(entry,sort_keys=True,
            separators=(",",":")).encode()
        entry["close"]=hashlib.sha256(blob).hexdigest()[:16]
        self.index.setdefault(a,[]).append(entry)
        out=dict(entry); out["layer_depth"]=len(self.index[a])
        out["cells_read"]=present; self.prev=entry["close"]
        return out
    def recall(self,row,a=None):
        if a is None: a=anchor(row)
        stack=self.index.get(a) or []
        if not stack:
            deny=self._deny(f"recall.{a}","no layer at anchor")
            return {"recalled":False,"anchor":a,"ring":"held",
                    "cells_read":0,"allow":False,**deny}
        top=stack[-1]
        sign=1 if row[a]>0 else (-1 if row[a]<0 else 0)
        if sign!=top["sign"] or sign==0:
            deny=self._deny(f"recall.{a}","sign flipped or absent")
            return {"recalled":False,"anchor":a,"sign":sign,
                    "ring":"held","cells_read":1,
                    "layer_depth":len(stack),"allow":False,**deny}
        return {"recalled":True,"anchor":a,"sign":sign,
                "ring":top["ring"],"id":top["id"],
                "tier":top["tier"],"plane":top["plane"],
                "layer_depth":len(stack),"cells_read":1}
    def ledger(self):
        closes=[e["close"] for st in self.index.values() for e in st]
        return {"records":len(closes),"tip":self.prev,
                "close_linked":True,"sha256_record":True,
                "trit256":"non-crypto candidate",
                "anchors":len(self.index)}
def inventory():
    return {"schema":SCHEMA,"label":PUBLIC_LABEL,"dim":DIM,
     "gate":GATE,"planes":list(PLANES),
     "candidate_plane":CANDIDATE_PLANE,
     "candidate_plane_index":CANDIDATE_INDEX,
     "registry_flip":False,"tiers":list(TIERS),
     "rings":list(RINGS),"ops":list(OPS),
     "mce_temporals":list(MCE_TEMPORALS),
     "mce_actives":list(MCE_ACTIVES),
     "mce_strands":list(MCE_STRANDS),
     "mcp_tools":[dict(t) for t in MCP_TOOLS],
     "route":dict(ROUTE),"custody":dict(CUSTODY),
     "anchor":"single present max-magnitude, tie lowest",
     "recall_cells":1,"rescan_cells":DIM,
     "phase_decides":False,"weights_absent":True,
     "train":False,"synthetic":True,"junior_svd":JUNIOR_SVD,
     "flags":dict(FLAGS),"git":False}
def _check_clean(obj):
    if isinstance(obj,dict):
        for k,v in obj.items():
            if k in ("personal","places","email",
                     "phone","address"):
                raise ValueError("personal key")
            _check_clean(v)
    elif isinstance(obj,(list,tuple)):
        for v in obj: _check_clean(v)
    elif isinstance(obj,float): raise ValueError("float refused")
    elif isinstance(obj,bool): raise ValueError("bool refused")
def script(steps):
    if not isinstance(steps,(list,tuple)) or len(steps)>MAX_STEPS:
        raise ValueError("bounded steps")
    for st in steps:
        if not isinstance(st,dict): raise ValueError("step dict")
        _check_clean(st); op=st.get("op")
        if op in REFUSED: raise ValueError(f"refused op {op}")
        if op not in OPS: raise ValueError(f"unknown op {op}")
        if op=="mce" and st.get("strand") in ("mce","rope"):
            raise ValueError("bare strand refused")
    arch=NarwhalArch(); receipts=[]; prev="0"*16
    etched=photon=held=0
    for st in steps:
        op=st["op"]; rec={"op":op,"prev":prev}
        if op=="touch":
            r=arch.touch(st); rec.update(r)
            if r.get("allow") is False: held+=1
            elif r["ring"]=="etched": etched+=1
            elif r["ring"]=="photon": photon+=1
            else: held+=1
        elif op=="recall":
            row=list(st.get("row",[1000]+[0]*(DIM-1)))
            r=arch.recall(row,st.get("anchor")); rec.update(r)
            if r["recalled"]: etched+=1
            else: held+=1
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
            g=gamma_ledger(row)
            rec.update(gamma_sum=g[0],gamma_n=g[1],
                mount=mount_state(st.get("manifest"),
                    int(st.get("votes",0)))["state"],
                custody=dict(CUSTODY),weights_absent=True,
                context="gamma+mount+custody, not identity")
            etched+=1
        elif op=="route":
            rec.update(route=dict(ROUTE),label=PUBLIC_LABEL)
            etched+=1
        elif op=="mount":
            rec.update(mount_state(st.get("manifest"),
                int(st.get("votes",0)),st.get("injected"),
                st.get("expected")))
            if rec["state"]=="loaded_etched": etched+=1
            elif rec["state"]=="mounted_unloaded": photon+=1
            else: held+=1
        elif op=="custody":
            rec.update(custody=dict(CUSTODY)); held+=1
        elif op=="eval":
            rec.update(template_copy_milli=474,run003_milli=393,
                promotion_held=True,weights_absent=True)
            held+=1
        elif op=="mce":
            rec.update(temporals=list(MCE_TEMPORALS),
                actives=list(MCE_ACTIVES),
                strands=list(MCE_STRANDS),bare_refused=True)
            etched+=1
        elif op=="mcp":
            rec.update(tools=[dict(t) for t in MCP_TOOLS],
                read_only=True,server=False)
            etched+=1
        elif op=="ledger":
            rec.update(arch.ledger()); etched+=1
        elif op=="status":
            rec.update(weights_absent=True,train=False,
                candidate_plane=CANDIDATE_PLANE,
                registry_flip=False,synthetic=True,git=False,
                label=PUBLIC_LABEL)
            etched+=1
        else:
            rec.update(note=str(st.get("note",""))[:120]); etched+=1
        blob=json.dumps(rec,sort_keys=True,
            separators=(",",":")).encode()
        rec["close"]=hashlib.sha256(blob).hexdigest()[:16]
        prev=rec["close"]; receipts.append(rec)
    return {"receipts":receipts,"etched":etched,"photon":photon,
     "held":held,"denominator":len(steps),
     "deny_log":arch.deny_log,"silent_deny":0,
     "weights_absent":True,"train":False,"close":prev,
     "label":PUBLIC_LABEL,"flags":dict(FLAGS)}
def _synthetic_rec(i):
    row=[((i*31+j*17)%2001)-1000 if (i+j)%3 else 0
         for j in range(DIM)]
    if all(v==0 for v in row): row[0]=1000
    return {"id":f"rec{i}","tier":TIERS[i%3],
            "plane":PLANES[i%6],"row":row}
def bench(n=400,passes=4):
    arch=NarwhalArch(); etched=photon=held=0
    touch_cells=0; recalled=0; recall_cells=0
    for i in range(n):
        rec=_synthetic_rec(i)
        r=arch.touch(rec); touch_cells+=r["cells_read"]
        if r.get("allow") is False: held+=1
        elif r["ring"]=="etched": etched+=1
        elif r["ring"]=="photon": photon+=1
        else: held+=1
        for _ in range(passes-1):
            q=arch.recall(rec["row"],r["anchor"])
            recall_cells+=q["cells_read"]
            if q["recalled"]: recalled+=1
    rescan=n*passes*DIM
    cells=touch_cells+recall_cells
    steps=[{"op":"touch","id":"s0","row":[1000]*DIM},
           {"op":"recall","row":[1000]+[0]*(DIM-1)},
           {"op":"ring","margin":0,"phase":"derived"},
           {"op":"weights","row":[1000]*DIM},
           {"op":"route"},{"op":"mount"},
           {"op":"custody"},{"op":"eval"},{"op":"mce"},
           {"op":"mcp"},{"op":"ledger"},{"op":"status"},
           {"op":"note","note":"narwhal311"}]
    s=script(steps)
    decisions=etched+recalled+ROUTE["etched"]+s["etched"]
    return {"schema":SCHEMA,"label":PUBLIC_LABEL,"n":n,
     "passes":passes,"etched":etched,"photon":photon,
     "held":held,"denominator":n,"recalled":recalled,
     "recall_denominator":n*(passes-1),
     "touch_cells":cells,"rescan_cells":rescan,
     "saved_cells":rescan-cells,
     "efficiency_milli":(rescan*1000)//cells if cells else 0,
     "anchors":len(arch.index),
     "max_layer_depth":max((len(v) for v in arch.index.values()),
                            default=0),
     "ops":list(OPS),"ops_count":len(OPS),
     "mce_strands":len(MCE_STRANDS),
     "mcp_tools":len(MCP_TOOLS),"route":dict(ROUTE),
     "custody":dict(CUSTODY),"decisions":decisions,
     "density_milli":(decisions*1000)//n if n else 0,
     "script_etched":s["etched"],"script_photon":s["photon"],
     "script_held":s["held"],
     "script_denominator":s["denominator"],
     "deny_logged":len(s["deny_log"]),"silent_deny":0,
     "planes":list(PLANES),"candidate_plane":CANDIDATE_PLANE,
     "candidate_plane_index":CANDIDATE_INDEX,
     "registry_flip":False,"phase_decides":False,
     "dim":DIM,"gate":GATE,"synthetic":True,
     "weights_absent":True,"train":False,
     "junior_svd":JUNIOR_SVD,"flags":dict(FLAGS),"git":False,
     "close":hashlib.sha256(json.dumps(
        [etched,photon,held,recalled,cells,s["close"]],
        separators=(",",":")).encode()).hexdigest()[:16]}
if __name__=="__main__":
    print(json.dumps(bench(),sort_keys=True))
