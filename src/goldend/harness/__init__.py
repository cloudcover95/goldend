# SPDX-License-Identifier: MIT
"""Agent/swarm harness: alignment->work->verify, schema-fixed."""
from ..core import gaia_receipt, flagstaff_votes
PHASES=["alignment","work","verify","synthesize"]
def run_slice(name,work,prev="0"*16):
    votes=flagstaff_votes(f"harness slice {name} alignment",prev,b"\x24")
    if not all(votes.values()): return {"ok":False,"phase":"alignment","votes":votes}
    result=work(); r=gaia_receipt(f"harness slice {name} verified",prev,"24")
    return {"ok":True,"phases":PHASES,"result":result,"close":r["close"]}
