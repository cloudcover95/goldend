# SPDX-License-Identifier: MIT
"""Goldend stellation comparative inference. 10 icosahedron stellations,
integer scorer 11*dot-9*ham (rank-equivalent to bench float scorer
0.55*((d/64+1)/2)+0.45*(1-h/128), coeff ratio 11:-9 over 2560),
TOP3 trit-majority fold, comparative matrix vs signals. Trit only, no SVD.
Parity target: JuniorHome brain/stellation_gravity + juniorllm bench."""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL,RATE,BIND,FLAGS,junior_absmean,ham_pq,canonical_close,pack_i2s_hex
PHI=(1.0+math.sqrt(5.0))/2.0; N_DIM=32; CAP_DIM=64; FIB_STEPS=(1,2,3,5,8,13,21,34)
GOLDEN_SIDES={"XY":((1.0,PHI,0.0),(-1.0,PHI,0.0),(1.0,-PHI,0.0),(-1.0,-PHI,0.0)),
"YZ":((0.0,1.0,PHI),(0.0,-1.0,PHI),(0.0,1.0,-PHI),(0.0,-1.0,-PHI)),
"ZX":((PHI,0.0,1.0),(-PHI,0.0,1.0),(PHI,0.0,-1.0),(-PHI,0.0,-1.0))}
STELLATIONS={
 "stell-01-convex-icosa":{"family":"regular","stride":1,"sign":1,"cut":0.00,"chiral":0,"depth":1},
 "stell-02-great-icosa":{"family":"regular_star","stride":5,"sign":1,"cut":0.15,"chiral":0,"depth":3},
 "stell-03-small-triambic":{"family":"uniform_dual","stride":2,"sign":1,"cut":0.10,"chiral":0,"depth":2},
 "stell-04-medial-triambic":{"family":"uniform_dual","stride":3,"sign":1,"cut":0.25,"chiral":0,"depth":3},
 "stell-05-great-triambic":{"family":"uniform_dual","stride":4,"sign":1,"cut":0.55,"chiral":0,"depth":4},
 "stell-06-comp-5-octa":{"family":"regular_compound","stride":3,"sign":1,"cut":0.20,"chiral":0,"depth":5},
 "stell-07-comp-5-tetra":{"family":"regular_compound","stride":2,"sign":1,"cut":0.15,"chiral":1,"depth":5},
 "stell-08-comp-10-tetra":{"family":"regular_compound","stride":2,"sign":1,"cut":0.15,"chiral":2,"depth":5},
 "stell-09-excavated-dodec":{"family":"other","stride":6,"sign":-1,"cut":0.30,"chiral":0,"depth":4},
 "stell-10-final-stell":{"family":"other","stride":7,"sign":1,"cut":0.35,"chiral":0,"depth":7}}
