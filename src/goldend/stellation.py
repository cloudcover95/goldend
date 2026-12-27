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
