# SPDX-License-Identifier: MIT
"""Pack111 convergence: StoneField x FieldCore, parsing channels,
GEP/GEPA, ET scheduler saga, MCP draft bridge, MCE probe, dual-window
culling, inference architecture. Canonical corrections to Cloud draft:
gaia I2_S 0->0 +1->1 -1->2 (draft -1->0/0->1/+1->2 is MS labelled),
base243 MSB acc*3+v via scaling.pack_trits5, registry28/22 Land26
Sea27 goldend28 FrameForge23 pin:gated AGI_SDK15, ham=trit positions,
external speeds unmeasured, MemSys/Omega clone gates held concepts
only, no notebook sign-in, no daemon/pull, apply=False default,
ternary never key/secret, close_256 authoritative close16 alias."""
from __future__ import annotations
import ast, datetime, hashlib, importlib.util, json, math, re, shutil, sqlite3, time
from collections import deque
from pathlib import Path
from zoneinfo import ZoneInfo
from .core import PROTOCOL, RATE, BIND, FLAGS, junior_absmean, pack_trits, unpack_trits, canonical_close_256, gaia_receipt
from .stars import choose_layout, pack_layout, unpack_layout, REGISTRY
from .scaling import pack_trits5, unpack_trits5
from .context_reconcile import CANONICAL
from . import context_culler as cc

CORRECTIONS = {
 "gaia_i2s": "0->0 +1->1 -1->2 LSB-first; draft map is MS export labelled",
 "base243": "canonical MSB acc*3+v (scaling.pack_trits5), not LSB mul",
 "registry": "28 slots/22 pin:live Land26 Sea27 goldend28; draft registry25/no-sea stale",
 "frameforge": "slot23 pin:gated; AGI_SDK15",
 "ham": "differing trit positions, not popcnt(a^b)",
 "mcp": "2026-07-28 semantics labelled draft/local, no daemon contacted",
 "external_speeds": "bitnet.cpp/mlx-ternary/llama.cpp/docling/build123d probed only, speeds unmeasured here",
 "gates_held": CANONICAL["gates_held"], "notebook_signin": False,
 "token_estimates": "chars/4 labelled estimate, not tokenizer count",
}
BINARY_EXTS = {".gguf",".int8",".blend",".glb",".stl",".parquet",".so",".dylib",".bin",".step",".3mf"}
FORBIDDEN = ("01_legal","02_assets","juniorsolana","docker.sock")
CHANNELS111 = {"fetch":("doc_markdown",6),"drive":("telemetry_jsonl",17),
 "memsys":("verbatim_jsonl",5),"omega":("cad_parametric",7),"agi":("prompt_plan",15)}

def gaia_tick(scale): return max(0.35, round(float(scale)*0.97,6))
def energy(t): return sum(1 for x in t if x)
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def ham_trits(a,b): return sum(1 for x,y in zip(a,b) if x!=y)
def text_signal(text,dim=32):
    acc=[0.0]*dim; raw=text.encode()
    for i,b in enumerate(raw):
        h=int.from_bytes(hashlib.blake2b(bytes((b,i&255,(i>>8)&255)),digest_size=8).digest(),"little")
        acc[h%dim]+= (1.0 if (h>>16)&1 else -1.0)*(1+((h>>24)&255)/255)
    return acc
def text_trits(text,dim=32): return junior_absmean(text_signal(text,dim))["trits"]

class FieldCoreRing:
    """Hot ring n=32 cap=64 trit-energy, gaia_tick damping."""
    def __init__(self,n=32,cap=64): self.n=n;self.cap=cap;self.ring=deque(maxlen=cap);self.zoom=1.0
    def ingest(self,cell_id,domain,value):
        sig=(list(map(float,value))[:self.n]+[0.0]*self.n)[:self.n] if isinstance(value,(list,tuple)) else text_signal(str(value),self.n)
        p=junior_absmean(sig); self.zoom=gaia_tick(self.zoom)
        cell={"cell_id":cell_id,"domain":domain,"trits":tuple(p["trits"]),
              "i2s_hex":p["i2s_hex"],"i2s_hex_ms":p["i2s_hex_ms"],
              "energy":p["energy"],"zero_fraction":round(1-p["energy"]/self.n,4),
              "zoom_scale":self.zoom,"n":self.n,"cap":self.cap}
        self.ring.append(cell); return cell
    def snapshot(self): return list(self.ring)

