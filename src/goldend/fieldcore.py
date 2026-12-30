# SPDX-License-Identifier: MIT
"""FieldCore n=32 cap=64 backend trit-energy. Parity: JuniorHome kernel/fieldcore/core.py _winsor_pack/tick (tick truncates to N)."""
from .core import junior_absmean, gaia_receipt, PROTOCOL, RATE
N=32; CAP=64; BACKEND="trit-energy"
def winsor_pack(values):
    vals=[float(v) for v in values][:CAP]; pad=(4-len(vals)%4)%4; vals+=[0.0]*pad
    if not vals: return {"gamma":0.0,"i2s_hex":"","active":0}
    p=junior_absmean(vals); return {"gamma":round(p["scale"],6),"i2s_hex":p["i2s_hex"],"active":p["active"],"trits":p["trits"]}
def tick(values,runtime="os",pin="",prev="0"*16):
    pack=winsor_pack(list(values)[:N] if len(values)>N else values)
    r=gaia_receipt(f"fieldcore_tick runtime={runtime} active={pack['active']}",prev,pack["i2s_hex"])
    return {"type":"fieldcore_tick","n":N,"cap":CAP,"backend":BACKEND,"runtime":runtime,"pin":pin,**pack,"gaia_close":r["close"],"protocol":PROTOCOL,"rate":RATE,"model_pull":False}
def status(): return {"n":N,"cap":CAP,"backend":BACKEND,"protocol":PROTOCOL,"model_pull":False}
