# SPDX-License-Identifier: MIT
"""Pipelines: fieldcore->pack->receipt chain."""
from ..fieldcore import tick
from ..core import verify_chain, gaia_receipt
def run_pipeline(values_list,runtime="os"):
    rows=[]; prev="0"*16
    for v in values_list:
        t=tick(v,runtime=runtime,prev=prev); r=gaia_receipt(f"pipeline tick active={t['active']} runtime={runtime}",prev,t["i2s_hex"]); rows.append(r); prev=r["close"]
    return {"rows":rows,"tip":prev,"chain_valid":verify_chain(rows)}