class StoneFieldStore:
    """Immutable cold anchor, adaptive layout hysteresis, close_256 chain,
    exact zero-FN energy-bound search min(Eq,Er)<theta prunes."""
    def __init__(self): self.records=[];self.head="0"*64;self.prev_fmt=None
    def crystallize(self,record_id,domain,trits,metadata=None):
        trits=[int(t) for t in trits]
        if any(t not in (-1,0,1) for t in trits): raise ValueError("trit")
        z=sum(1 for t in trits if not t)/max(1,len(trits))
        fmt=choose_layout(z,prev=self.prev_fmt)["format"]; self.prev_fmt=fmt
        packed=pack_layout(trits,fmt=fmt)
        if unpack_layout(packed)!=trits: raise RuntimeError("roundtrip")
        body={"record_id":record_id,"domain":domain,"n":len(trits),
              "energy":energy(trits),"zero_fraction":round(z,4),"codec":fmt,
              "payload_hex":packed["data_hex"],"nnz":packed.get("nnz"),
              "ternary_as_key":False,"metadata":metadata or {}}
        pack_sha=hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()
        note=f"receipt: stonefield111 | id={record_id} | codec={fmt} | rate=0.05"
        close=canonical_close_256(self.head,pack_sha,note)
        rec={**body,"prev_close_256":self.head,"close_256":close,"close":close[:16]}
        self.records.append(rec); self.head=close; return rec
    def search(self,query,theta_dot=1,top_k=5,domain=None):
        eq=energy(query); evaluated=pruned=0; hits=[]
        for r in self.records:
            if domain and r["domain"]!=domain: continue
            evaluated+=1
            if min(eq,r["energy"])<theta_dot: pruned+=1; continue
            tr=unpack_layout({"format":r["codec"],"n":r["n"],"nnz":r["nnz"],"data_hex":r["payload_hex"]})
            s=dot(query,tr)
            if s>=theta_dot: hits.append({"record_id":r["record_id"],"domain":r["domain"],"dot":s,"energy":r["energy"],"codec":r["codec"],"close_256":r["close_256"]})
        hits.sort(key=lambda h:(-h["dot"],h["record_id"]))
        return {"query_energy":eq,"theta_dot":theta_dot,
                "filter_stats":{"evaluated":evaluated,"pruned":pruned,"zero_false_negatives":True},
                "hits":hits[:top_k]}

def validate_path(source):
    low=str(source).lower()
    if any(low.startswith(p) for p in ("http://","https://","s3://","gs://")): raise ValueError("remote rejected")
    if any(t in low for t in FORBIDDEN): raise ValueError("forbidden path")
    return str(source)
def classify(source):
    ext=Path(str(source)).suffix.lower()
    if ext in BINARY_EXTS: return "binary_opaque"
    if ext in {".py",".c",".h",".rs",".js",".ts"}: return "code_ast"
    if ext in {".scad",".gltf",".toml"}: return "cad_parametric"
    if ext in {".jsonl",".json",".csv"}: return "telemetry_jsonl"
    return "doc_markdown"
def parse_payload(source,text="",domain="fetch",channel=None,dim=64):
    src=validate_path(source); ch=channel or classify(src)
    if ch=="binary_opaque":
        return {"ok":True,"channel":ch,"source":src,"routed_to_text_index":False,"chunks":[]}
    blocks=[]
    if ch=="code_ast" and src.endswith(".py"):
        try:
            tree=ast.parse(text); lines=text.splitlines()
            for node in tree.body:
                if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                    blocks.append(("\n".join(lines[node.lineno-1:(node.end_lineno or node.lineno)]),
                                   {"symbol":node.name,"kind":type(node).__name__}))
        except SyntaxError: pass
    elif ch=="telemetry_jsonl":
        for i,ln in enumerate(text.splitlines(),1):
            if ln.strip():
                try: blocks.append((json.dumps(json.loads(ln),sort_keys=True),{"line":i}))
                except Exception: blocks.append((ln.strip(),{"line":i,"raw":True}))
    elif ch=="cad_parametric":
        blocks=[(p.strip(),{"kind":"cad_block"}) for p in re.split(r"\n\s*\n+",text) if p.strip()]
    else:
        blocks=[(p.strip(),{"kind":"doc_block"}) for p in re.split(r"\n\s*\n+",text) if p.strip()]
    if not blocks and text.strip(): blocks=[(text.strip(),{"kind":"text"})]
    chunks=[]
    for i,(body,meta) in enumerate(blocks):
        tr=text_trits(body,dim); z=sum(1 for t in tr if not t)/dim
        chunks.append({"chunk_id":f"{ch}:{i:06d}","channel":ch,"source":src,
          "domain":domain,"content":body,"metadata":meta,"trits":tr,
          "energy":energy(tr),"i2s_hex":pack_trits(tr,"gaia").hex(),
          "cold_layout":choose_layout(z)["format"],
          "sha256":hashlib.sha256(body.encode()).hexdigest()})
    return {"ok":True,"channel":ch,"source":src,"routed_to_text_index":True,"chunks":chunks}
