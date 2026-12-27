#!/usr/bin/env python3
"""Stratified cap64/plane JuniorCloud index. Trit math only, no SVD.
Flip: clones index per plane (os/vault/notes/stock/cad/media), greedy
dedupe ham<=20 in ranked order, maximin cap64/plane, TOP3 stellation
TOP3 trit-majority fold sign(a+b-c) over top-3 ranked selected packs.
Goldend goldend-osai-omega/1 rate0.05 flags false loopback. No commits."""
from __future__ import annotations
import hashlib, json
PROTOCOL="goldend-osai-omega/1"; RATE=0.05; BIND="127.0.0.1"
FLAGS={"mint":False,"socket":False,"fetch":False,"model_pull":False,"ue5_launch":False,"ml_kem":False}
CAP=64; DEDUPE_HAM=20; PLANES=("os","vault","notes","stock","cad","media")
TOP3=("stell-06-comp-5-octa","stell-08-comp-10-tetra","stell-09-excavated-dodec")
TOP3_SIGNS=(1,1,-1)  # sign(a+b-c), stell-09 sign=-1 identity
def decode(hexs):
    pos=neg=0; trits=[]
    for i,byte in enumerate(bytes.fromhex(hexs)):
        for j in range(4):
            c=(byte>>(2*j))&3; k=i*4+j
            if c==1: pos|=1<<k; trits.append(1)
            elif c==2: neg|=1<<k; trits.append(-1)
            elif c==3: raise ValueError("invalid gaia code 3")
            else: trits.append(0)
    return pos,neg,trits
def ham(a,b): return (a[0]^b[0]).bit_count()+(a[1]^b[1]).bit_count()
def dedupe_idx(packs,thresh=DEDUPE_HAM):
    if len(packs)>1000:  # exact MIH radius index, identical greedy semantics
        try:
            from ham_index import HamIndex
            idx=HamIndex(); kept=[]
            for i,pk in enumerate(packs):
                if not idx.radius(pk[:2],thresh): idx.add(pk[:2]); kept.append(i)
            return kept
        except ImportError:
            pass
    kept=[]
    for i,pk in enumerate(packs):
        if all(ham(pk,packs[j])>thresh for j in kept): kept.append(i)
    return kept
def maximin(packs,cap=CAP):
    n=len(packs)
    if n<=cap: return list(range(n))
    sel=[0]; dmin=[ham(packs[0],p) for p in packs]
    while len(sel)<cap:
        nxt=max(range(n),key=lambda i:(dmin[i],-i)); sel.append(nxt)
        for i in range(n): dmin[i]=min(dmin[i],ham(packs[nxt],packs[i]))
    return sel
def pack_trits(trits):
    enc={0:0,1:1,-1:2}; out=bytearray(len(trits)//4)
    for b in range(len(out)):
        acc=0
        for k in range(4): acc|=enc[trits[b*4+k]]<<(k<<1)
        out[b]=acc
    return out.hex()
def top3_fold(trit_rows):
    """TOP3 trit-majority fold sign(a+b-c); rows = top-3 ranked selected
    trits, third row negated (stell-09 sign=-1 identity). Integer only,
    parity goldend stellation.top3_majority. Agreement vs signed rows."""
    rows=list(trit_rows)[:3]
    if not rows: return {"members":list(TOP3),"signs":list(TOP3_SIGNS),"fold":"sign(a+b-c)","i2s_hex":"","energy":0,"mean_agreement":None}
    n=len(rows[0]); signs=TOP3_SIGNS[:len(rows)]
    signed=[[s*t for t in r] for s,r in zip(signs,rows)]
    trits=[1 if v>0 else -1 if v<0 else 0
           for v in (sum(col) for col in zip(*signed))]
    agree=[sum(1 for a,b in zip(r,trits) if a==b)/n for r in signed]
    return {"members":list(TOP3),"signs":list(TOP3_SIGNS),"fold":"sign(a+b-c)",
            "i2s_hex":pack_trits(trits),"energy":sum(1 for t in trits if t),
            "mean_agreement":round(sum(agree)/len(agree),4)}
def plane_of(path,inventory):
    if path.startswith("repos/"):
        meta=inventory.get(path.split("/")[1],{}); return meta.get("runtime"),meta.get("pin_status")
    return None,None
def build_index(records,inventory,cap=CAP,dedupe_ham=DEDUPE_HAM):
    """records: corpus dicts path/domain/domain_score/i2s_hex. Ranked by
    (-domain_score,path) per plane; dedupe then maximin cap/plane."""
    ranked=sorted(records,key=lambda r:(-r.get("domain_score",0),r["path"]))
    planes={}
    for plane in PLANES:
        sub=[]
        for r in ranked:
            pl,pin=plane_of(r["path"],inventory)
            if pl==plane: sub.append({**r,"_pin":pin,"_pack":decode(r["i2s_hex"])})
        kept=dedupe_idx([r["_pack"] for r in sub],dedupe_ham) if sub else []
        ded=[sub[i] for i in kept]
        sel_idx=maximin([r["_pack"] for r in ded],cap) if ded else []
        sel=[ded[i] for i in sel_idx]
        # pairwise min ham among selected proves dedupe invariant
        min_ham=min((ham(a["_pack"],b["_pack"]) for i,a in enumerate(sel) for b in sel[i+1:]),default=None)
        top3_src=sorted(sel,key=lambda r:(-r.get("domain_score",0),r["path"]))[:3]
        planes[plane]={
            "records":len(sub),"deduped_n":len(ded),"dupes_removed":len(sub)-len(ded),
            "cap_per_plane":cap,"cap_used":len(sel),"dedupe_ham_le":dedupe_ham,
            "min_pair_ham_selected":min_ham,
            "pin_live_share_selected":round(sum(r["_pin"]=="pin:live" for r in sel)/len(sel),4) if sel else None,
            "selected":[{"path":r["path"],"domain":r.get("domain"),"domain_score":r.get("domain_score"),
                         "i2s_hex":r["i2s_hex"],"pin":r["_pin"]} for r in sel],
            "top3_sources":[r["path"] for r in top3_src],
            "top3_fold":top3_fold([r["_pack"][2] for r in top3_src])}
    agg="".join(planes[p]["top3_fold"]["i2s_hex"] for p in PLANES)
    close=hashlib.sha256(f"strat-index||{agg}||cap{cap}ham{dedupe_ham}".encode()).hexdigest()[:16]
    return {"protocol":PROTOCOL,"rate":RATE,"bind":BIND,"flags":dict(FLAGS),
            "svd":"none — trit compute only","stratified":"cap64/plane",
            "cap_per_plane":cap,"dedupe_ham_le":dedupe_ham,"top3_triad":list(TOP3),
            "planes":planes,"total_selected":sum(p["cap_used"] for p in planes.values()),
            "total_records":sum(p["records"] for p in planes.values()),
            "aggregate_top3_sha":hashlib.sha256(agg.encode()).hexdigest()[:16],"close":close}
if __name__=="__main__":
    from pathlib import Path
    B=Path(__file__).parent
    recs=[json.loads(l) for l in open(B/"corpus/corpus.jsonl")]
    inv={x["name"]:x for x in json.load(open(B/"inventory.json"))}
    idx=build_index(recs,inv)
    out=B/"corpus/index_manifest.json"; out.write_text(json.dumps(idx,indent=1))
    print(json.dumps({k:idx[k] for k in ("total_records","total_selected","close","aggregate_top3_sha")}))
    print({p:(v["records"],v["deduped_n"],v["cap_used"],v["min_pair_ham_selected"],v["pin_live_share_selected"]) for p,v in idx["planes"].items()})
