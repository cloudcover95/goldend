# SPDX-License-Identifier: MIT
"""Actives: Activepieces flows (parity activepieces_trit_flows: quant lock all triggers, strict HH:MM)."""
PIECES=["piece:junior-mce","piece:trit-pack","piece:temporal-durable","piece:subagent-swarm","piece:calc-fastpath","piece:obsidian-vault"]
def parse_hhmm(s):
    if s is None: return None
    p=str(s).split(":")
    if len(p)!=2 or not all(x.isdigit() and len(x)==2 for x in p): raise ValueError("HH:MM")
    h,m=int(p[0]),int(p[1])
    if h>23 or m>59: raise ValueError("HH:MM range")
    return h*60+m
def quant_locked(hhmm,touches_quant=True):
    if not touches_quant: return False
    t=parse_hhmm(hhmm); return t is not None and 7*60+5<=t<9*60+5
def run_flow(flow_id,trigger,hhmm=None,touches_quant=False):
    if quant_locked(hhmm,touches_quant): return {"flow":flow_id,"trigger":trigger,"ok":False,"blocked":"quant_lock"}
    return {"flow":flow_id,"trigger":trigger,"ok":True,"pieces":PIECES}