def search_chunks(query,chunks,min_dot=6,top_k=8,dim=64):
    q=text_trits(query,dim); eq=energy(q); pruned=evaluated=0; hits=[]
    for c in chunks:
        if min(eq,c["energy"])<min_dot: pruned+=1; continue
        evaluated+=1; s=dot(q,c["trits"])
        if s>=min_dot: hits.append({"chunk_id":c["chunk_id"],"domain":c["domain"],"dot":s,"preview":c["content"][:120]})
    hits.sort(key=lambda h:(-h["dot"],h["chunk_id"]))
    return {"filter_stats":{"pruned":pruned,"evaluated":evaluated,"total":len(chunks),"zero_false_negatives":True},"hits":hits[:top_k]}

# GEP/GEPA batched parallel proposals + anti-bloat
def gdi(c,max_tokens=128,bloat=0.08):
    base=.35*c["quality"]+.30*c["usage"]+.20*c["coherence"]+.15*c["recency"]
    return round(max(0.0,base-bloat*max(0,(c["token_len"]-max_tokens)/max_tokens)),6)
def pareto(cands,max_tokens=128):
    scored=[(c,gdi(c,max_tokens),round(1/(1+c["token_len"]/max_tokens),6)) for c in cands]
    out=[]
    for i,(c,g,comp) in enumerate(scored):
        if any(j!=i and gj>=g and cj["coherence"]>=c["coherence"] and compj>=comp
               and (gj>g or cj["coherence"]>c["coherence"] or compj>comp)
               for j,(cj,gj,compj) in enumerate(scored)): continue
        out.append({**c,"gdi":g,"compactness":comp})
    return sorted(out,key=lambda r:(-r["gdi"],-r["compactness"],r["candidate_id"]))
def batched_proposals(parents,per_parent=3):
    """Deterministic parallel reflective proposals (no model call)."""
    out=[]
    for p in parents:
        for k in range(per_parent):
            out.append({"candidate_id":f"{p['candidate_id']}-p{k}","parent_id":p["candidate_id"],
              "policy_text":p["policy_text"]+(f" [asi:{p.get('asi','tighten')}]" if k==0 else ""),
              "quality":min(1,p["quality"]+0.01*k),"usage":p["usage"],
              "coherence":min(1,p["coherence"]+0.005*k),"recency":p["recency"],
              "token_len":max(8,p["token_len"]-8*k),"asi":p.get("asi","")})
    return out

ET=ZoneInfo("America/Indiana/Indianapolis")
SLOTS=[{"slot_id":"overnight_memsys_stonefield","hour":1,"minute":0,"domain":"memsys"},
 {"slot_id":"equal_swarm_mce_parity","hour":4,"minute":15,"domain":"agi"},
 {"slot_id":"fsd_drive_stars_sweep","hour":8,"minute":0,"domain":"drive","cad_heavy":True},
 {"slot_id":"tue_thu_fetch_cleanup","hour":10,"minute":25,"domain":"fetch","weekdays":(1,3),"cooldown":True},
 {"slot_id":"omega_cad_manifest_gate","hour":13,"minute":0,"domain":"omega","cad_heavy":True,"elicit":True},
 {"slot_id":"daily_stars_gep_crystallize","hour":16,"minute":45,"domain":"agi","cooldown":True}]
