# SPDX-License-Identifier: MIT
"""fullstack - goldend full stack script.
Stage297. Integrates live lean_trit/shoreline/
swarm/research/master (goldend 180344c6) +
pathguard296 + switch263 staged. One bounded
script(steps): pin/flagstaff/species/shore/
pathguard/switch/status/note. Receipts close-
linked, abstentions + deny-log in denominator,
no silent deny. Loopback-only rate0.05, sealed
flags false, train=false, weights_absent.
Descriptive/paper, operator responsible.
Integer milli junior_absmean, Gaia 0x24
internal MS 0x49 export only, gate-320 tie
photon-held, phase/species metadata only.
Staged only, no git, destined goldend.
"""
from __future__ import annotations
import hashlib, json, os

SCHEMA="juniorcloud-goldend-fullstack/1"
CLOSE_FORMULA_ID="sha256_canon_json_excl_wall_close16_alias_v1"
GATE=-320; DIM=64; JUNIOR_SVD=0; RATE_MILLI=50
LOOPBACK="127.0.0.1"
FLAGS={"mint":False,"socket":False,"fetch":False,
 "model_pull":False,"ue5_launch":False,"ml_kem":False,
 "train":False,"live":False,"weights_present":False,
 "server":False,"bind":False,"spawn":False,
 "automated_git":False,"advice":False,"executed":False,
 "silent_deny":False,"git":False,"push":False}
REGISTRY={"slots":28,"pin_live":22,"planes":
 ["os","vault","notes","media","cad","stock"]}
SPECIES=["acoustic","visual","chemical",
 "mechanical","electrical","context"]
LIVE={"goldend":"180344c6","lean_trit":"56ac5bca",
 "shoreline":"live","swarm":"live",
 "research":"live","master":"live"}
STAGED={"pathguard296":"staged","switch263":"staged"}
SHORE_BASE={"nodes":98,"edges":91,"etched":202,
 "photon":0,"passed":582,"denominator":784}
OPS=("pin","flagstaff","species","shore",
 "pathguard","switch","status","note")
REFUSED={"write","clear","flash","actuate","tune",
 "advice","send","tx","vin","live","auto_tune",
 "git","push","commit","train","fetch","socket",
 "mint","model_pull","ue5_launch","ml_kem","bind",
 "spawn","server","delete"}
PERSONAL={"name","email","vin","address","phone",
 "legal_name","owner","location","places"}
MAX_STEPS=64; MAX_ROWS=512

def _close(obj):
    raw=json.dumps(obj,sort_keys=True,
        separators=(",",":")).encode()
    return hashlib.sha256(raw).hexdigest()
def _reject_bad(x,path="step"):
    if isinstance(x,bool): raise ValueError(f"bool:{path}")
    if isinstance(x,float): raise ValueError(f"float:{path}")
    if isinstance(x,dict):
        for k,v in x.items():
            if str(k).lower() in PERSONAL:
                raise ValueError(f"personal:{k}")
            _reject_bad(v,f"{path}.{k}")
    elif isinstance(x,(list,tuple)):
        for i,v in enumerate(x): _reject_bad(v,f"{path}[{i}]")

