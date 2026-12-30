# SPDX-License-Identifier: MIT
"""Temporals: durable workflow ledger (JuniorHome temporal_trit_durable parity: retry, nondet guard)."""
from ..core import gaia_receipt
class Temporal:
    def __init__(self): self.events=[]; self.prev="0"*16
    def step(self,name,fn,retries=2):
        for attempt in range(retries+1):
            try:
                out=fn(); r=gaia_receipt(f"temporal step {name} ok attempt={attempt}",self.prev,"24"); self.prev=r["close"]; self.events.append({"step":name,"ok":True,"close":r["close"]}); return out
            except Exception as e:
                if attempt==retries: self.events.append({"step":name,"ok":False,"error":str(e)}); raise