def admission(slot,now,temp_c=55,soc=100,since_commit=None,apply=False,confirmed=False):
    if now.weekday() not in slot.get("weekdays",range(7)):
        return {"admit":False,"status":"HELD","action":"SKIP_WEEKDAY","thermal_lane":"NOMINAL"}
    lane="SURVIVAL_TRACK_C" if temp_c>=84 or soc<20 else "THERMAL_GUARD_SHED_CAD" if temp_c>=72 else "NOMINAL"
    mins=now.hour*60+now.minute
    if 425<=mins<=545: return {"admit":False,"status":"HELD","action":"HOLD_QUANT_WINDOW_ET","thermal_lane":lane}
    if slot.get("cooldown") and since_commit is not None and since_commit<43200:
        return {"admit":False,"status":"HELD","action":"NO_GAP_SKIP","thermal_lane":lane}
    if lane=="SURVIVAL_TRACK_C" and slot["domain"] not in ("memsys","os"):
        return {"admit":False,"status":"HELD","action":"SHED_SURVIVAL_TRACK_C","thermal_lane":lane}
    if lane=="THERMAL_GUARD_SHED_CAD" and slot.get("cad_heavy"):
        return {"admit":False,"status":"HELD","action":"SHED_THERMAL_CAD","thermal_lane":lane}
    if apply and slot.get("elicit") and not confirmed:
        return {"admit":False,"status":"INPUT_REQUIRED","action":"MCP_ELICITATION_REQUIRED","thermal_lane":lane}
    return {"admit":True,"status":"RUNNING","action":"EXECUTE","thermal_lane":lane}
class SchedulerRuntime:
    def __init__(self,wal_path=None): self.wal_path=wal_path;self.tasks={}
    def dispatch(self,slot,steps=(),now=None,temp_c=55,soc=100,since_commit=None,apply=False,confirmed=False,prev="0"*64):
        ts=(now or datetime.datetime.now(ET)).astimezone(ET)
        adm=admission(slot,ts,temp_c,soc,since_commit,apply,confirmed)
        state={"slot_id":slot["slot_id"]}; done=[]; comp=[]; failed=None; status=adm["status"]
        if adm["admit"]:
            for sid,run,undo in steps:
                try: state[sid]=run(state); done.append((sid,undo))
                except Exception as e:
                    failed=sid; status="ROLLED_BACK"
                    for dsid,dundo in reversed(done):
                        if dundo: dundo(state); comp.append(dsid)
                    break
            if not failed: status="COMPLETED"
        tid=hashlib.sha256(f"{slot['slot_id']}|{ts.isoformat()}|{prev}".encode()).hexdigest()[:24]
        body={"protocol":PROTOCOL,"rate":RATE,"bind":BIND,"task_id":tid,"slot_id":slot["slot_id"],
              "ts_et":ts.isoformat(),"status":status,"admission":adm,"apply":bool(apply),
              "failed_step":failed,"lifo_compensated":comp,"watts_measured":False}
        sha=hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()
        close=canonical_close_256(prev,sha,f"receipt: scheduler111 | task={tid} | status={status} | rate=0.05")
        rec={**body,"ok":failed is None,"close_256":close,"close":close[:16]}
        self.tasks[tid]=rec
        if apply and self.wal_path and status in ("COMPLETED","HELD","ROLLED_BACK","INPUT_REQUIRED"):
            p=Path(self.wal_path); p.parent.mkdir(parents=True,exist_ok=True)
            con=sqlite3.connect(str(p))
            try:
                con.execute("PRAGMA journal_mode=WAL")
                con.execute("CREATE TABLE IF NOT EXISTS tasks111(task_id TEXT PRIMARY KEY,status TEXT,close_256 TEXT,payload TEXT)")
                con.execute("INSERT OR REPLACE INTO tasks111 VALUES(?,?,?,?)",(tid,status,close,json.dumps(rec,sort_keys=True))); con.commit()
            finally: con.close()
        return rec

