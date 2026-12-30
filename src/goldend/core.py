# SPDX-License-Identifier: MIT
"""Standalone Goldend core extracted from JuniorHome gaia_bus + gaia_receipt_emitter.
Parity: canonical_close, junior_absmean, pack_i2s_hex identical semantics."""
from __future__ import annotations
import datetime, hashlib, hmac, json, os, tempfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional
PROTOCOL="goldend-osai-omega/1"; PROTOCOL_ID=PROTOCOL; RATE=0.05; CANONICAL_RATE=RATE; BIND="127.0.0.1"; CANONICAL_BIND=BIND
FLAGS={"mint":False,"socket":False,"layer_one":False,"fetch":False,"model_pull":False,"ue5_launch":False,"train":False,"ml_kem":False,"docker_default":False,"svd_removed":True}
_GAIA_ENC={0:0,1:1,-1:2}; _GAIA_DEC={0:0,1:1,2:-1,3:0}
_MS_ENC={-1:0,0:1,1:2}; _MS_DEC={0:-1,1:0,2:1,3:0}
def _pack(trits,enc,pad_trit):
 vals=[max(-1,min(1,int(t))) for t in trits]; pad=(4-len(vals)%4)%4; vals+=[pad_trit]*pad
 out=bytearray(len(vals)//4)
 for b in range(len(out)):
  acc=0
  for k in range(4): acc|=enc[vals[b*4+k]]<<(k<<1)
  out[b]=acc
 return bytes(out)
def pack_trits(trits,mode="gaia"):
 return _pack(trits,_GAIA_ENC,0) if mode=="gaia" else _pack(trits,_MS_ENC,0)
def pack_i2s_hex(trits,mode="gaia"): return pack_trits(trits,mode).hex()
def unpack_trits(data,n,mode="gaia"):
 dec=_GAIA_DEC if mode=="gaia" else _MS_DEC; out=[]
 for byte in data:
  for k in range(4): out.append(dec[(byte>>(k<<1))&3])
 return out[:n]
def translate_packed(data,n,src="gaia",dst="ms"): return pack_trits(unpack_trits(data,n,src),dst)
def junior_absmean(values,winsor_p95=True):
 ws=[float(v) for v in values]; n=len(ws)
 if n==0: return {"protocol":PROTOCOL,"rate":RATE,"tier":"T0","scale":0.0,"trits":[],"i2s_hex":"","i2_s_hex":"","i2s_hex_ms":"","pos_mask":0,"neg_mask":0,"energy":0,"active":0,"n":0}
 if winsor_p95:
  s=sorted(abs(w) for w in ws); cap=s[int((n-1)*0.95)]; clipped=[max(-cap,min(cap,w)) for w in ws]
 else: clipped=ws
 scale=sum(abs(w) for w in clipped)/n; pos=neg=active=0; trits=[]
 if scale<1e-12: trits=[0]*n
 else:
  th=0.5*scale
  for i,w in enumerate(clipped):
   t=1 if w>th else -1 if w<-th else 0
   if t==1: pos|=1<<i; active+=1
   elif t==-1: neg|=1<<i; active+=1
   trits.append(t)
 hx=pack_i2s_hex(trits,"gaia")
 return {"protocol":PROTOCOL,"rate":RATE,"tier":"T0","scale":scale,"trits":trits,"i2s_hex":hx,"i2_s_hex":hx,"i2s_hex_ms":pack_i2s_hex(trits,"ms"),"pos_mask":pos,"neg_mask":neg,"energy":active,"active":active,"n":n}
def ham_pq(a,b): return bin(int(a["pos_mask"])^int(b["pos_mask"])).count("1")+bin(int(a["neg_mask"])^int(b["neg_mask"])).count("1")
def canonical_close_256(prev,pack,note):
 """Full 256-bit close (pack94): chain/authenticate on this; the 16-hex
 close is its display alias only (64-bit, ~2^32 birthday bound)."""
 h=hashlib.sha256(); h.update((prev or "").encode())
 if isinstance(pack,str):
  try: h.update(bytes.fromhex(pack)) if pack else None
  except ValueError: h.update(pack.encode())
 elif pack: h.update(bytes(pack))
 h.update((note or "").encode()); return h.hexdigest()
def canonical_close(prev,pack,note):
 return canonical_close_256(prev,pack,note)[:16]
def flagstaff_votes(note,prev,pack,inv=None):
 inv={**{"protocol":PROTOCOL,"rate":RATE,"bind":BIND,**FLAGS},**(inv or {})}
 return {"v1_protocol_id":inv["protocol"]==PROTOCOL,"v2_rate_005":abs(float(inv["rate"])-RATE)<1e-9,"v3_safety_flags_locked":all(inv[k] is False for k in ("mint","socket","layer_one","model_pull","ue5_launch","train")),"v4_loopback_127_only":inv["bind"]==BIND,"v5_pack_bytes_valid":isinstance(pack,(bytes,bytearray)),"v6_structured_note":bool(note and len(note.strip())>=12 and len(prev or "")>=7)}
def last_close(p):
 p=Path(p)
 if not p.is_file(): return "0"*16
 try:
  lines=[l for l in p.read_text().splitlines() if l.strip()]
  return str(json.loads(lines[-1]).get("close") or "0"*16)[:16] if lines else "0"*16
 except Exception: return "0"*16
def last_close_256(p):
 """Full-digest tip if the ledger carries one, else None (legacy rows)."""
 p=Path(p)
 if not p.is_file(): return None
 try:
  lines=[l for l in p.read_text().splitlines() if l.strip()]
  v=json.loads(lines[-1]).get("close_256") if lines else None
  return v if isinstance(v,str) and len(v)==64 else None
 except Exception: return None
def evaluate_and_emit(note,prev="",pack=b"",*,ledger_path=None,invariants_override=None,persist=True):
 target=Path(ledger_path or os.environ.get("JUNIOR_GAIA_LEDGER",str(Path.home()/".juniorhome/gaia_mesh/trit_mcp_receipts.jsonl")))
 prev_r=prev.strip() if prev and prev.strip() else last_close(target)
 prev_256=None if (prev and prev.strip()) else last_close_256(target)
 votes=flagstaff_votes(note,prev_r,pack,invariants_override)
 if not all(votes.values()): return {"ok":False,"votes":votes,"close":"denied_by_flagstaff" if False else ""}
 close_256=canonical_close_256(prev_256 or prev_r,bytes(pack),note); close=close_256[:16]
 row={"protocol":PROTOCOL,"ts_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"rate":RATE,"train":False,"prev":prev_r,"prev_256":prev_256,"pack_hex":bytes(pack).hex(),"note":note,"votes_passed":6,"close":close,"close_256":close_256,"security_profile":"local_loopback"}
 if persist:
  try:
   target.parent.mkdir(parents=True,exist_ok=True)
   with target.open("a") as f: f.write(json.dumps(row,separators=(",",":"))+"\n")
  except OSError: pass
 return {"ok":True,"votes":votes,"close":close,"close_256":close_256,"row":row}
def emit(note,prev="",pack=b""):
 r=evaluate_and_emit(note,prev,pack); return r["close"] if r["ok"] else "denied_by_flagstaff"
def verify_row(row):
 # Constant-time; full256 checked whenever present (pack94). Legacy rows
 # without close_256 verify on the alias only -- local tamper evidence,
 # never cross-boundary authentication (see goldend.security).
 eff=row.get("prev_256") or row.get("prev","")
 full=canonical_close_256(eff,row.get("pack_hex",""),row.get("note",""))
 if not hmac.compare_digest(full[:16],str(row.get("close") or "")): return False
 c256=row.get("close_256")
 return c256 is None or (isinstance(c256,str) and hmac.compare_digest(full,c256.lower()))
def verify_chain(rows):
 if not all(verify_row(r) for r in rows): return False
 for i in range(1,len(rows)):
  a,b=rows[i-1],rows[i]
  if b.get("prev_256") and a.get("close_256"):
   if not hmac.compare_digest(str(b["prev_256"]),str(a["close_256"])): return False
  elif b.get("prev")!=a.get("close"): return False
 return True
def gaia_receipt(note,prev="0000000000000000",pack_hex="",prev_256=None,security_profile="local_loopback"):
 votes=flagstaff_votes(note,prev,bytes.fromhex(pack_hex) if pack_hex else b"")
 close_256=canonical_close_256(prev_256 or prev,pack_hex,note)
 return {"protocol":PROTOCOL,"rate":RATE,"bind":BIND,"flags":dict(FLAGS),"votes":votes,"votes_passed":sum(votes.values()),"prev":prev,"prev_256":prev_256,"pack_hex":pack_hex,"note":note,"close":close_256[:16],"close_256":close_256,"security_profile":security_profile}
__all__=["PROTOCOL","PROTOCOL_ID","RATE","CANONICAL_RATE","BIND","CANONICAL_BIND","FLAGS","pack_trits","pack_i2s_hex","unpack_trits","translate_packed","junior_absmean","ham_pq","canonical_close","canonical_close_256","flagstaff_votes","last_close","last_close_256","evaluate_and_emit","emit","verify_row","verify_chain","gaia_receipt"]