TOP3_TRIAD=("stell-06-comp-5-octa","stell-08-comp-10-tetra","stell-09-excavated-dodec")
DOMAIN_SEEDS={"http_ui": "desktop_server.py deck.html gaia.html ui/ api/mcp origin 127.0.0.1", "brain_4b": "ports/brain brain_4b gaia_bus mce_contract stellation memsys_palace obsidian_ledger", "ports_workflows": "tri_pack_bridge temporal_trit_durable activepieces_trit_flows automate_4b_campaign", "kernel_engines": "kernel/ engines runtimes apps bench_trit_vs_minilm cad coach_swarm_rail compiler consensus_vault consume_research core db defaults desktop_server dialect distill_local drive_adapter envelope_builder fetch_adapter fieldcore_hook flagstaff_gate formulate from_stock fsd_drive_rail gaia_receipt_emitter groupwise harness_adapter health icosa_cycle_adapter icosa_trit icosa_trit_bench identity index ingest_trit ir kinship_poll layers linux_probe local_infer local_writer long_coord loopback_guard lower lower_home manifest media mesh_consensus mini_trainer notes obsidian_groups omega_spatial_rail omni_svd_tda ops orchestrator os paper_gate_runtime per_channel phase0_identity phase1_lower pin_driven pipeline privilege_split prototype_test_bench python_adapter quant_brain_obsidian robinhood_adapter runtime_phase_check serve session_phase_check short_plan status stock stock_fixture stock_phase_check test_linux_kernel_infra test_mcp_stdio tiny_trainer train_phase_check trit_mcp_server triton_i2s_gemv utility_feedback vault", "web3node": "web3node/ deck_port.py mce_node.py inference_viewports stellation", "landsea_sim": "landsea versus.py tournament.py JuniorLandTouring SeaCraft coord_handoff"}
def linear_golden_wave(vec,fib_idx=3):
 n=max(1,len(vec)); f=FIB_STEPS[fib_idx%8]; ratio=FIB_STEPS[(fib_idx+1)%8]/float(f); sides=("XY","YZ","ZX"); out=[]
 for i in range(N_DIM):
  vx,vy,vz=GOLDEN_SIDES[sides[i%3]][(i//3)%4]
  out.append((vx*float(vec[(i*f)%n])+vy*float(vec[(i*f+1)%n])+vz*float(vec[(i*f+2)%n]))/ratio)
 return out
def route_stellation(wave,spec):
 n=len(wave); stride,sign,cut,chiral,depth=(spec[k] for k in ("stride","sign","cut","chiral","depth"))
 max_abs=max((abs(v) for v in wave),default=1.0) or 1.0; comb=[];lw=[];rw=[]
 for i in range(n):
  al=ar=ac=0.0
  for d in range(1,depth+1):
   decay=PHI**(d-1); fwd=float(wave[(i+d*stride)%n]); bwd=float(wave[(i-d*stride)%n])
   al+=fwd/decay; ar+=bwd/decay
   ac+=(fwd/decay if chiral==1 else 0.5*(fwd+bwd)/decay if chiral==2 else (float(wave[i])+fwd+bwd)/(3.0*decay))
  ac*=sign
  if abs(ac)<cut*max_abs: ac=0.0
  comb.append(ac); lw.append(al*sign); rw.append(ar*sign)
 return comb,lw,rw
def embed(text,dim=64):
 """FNV-1a trigram trit embed, parity bench trit_delta_scorer.embed gaia."""
 raw=text.encode("utf-8","ignore"); acc=[0.0]*dim; mask=dim-1
 for i in range(len(raw)):
  h=2166136261
  for b in (raw[i-1] if i else 32,raw[i],raw[i+1] if i+1<len(raw) else 32): h=((h^b)*16777619)&0xFFFFFFFF
  acc[(h>>8)&mask]+=1.0 if h&1 else -1.0
 ab=sorted(abs(v) for v in acc); p95=ab[int(0.95*(dim-1))] or 1.0
 clipped=[max(-p95,min(p95,v)) for v in acc]; scale=(sum(abs(v) for v in clipped)/dim) or 1.0
 trits=[max(-1,min(1,round(v/scale))) for v in clipped]
 pos=bytearray(dim>>3); neg=bytearray(dim>>3)
 for i,q in enumerate(trits):
  bit=1<<(7-(i&7))
  if q>0: pos[i>>3]|=bit
  elif q<0: neg[i>>3]|=bit
 return (bytes(pos),bytes(neg)),pack_i2s_hex(trits),sum(1 for t in trits if t)
def dot_ham(a,b):
 """Bit-plane dot/ham parity bench scorer: a,b=(pos,neg) bytes."""
 dot=ham=0
 for xp,xn,yp,yn in zip(a[0],a[1],b[0],b[1]):
  dot+=((xp&yp).bit_count()+(xn&yn).bit_count())-((xp&yn).bit_count()+(xn&yp).bit_count())
  ham+=(xp^yp).bit_count()+(xn^yn).bit_count()
 return dot,ham
def int_score(dot,ham): return 11*dot-9*ham
def scorer_identity(slug,spec):
 text=f"{slug} {spec['family']} stellation icosahedron trit pack stride{spec['stride']} chiral{spec['chiral']} depth{spec['depth']}"
 trits,hx,energy=embed(text); scores={}
 for dom,seed in DOMAIN_SEEDS.items():
  ct,_,_=embed(seed); d,h=dot_ham(trits,ct); scores[dom]=int_score(d,h)
 best=max(scores,key=scores.get)
 return {"i2s_hex":hx,"energy":energy,"domain_int_scores":scores,"route_domain":best,"route_int_score":scores[best]}
def make_arc_key(model_id,mode,fib_idx,i2s_hex,prev):
 payload=f"{PROTOCOL}|{model_id}|{mode}|{fib_idx}|{i2s_hex}|{prev}".encode()
 return hashlib.blake2b(payload,digest_size=32).hexdigest()
def stellation_row(slug,spec,base_wave,base_pack,prev="genesis"):
 comb,lw,rw=route_stellation(base_wave,spec); pack=junior_absmean(comb)
 return {"slug":slug,**spec,"top3":slug in TOP3_TRIAD,"i2s_hex":pack["i2s_hex"],
  "scale":round(float(pack["scale"]),6),"energy":pack["energy"],
  "ham_pq_vs_base":ham_pq(pack,base_pack),
  "chiral_ham":ham_pq(junior_absmean(lw),junior_absmean(rw)),
  "arc_key":make_arc_key(slug,"linear",3,pack["i2s_hex"],prev),
  "scorer":scorer_identity(slug,spec),"_trits":pack["trits"]}
def top3_majority(rows,slugs=TOP3_TRIAD):
 """TOP3 trit-majority fold: per-cell sign of member sum."""
 sel=[r for r in rows if r["slug"] in slugs]; sums=[0]*N_DIM
 for r in sel:
  for i,t in enumerate(r["_trits"]): sums[i]+=t
 trits=[1 if s>0 else -1 if s<0 else 0 for s in sums]; pack=junior_absmean([float(t) for t in trits])
 agree=[sum(1 for a,b in zip(r["_trits"],trits) if a==b)/N_DIM for r in sel]
 return {"members":list(slugs),"i2s_hex":pack["i2s_hex"],"energy":pack["energy"],
         "trits":trits,"mean_agreement":round(sum(agree)/len(agree),4)}
def signal_wave(name):
 if name=="web3node": return [math.sin(i*PHI) for i in range(N_DIM)]
 if name=="stock":
  rets=[0.02,-0.01,0.03,0.005,-0.02,0.04,0.01,-0.005]
  return [rets[i%8]*25.0*math.cos(i*0.7) for i in range(N_DIM)]
 if name=="landsea": return [math.sin(i*PHI+484/561)-0.5*math.cos(i*513.16/427.94) for i in range(N_DIM)]
 raise ValueError(name)
def comparative_matrix(prev="genesis"):
 matrix={}; identities={}
 for name in ("web3node","stock","landsea"):
  base_wave=linear_golden_wave(signal_wave(name)); base_pack=junior_absmean(base_wave)
  rows=[stellation_row(s,sp,base_wave,base_pack,prev) for s,sp in STELLATIONS.items()]
  top3=top3_majority(rows); all10=top3_majority(rows,tuple(STELLATIONS))
  hams=[r["ham_pq_vs_base"] for r in rows]
  matrix[name]={"base_i2s_hex":base_pack["i2s_hex"],"base_energy":base_pack["energy"],
   "ham_vs_base":{r["slug"]:r["ham_pq_vs_base"] for r in rows},
   "ham_mean":round(sum(hams)/len(hams),2),"ham_min":min(hams),"ham_max":max(hams),
   "closest":rows[hams.index(min(hams))]["slug"],"farthest":rows[hams.index(max(hams))]["slug"],
   "top3_consensus":{k:v for k,v in top3.items() if k!="trits"},
   "all10_consensus":{k:v for k,v in all10.items() if k!="trits"},
   "top3_vs_all10_ham":sum(1 for a,b in zip(top3["trits"],all10["trits"]) if a!=b)}
  if name=="web3node": identities={r["slug"]:{k:v for k,v in r.items() if k!="_trits"} for r in rows}
 note="goldend stellation comparative matrix 10x3 top3 majority"
 return {"protocol":PROTOCOL,"rate":RATE,"bind":BIND,"flags":{k:FLAGS[k] for k in ("mint","socket","fetch","model_pull","ue5_launch","ml_kem")},
  "svd":"none — trit compute only","stellations":len(STELLATIONS),"top3_triad":list(TOP3_TRIAD),
  "identities":identities,"matrix":matrix,
  "close":canonical_close(prev if len(prev)>=7 else "0"*16,matrix["web3node"]["top3_consensus"]["i2s_hex"],note)}

# --- stellations as inference filters (pack80) ---
# All-math reading: each stellation is a linear filter over the
# dim32 wave -- stride permutation, phi-decay depth taps, chiral
# left/right/center combine, sign, cut threshold -- then
# junior_absmean (Winsor-P95) trit quantization. Filtering
# optimization = choose/combine views under the standing integer
# objective key=11*dot-9*ham (pure distance D, 2key=11eq-D):
#   single view / TOP3 fold / all10 fold / best-of-10 by key,
#   energy-bound prune key<=29min(ea,eb)-9(ea+eb) exact,
#   horizon gate abstention, BITCOS/base243 layout by zero frac.
# Data value measured in bench/stellation_filter_bench.py, not
# asserted. Trit/integer only, no SVD, flags false.
from .trit_filter import route_key_planes, key_upper_bound, layout_stream
from .core import gaia_receipt

def _check_wave(wave):
    w=[float(v) for v in wave]
    if len(w)!=N_DIM or any(not math.isfinite(v) for v in w):
        raise ValueError(f"wave must be {N_DIM} finite floats, rejected not repaired")
    return w

def planes_from_trits(trits):
    """Trits -> (pos_int, neg_int, energy), bit i = coord i.
    Disjoint planes, route_key_planes precondition holds."""
    pos=neg=0
    for i,t in enumerate(trits):
        if t not in (-1,0,1): raise ValueError("non-trit rejected, not repaired")
        if t==1: pos|=1<<i
        elif t==-1: neg|=1<<i
    return pos,neg,pos.bit_count()+neg.bit_count()

def stellation_views(wave):
    """All 10 stellation filter views of one dim32 wave.
    Returns {slug: {trits, energy, zero_frac, chiral_ham,
    ham_vs_base, i2s_hex, spec...}}; base = absmean(wave)."""
    w=_check_wave(wave); base=junior_absmean(w); out={}
    for slug,spec in STELLATIONS.items():
        comb,lw,rw=route_stellation(w,spec); pack=junior_absmean(comb)
        out[slug]={**spec,"trits":pack["trits"],"energy":pack["energy"],
            "zero_frac":round(1-pack["energy"]/N_DIM,4),
            "i2s_hex":pack["i2s_hex"],
            "ham_vs_base":ham_pq(pack,base),
            "chiral_ham":ham_pq(junior_absmean(lw),junior_absmean(rw)),
            "layout":layout_stream(pack["trits"])["format"]}
    return out

def fold_views(views,slugs):
    """Trit-majority fold sign(sum) over named views (TOP3/all10).
    Ties/zero-sum -> 0. Same fold as top3_majority, any subset."""
    slugs=tuple(slugs)
    if not slugs or any(s not in views for s in slugs):
        raise ValueError("fold slugs must be non-empty views")
    trits=[]
    for i in range(N_DIM):
        s=sum(views[slug]["trits"][i] for slug in slugs)
        trits.append(1 if s>0 else -1 if s<0 else 0)
    pack=junior_absmean([float(t) for t in trits])
    return {"members":list(slugs),"trits":trits,"energy":pack["energy"],
            "zero_frac":round(1-pack["energy"]/N_DIM,4),
            "i2s_hex":pack["i2s_hex"]}

def view_keys(trits,centroids):
    """Exact integer keys view vs {name: centroid_trits} via
    2-bit_count route_key_planes. Returns {name:key}."""
    vp,vn,ve=planes_from_trits(trits); out={}
    for name,ct in centroids.items():
        cp,cn,ce=planes_from_trits(ct)
        out[name]=route_key_planes(vp,vn,cp,cn,ve,ce)
    return out

def filter_route(wave,centroids,gate_key=None,prev="0"*16):
    """Stellation filtering inference for one wave vs centroids
    (dim32 trit centroids). Strategies scored on same key:
    base (absmean wave), each single view, top3 fold, all10
    fold, best_of_10 (max key over views x centroids, the
    per-row filter-selection optimum). Bound-prune accounting:
    over view x centroid pairs ordered by energy bound desc,
    prune iff bound cannot beat incumbent best key -- exact,
    best key identical to brute force. gate_key: horizon
    abstention, signal=0 when best key < gate."""
    w=_check_wave(wave)
    cents={n:list(t) for n,t in centroids.items()}
    if not cents or any(len(t)!=N_DIM for t in cents.values()):
        raise ValueError(f"centroids must be non-empty dim{N_DIM} trits")
    views=stellation_views(w)
    cand={"base":junior_absmean(w)["trits"]}
    cand.update({s:v["trits"] for s,v in views.items()})
    cand["top3_fold"]=fold_views(views,TOP3_TRIAD)["trits"]
    cand["all10_fold"]=fold_views(views,tuple(STELLATIONS))["trits"]
    strat={}
    for name,trits in cand.items():
        ks=view_keys(trits,cents); best=max(ks,key=ks.get)
        strat[name]={"route":best,"key":ks[best],"keys":ks,
                     "energy":sum(t!=0 for t in trits)}
    # best-of-10 + exact bound prune over view x centroid pairs
    pairs=[]
    for slug,v in views.items():
        vp,vn,ve=planes_from_trits(v["trits"])
        for cname,ct in cents.items():
            cp,cn,ce=planes_from_trits(ct)
            pairs.append((key_upper_bound(ve,ce),slug,cname,vp,vn,ve,cp,cn,ce))
    pairs.sort(key=lambda p:-p[0])
    best=None; evaluated=pruned=0
    for bound,slug,cname,vp,vn,ve,cp,cn,ce in pairs:
        if best is not None and bound<=best["key"]:
            pruned+=1; continue
        evaluated+=1
        k=route_key_planes(vp,vn,cp,cn,ve,ce)
        if best is None or k>best["key"]:
            best={"view":slug,"route":cname,"key":k}
    brute=max(strat[s]["key"] for s in STELLATIONS)
    assert best["key"]==brute, "bound prune must be exact"
    signal=0 if (gate_key is not None and best["key"]<gate_key) else 1
    note=(f"stellation filter best={best['view']} route={best['route']} "
          f"key={best['key']} gate={gate_key} signal={signal}")
    return {"protocol":PROTOCOL,"rate":RATE,"bind":BIND,
        "flags":{k:FLAGS[k] for k in ("mint","socket","fetch","model_pull","ue5_launch","ml_kem")},
        "svd":"none — trit compute only","dim":N_DIM,
        "views":{s:{k:v for k,v in view.items() if k!="trits"}
                 for s,view in views.items()},
        "strategies":strat,"best_of_10":best,
        "prune":{"pairs":len(pairs),"evaluated":evaluated,"pruned":pruned,
                 "prune_rate":round(pruned/max(1,len(pairs)),4),
                 "exact_vs_brute":True},
        "gate_key":gate_key,"signal":signal,
        "receipt":gaia_receipt(note,prev,views[best["view"]]["i2s_hex"])}

def inference_filter(prev="0"*16):
    """Smoke: web3node signal wave vs domain-seed centroids dim32
    (seed embed dim64 truncated to first32, labelled)."""
    cents={}
    for dom,seed in DOMAIN_SEEDS.items():
        wave=linear_golden_wave([float(len(seed)%7+i%5-2) for i in range(N_DIM)])
        cents[dom]=junior_absmean(wave)["trits"]
    r=filter_route(linear_golden_wave(signal_wave("web3node")),cents,
                   gate_key=-160,prev=prev)
    return {"best_of_10":r["best_of_10"],"prune":r["prune"],
            "signal":r["signal"],"close":r["receipt"]["close"],
            "label":"smoke centroids synthetic, bench carries data"}

# --- dim64-native view-space (pack83, filter rule slices 1-3) ---
# route_stellation is dim-agnostic; dim32 views pair-averaged the
# dim64 corpus wave (bottleneck 0.3685 vs dim64 bar 0.5007).
# Filter rule: fixed symmetric transform both sides (view-space
# centroids), soft meteor weights, horizon abstention; never
# per-row select/fold by the scoring key. Bench:
# bench/stellation_dim64_bench.py. Trit only, no SVD.
def stellation_view_dim(wave, slug):
    """One fixed stellation view of a dim32 or dim64 wave.
    Rejected-not-repaired on bad dim/non-finite/unknown slug."""
    if slug not in STELLATIONS:
        raise ValueError(f"unknown stellation {slug!r}, rejected")
    w=[float(v) for v in wave]
    if len(w) not in (N_DIM,CAP_DIM) or any(not math.isfinite(v) for v in w):
        raise ValueError(f"wave must be {N_DIM} or {CAP_DIM} finite floats, rejected not repaired")
    comb,lw,rw=route_stellation(w,STELLATIONS[slug])
    pack=junior_absmean(comb)
    return {"slug":slug,"dim":len(w),"trits":pack["trits"],
            "energy":pack["energy"],
            "zero_frac":round(1-pack["energy"]/len(w),4),
            "i2s_hex":pack["i2s_hex"],
            "layout":layout_stream(pack["trits"])["format"]}

def viewspace_centroids(rows_by_name, slug, weights_by_name=None):
    """Centroids in stellation view space: transform BOTH sides.
    rows_by_name {name:[wave,...]}; optional soft weights
    {name:[w,...]} (e.g. meteor weight) scale each row's vote,
    no per-row selection. Returns {name: centroid_trits}."""
    cents={}
    for name,rows in rows_by_name.items():
        if not rows: raise ValueError(f"empty rows for {name!r}")
        ws=(weights_by_name or {}).get(name)
        if ws is not None and len(ws)!=len(rows):
            raise ValueError("weights must match rows, rejected")
        dim=None; sums=None
        for k,row in enumerate(rows):
            v=stellation_view_dim(row,slug)
            if dim is None: dim=v["dim"]; sums=[0.0]*dim
            elif v["dim"]!=dim: raise ValueError("mixed dims rejected")
            wgt=1.0 if ws is None else float(ws[k])
            if not math.isfinite(wgt) or wgt<0:
                raise ValueError("weights must be finite >=0, rejected")
            for j,t in enumerate(v["trits"]): sums[j]+=wgt*t
        cents[name]=[(1 if x>0 else -1 if x<0 else 0) for x in sums]
    return cents