def probe_compute():
    mods={m:importlib.util.find_spec(m) is not None for m in
          ("mlx","mlx_ternary","numpy","triton","docling","fitz","build123d","trimesh")}
    bins={b:shutil.which(b) is not None for b in ("llama-cli","bitnet-cli","ollama","blender","cc")}
    track=("Track_A_Metal_Ternary" if mods["mlx_ternary"] else
           "Track_A_CPU_I2S_TL2" if bins["cc"] else "Track_C_T0_Stdlib")
    return {"python_modules":mods,"local_binaries":bins,"recommended_track":track,
            "model_pull":False,"watts_measured":False,"m4_claimed":False,
            "external_speeds":"unmeasured_here"}

def dual_window_culling():
    """MemSys/Fetch dual-window: context cull + response loop, verbatim
    vault, prefix-stable, token estimates labelled. No daemon/KV."""
    chunks=[f"memsys verbatim drawer {i} trit stonefield recall anchor" for i in range(40)]
    chunks+= [f"fetch doc chunk {i} parsing channel layout router" for i in range(40)]
    r=cc.cull_context("memsys stonefield recall",chunks,budget_tokens=512)
    vault=cc.VerbatimVault() if hasattr(cc,"VerbatimVault") else None
    resp=cc.cull_response(["same answer block"]*5)
    fetch=cc.fetch_cull("stonefield recall",["stonefield recall anchor text "*20,
                                            "unrelated drive telemetry "*20])
    return {"context":r,"response_signal":resp.get("signal"),
            "fetch_keys":sorted(fetch) if isinstance(fetch,dict) else str(type(fetch)),
            "prefix_stable":r.get("prefix_stable"),"token_estimates":"labelled_chars_div4",
            "daemon_contacted":False,"kv_touched":False,
            "registry":"28/22 Land26 Sea27 goldend28 (not 25/no-sea)"}

class McpDraftBridge:
    """MCP 2026-07-28 semantics labelled draft/local stdio-shaped dicts.
    No socket/daemon; apply elicitation via InputRequiredResult."""
    VERSION="2026-07-28-draft-local"
    TOOLS=[{"name":"mce_compute_probe","access":"read_only"},
           {"name":"stonefield_search","access":"read_only"},
           {"name":"scheduler_dispatch_task","access":"elicitation_gated"}]
    def __init__(self): self.fc=FieldCoreRing();self.sf=StoneFieldStore();self.sched=SchedulerRuntime()
    def handle(self,req):
        rid=req.get("id"); method=req.get("method",""); params=req.get("params") or {}
        blob=json.dumps(params).lower()
        if any(t in blob for t in FORBIDDEN+("0.0.0.0",)) or params.get("model_pull") is True:
            return {"jsonrpc":"2.0","id":rid,"error":{"code":-32001,"message":"fail-closed"}}
        if method in ("server/discover","initialize"):
            result={"protocolVersion":self.VERSION,"draft_semantics":True,
                    "serverInfo":{"name":"juniorhome-convergence111","protocol":PROTOCOL},
                    "capabilities":{"tools":{},"extensions":{"io.modelcontextprotocol/tasks":{"supported":True}},
                                    "elicitation":{"via":"InputRequiredResult"}}}
        elif method=="tools/list": result={"tools":self.TOOLS,"write_tools":[]}
        elif method=="tasks/get":
            t=self.sched.tasks.get(str(params.get("task_id","")))
            if not t: return {"jsonrpc":"2.0","id":rid,"error":{"code":-32004,"message":"unknown task"}}
            result={"task":t}
        elif method=="tools/call":
            name=params.get("name"); args=params.get("arguments") or {}
            if name=="mce_compute_probe": result={"content":probe_compute(),"isError":False}
            elif name=="scheduler_dispatch_task":
                slot=next((s for s in SLOTS if s["slot_id"]==args.get("slot_id")),None)
                if not slot: result={"content":"unknown slot","isError":True}
                else:
                    task=self.sched.dispatch(slot,steps=(("probe",lambda st:probe_compute(),None),),
                        temp_c=float(args.get("temp_c",55)),apply=bool(args.get("apply",False)),
                        confirmed=bool(args.get("operator_confirmed",False)))
                    if task["status"]=="INPUT_REQUIRED":
                        result={"type":"InputRequiredResult","elicitation":{"requiredFields":["operator_confirmed"]},
                                "task_handle":{"task_id":task["task_id"],"status":task["status"]},"isError":False}
                    else: result={"content":task,"task_handle":{"task_id":task["task_id"],"status":task["status"]},"isError":False}
            else: result={"content":"unknown tool","isError":True}
        else: return {"jsonrpc":"2.0","id":rid,"error":{"code":-32601,"message":"method not found"}}
        return {"jsonrpc":"2.0","id":rid,"result":result} if rid is not None else None

