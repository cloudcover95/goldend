# SPDX-License-Identifier: MIT
"""AGI_SDK/JuniorAGI_SDK internalized: ModelRouter PORTS/profiles/route
parity + agent_trit local trit-energy formula (no home-file read, no SVD).
Model-agnostic: any local generator, model_pull/ue5 locked false."""
from __future__ import annotations
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output
PORTS=["JuniorBitNetFieldCore","JuniorAstra","JuniorBitNetDraft",
 "JuniorGaia","JuniorFable","JuniorOSai"]
PROFILES={"apple_silicon":{"precision":"ternary","max_size":"70B"},
 "jetson":{"precision":"int4","max_size":"30B"},
 "solana_mobile":{"precision":"int4","max_size":"13B"}}
AGI_PROTOCOL={"protocol":PROTOCOL,"rate":RATE,"bind":BIND,"flags":dict(FLAGS),
 "slots":[15,16],"plane":"os",
 "generator":"callable(context)->floats|trits, model_pull=false"}
def list_ports(): return list(PORTS)
def route(task,hardware="apple_silicon"):
 t=(task or "").lower()
 profile=PROFILES.get(hardware,PROFILES["apple_silicon"])
 port="JuniorGaia" if any(k in t for k in ("gaia","companion","portrait","goldend")) else PORTS[1]
 return {"port":port,"profile":dict(profile),"ue5_launch":False,
  "omega_mesh":"stub","compute":"JuniorLLM"}
def trit_energy(note="AGI_SDK"):
 xs=[((ord(c)%5)-2)/2.0 for c in note[:32]] or [0.0]
 gamma=sum(abs(x) for x in xs)/len(xs) or 1.0
 zeros=sum(1 for x in xs if int(round(x/gamma))==0)
 return {"step":"trit-energy","energy":round(1.0-zeros/len(xs),3),
  "source":"local","svd_1024":False,"model_pull":False}
def inference(task="goldend companion",hardware="apple_silicon",prev="0"*16):
 r=route(task,hardware); e=trit_energy(task)
 trits=[1 if r["port"]=="JuniorGaia" else 0,1 if e["energy"]>=0.5 else -1,0,1]
 pack=pack_i2s_hex(trits)
 note=f"agi port={r['port']} energy={e['energy']} model_pull=false ue5=false"
 return {"route":r,"energy":e,"i2s_hex":pack,
  "receipt":gaia_receipt(note,prev,pack)}
def generate_route(generator,task="goldend",prev="0"*16):
 """4 trits (route,energy,pull,ue5); pull/ue5 +1 never legal."""
 if not callable(generator): raise ValueError("generator must be a local callable")
 q=quantize_generator_output(generator({"task":task,"ports":PORTS,
  "protocol":AGI_PROTOCOL}),n=4)
 t=q["trits"]; legal=t[2]!=1 and t[3]!=1
 note=f"agi generate trits={t} legal={legal} model_pull=false ue5=false"
 return {"accepted":legal,"trits":t,"i2s_hex":q["i2s_hex"],
  "receipt":gaia_receipt(note,prev,q["i2s_hex"])}