def junior_absmean(values):
    """Exact integer Winsor-P95, tie-to-zero."""
    vals=[int(v) for v in values]
    if not vals: return {"gamma_milli":0,"trits":[]}
    mags=sorted(abs(v) for v in vals); n=len(mags)
    cap=mags[((n-1)*95)//100]
    capped=[min(m,cap) for m in mags]
    total=sum(capped)
    if total==0 or total < n:  # gamma<1e-12 guard scaled
        gamma=0
    else:
        gamma=total*1000//n
    trits=[]
    for v in vals:
        if total==0: trits.append(0)
        elif 2*abs(v)*n>total and v>0: trits.append(1)
        elif 2*abs(v)*n>total and v<0: trits.append(-1)
        else: trits.append(0)
    return {"gamma_milli":gamma,"cap":cap,"trits":trits}

def gaia_pack(trits):
    """I2_S LSB-first 0->00 +1->01 -1->10; [0,1,-1,0]=0x24."""
    out=bytearray()
    for i in range(0,len(trits),4):
        b=0
        for j,t in enumerate(trits[i:i+4]):
            if t not in (-1,0,1): raise ValueError("code3")
            code={0:0,1:1,-1:2}[t]; b|=code<<(2*j)
        out.append(b)
    return bytes(out)
def ms_export(trits):
    """MS boundary -1->00 0->01 +1->10; [0,1,-1,0]=0x49."""
    out=bytearray()
    for i in range(0,len(trits),4):
        b=0
        for j,t in enumerate(trits[i:i+4]):
            if t not in (-1,0,1): raise ValueError("code3")
            code={-1:0,0:1,1:2}[t]; b|=code<<(2*j)
        out.append(b)
    return bytes(out)

def mask_score(query,row):
    """11A-29O-9Z dim64, gate-320."""
    if len(query)!=DIM or len(row)!=DIM:
        raise ValueError("dim64")
    a=o=z=0
    for q,r in zip(query,row):
        if q not in (-1,0,1) or r not in (-1,0,1):
            raise ValueError("trit")
        if q==0 or r==0: z+=1
        elif q==r: a+=1
        else: o+=1
    score=11*a-29*o-9*z
    margin=score-GATE
    cls=("etched" if margin>0 else
         "photon" if margin==0 else "passed")
    return {"score":score,"margin":margin,"class":cls,
            "agree":a,"oppose":o,"zero":z}

def _rows(step):
    rows=step.get("rows",[])
    if len(rows)>MAX_ROWS: raise ValueError("rows_bound")
    return rows
def _present(step):
    mask=int(step.get("present_mask",63))
    if mask<0 or mask>63: raise ValueError("present_mask")
    return mask

def op_pin(step,ctx):
    slot=int(step.get("slot",28))
    pin=str(step.get("pin","live"))
    ok=1<=slot<=28 and pin in ("live","gated","archived","probe")
    return {"class":"etched" if ok else "held",
      "slot":slot,"pin":pin,"slots":28,"pin_live":22,
      "divergence":None if ok else "slot_or_pin_unknown",
      "denominator":1}
def op_flagstaff(step,ctx):
    votes=step.get("votes",{})
    names=["alignment","pin","custody",
           "bounds","flags","receipt"]
    strands={n:("mce:temporals" if i<3 else "mce:actives")
             for i,n in enumerate(names)}
    held=[n for n in names if votes.get(n) is not True]
    # bool votes are protocol, exempt from _reject_bad via caller
    return {"class":"etched" if not held else "held",
      "held_voters":held,"strands":strands,
      "bare_mce":"refused","strictest":"wins",
      "denominator":6,"abstentions":len(held)}
def op_species(step,ctx):
    mask=_present(step)
    present=[s for i,s in enumerate(SPECIES) if mask>>i&1]
    rows=_rows(step); counts={"etched":0,"photon":0,"passed":0}
    q=step.get("query",[1]*DIM)
    for r in rows:
        counts[mask_score(q,r)["class"]]+=1
    return {"class":"etched" if present else "held",
      "present":present,"present_mask":mask,
      "absent_excluded":True,"counts":counts,
      "denominator":len(rows)*len(present),
      "species_meta_only":True}
def op_shore(step,ctx):
    obs=step.get("observed",dict(SHORE_BASE))
    div=[k for k,v in SHORE_BASE.items()
         if k in obs and obs[k]!=v]
    absent=[k for k in SHORE_BASE if k not in obs]
    return {"class":"etched" if not div and not absent else "held",
      "baseline":dict(SHORE_BASE),"divergences":div,
      "absent_held":absent,"flipped":False,
      "weights_absent":True,"denominator":SHORE_BASE["denominator"]}
def op_pathguard(step,ctx):
    root=os.path.realpath(str(step.get("root",".")))
    path=str(step.get("path","")); boundary=str(step.get("boundary","tree"))
    sensitive=bool(step.get("sensitive",0))
    allow={os.path.realpath(str(p)) for p in step.get("allow",[])}
    def deny(reason):
        rec={"decision":"deny","path":path,
             "reason":reason,"boundary":boundary}
        ctx["deny_log"].append(rec); return rec
    if not path or "\x00" in path:
        rec=deny("empty_or_nul")
    elif sensitive:
        canon=os.path.realpath(os.path.join(root,path)
            if not os.path.isabs(path) else path)
        rec=({"decision":"allow","path":path,"reason":"exact_allow",
              "boundary":boundary} if canon in allow
             else deny("sensitive_exact_miss"))
    else:
        joined=path if os.path.isabs(path) else os.path.join(root,path)
        lexical=os.path.abspath(joined); canon=os.path.realpath(joined)
        def inside(p):
            try: return os.path.commonpath([root,p])==root
            except ValueError: return False
        if ".." in path.replace("\\","/").split("/") and not inside(canon):
            rec=deny("traversal_outside_root")
        elif inside(lexical) and not inside(canon):
            rec=deny("symlink_escape")
        elif not inside(canon):
            rec=deny("outside_root")
        else:
            rec={"decision":"allow","path":path,
                 "reason":"ok_prefix","boundary":boundary,
                 "relative":os.path.relpath(canon,root)}
    return {"class":"etched" if rec["decision"]=="allow" else "held",
      **rec,"silent_deny":False,"denominator":1,
      "abstentions":0 if rec["decision"]=="allow" else 1}
def op_switch(step,ctx):
    value=int(step.get("value_milli",0))
    horizon=int(step.get("horizon_milli",2000))
    margin=int(step.get("margin_milli",40))
    d=value-horizon
    if d>margin: trit,cls=1,"etched"
    elif d<-margin: trit,cls=-1,"passed"
    elif d==0: trit,cls=0,"photon"
    else: trit,cls=0,"held"
    sealed=str(step.get("name","")) in FLAGS
    return {"class":cls,"switch_trit":trit,
      "sealed_never_flip":sealed,"denominator":1,
      "phase_meta_only":True}
def op_status(step,ctx):
    return {"class":"etched","live":dict(LIVE),
      "staged":dict(STAGED),"registry":dict(REGISTRY),
      "weights_absent":True,"train":False,
      "loopback":LOOPBACK,"rate_milli":RATE_MILLI,
      "stale_labelled":True,"denominator":1}
def op_note(step,ctx):
    return {"class":"etched","note":str(step.get("text",""))[:120],
            "denominator":1}

DISPATCH={"pin":op_pin,"flagstaff":op_flagstaff,
 "species":op_species,"shore":op_shore,
 "pathguard":op_pathguard,"switch":op_switch,
 "status":op_status,"note":op_note}

def mcp_descriptors():
    return [{"name":f"goldend.{op}","read_only":True,
      "transport":"stdio","server":False,"bind":False,
      "spawn":False,"socket":False} for op in OPS]

def script(steps):
    if len(steps)>MAX_STEPS: raise ValueError("steps_bound")
    for s in steps:
        op=str(s.get("op",""))
        if op in REFUSED: raise ValueError(f"refused:{op}")
        if op not in OPS: raise ValueError(f"unknown_op:{op}")
        # flagstaff votes are protocol bools; check rest
        probe={k:v for k,v in s.items() if k!="votes"}
        _reject_bad(probe)
    ctx={"deny_log":[]}; receipts=[]; prev="0"*64
    totals={"etched":0,"photon":0,"passed":0,"held":0}
    denominator=0; abstentions=0
    for s in steps:
        out=DISPATCH[s["op"]](s,ctx)
        cls=out.get("class","held")
        if cls in totals: totals[cls]+=1
        denominator+=int(out.get("denominator",1))
        abstentions+=int(out.get("abstentions",
            1 if cls in ("photon","held") else 0))
        rec={"op":s["op"],"result":out,"prev_close_256":prev,
             "phase_meta":s.get("phase"),"species_meta":s.get("species")}
        rec["close_256"]=_close(rec); prev=rec["close_256"]
        receipts.append(rec)
    body={"schema":SCHEMA,"counts":totals,
      "denominator":denominator,"abstentions":abstentions,
      "deny_log":ctx["deny_log"],
      "deny_logged":len(ctx["deny_log"]),"silent_deny":0,
      "receipt_tip":prev[:16],"steps":len(steps),
      "flags":dict(FLAGS),"weights_absent":True,
      "train":False,"loopback":LOOPBACK,
      "rate_milli":RATE_MILLI,"mcp":mcp_descriptors()}
    body["close"]=_close(body)[:16]
    body["receipts"]=receipts
    return body

def bench(n=400):
    steps=[{"op":"status"},{"op":"pin","slot":28},
      {"op":"flagstaff","votes":{k:True for k in
        ["alignment","pin","custody","bounds","flags","receipt"]}},
      {"op":"species","present_mask":63,
       "rows":[[1]*DIM,[0]*DIM,[-1]*DIM]},
      {"op":"shore"},
      {"op":"pathguard","root":".","path":"ui/modern_pair/app.js"},
      {"op":"pathguard","root":".","path":"../escape"},
      {"op":"switch","value_milli":3000},
      {"op":"switch","value_milli":2000},
      {"op":"note","text":"fullstack297"}]
    out=script(steps)
    # n synthetic rows scored for denominator proof
    counts={"etched":0,"photon":0,"passed":0}
    for i in range(n):
        row=[1 if (i+j)%3 else 0 for j in range(DIM)]
        counts[mask_score([1]*DIM,row)["class"]]+=1
    body={"schema":SCHEMA,"n":n,"script_counts":out["counts"],
      "row_counts":counts,"denominator":out["denominator"]+n,
      "abstentions":out["abstentions"],
      "deny_logged":out["deny_logged"],"silent_deny":0,
      "gaia_example":gaia_pack([0,1,-1,0])[0],
      "ms_example":ms_export([0,1,-1,0])[0],
      "weights_absent":True,"train":False}
    body["close"]=_close(body)[:16]
    return body

if __name__=="__main__":
    print(json.dumps(bench(),sort_keys=True))