def inference_architecture():
    return {"track_a":"in-house ternary 4B unproven, GOPS wall, trit-pack base243/BITCOS",
            "track_b":"gated external local teacher, operator weights loopback, no silent cross-fallback",
            "track_c":"deterministic T0 stdlib / T2 C11 optional parity",
            "filter_rule":"native dim64 identity + horizon abstain + soft all-row; never per-row key select",
            "scaling":"6M flip config; 4B residency fits, GOPS binds; watts unmeasured"}

def audit():
    fc=FieldCoreRing(); sf=StoneFieldStore()
    dense=[1,-1,1,0,-1,1,1,-1]*4; sparse=[0,0,0,1,0,0,-1,0]*4
    r1=sf.crystallize("dense","fetch",dense); r2=sf.crystallize("sparse","memsys",sparse)
    s=sf.search(dense,theta_dot=12)
    brute=[r["record_id"] for r in sf.records if dot(dense,unpack_layout({"format":r["codec"],"n":r["n"],"nnz":r["nnz"],"data_hex":r["payload_hex"]}))>=12]
    cands=[{"candidate_id":"bloated","parent_id":"root","policy_text":"x "*100,"quality":.9,"usage":.8,"coherence":.85,"recency":.9,"token_len":240,"asi":"bloat"},
           {"candidate_id":"compact","parent_id":"root","policy_text":"tight","quality":.89,"usage":.82,"coherence":.92,"recency":.95,"token_len":36,"asi":"concise"}]
    front=pareto(cands,128); props=batched_proposals(front,2)
    parsed=parse_payload("docs/x.md","# MemSys\n\nverbatim stonefield recall\n","memsys")
    opaque=parse_payload("m.gguf","bin")
    dual=dual_window_culling()
    checks={
     "gaia_canonical":pack_trits([0,1,-1,0],"gaia").hex()=="24" and pack_trits([0,1,-1,0],"ms").hex()=="49",
     "base243_msb":unpack_trits5(pack_trits5(dense),len(dense))==dense,
     "registry28":REGISTRY["slots"]==28 and CANONICAL["registry_slots"]==28,
     "zero_fn_prune":s["filter_stats"]["pruned"]==1 and [h["record_id"] for h in s["hits"]]==brute,
     "chain256":r2["prev_close_256"]==r1["close_256"] and len(r2["close_256"])==64,
     "pareto_anti_bloat":front[0]["candidate_id"]=="compact" and len(props)==2*len(front),
     "parsing_opaque":opaque["routed_to_text_index"] is False and bool(parsed["chunks"]),
     "dual_window":dual["prefix_stable"] is True and dual["daemon_contacted"] is False,
     "flags_false":not any(v for k,v in FLAGS.items() if k!="svd_removed"),
     "gates_held":CANONICAL["gates_held"]==["memsys_clone","omega_repo"]}
    return {"ok":all(checks.values()),"checks":checks,"search":s,"frontier":front,
            "dual_window":{k:dual[k] for k in ("response_signal","prefix_stable","token_estimates","registry")},
            "corrections":CORRECTIONS,"compute":probe_compute(),
            "architecture":inference_architecture(),"channels":CHANNELS111}
def inference(prev="0"*16):
    a=audit(); note=f"convergence111 ok={a['ok']} ecosystem62 prune{s['pruned'] if (s:=a['search']['filter_stats']) else 0} registry28 gates held"
    r=gaia_receipt(note,prev,hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol":PROTOCOL,"rate":RATE,"bind":BIND,"flags":dict(FLAGS),
            "ecosystem_modules":62,"audit_ok":a["ok"],"checks":a["checks"],
            "search":a["search"],"frontier":a["frontier"],"dual_window":a["dual_window"],
            "corrections":a["corrections"],"compute":a["compute"],
            "architecture":a["architecture"],"watts_measured":False,
            "receipt":r,"close":r["close"]}
if __name__=="__main__":
    import sys; r=inference(); print(json.dumps(r,indent=1,default=str)); sys.exit(0 if r["audit_ok"] else 1)
