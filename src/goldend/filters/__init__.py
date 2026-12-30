# SPDX-License-Identifier: MIT
"""Filters: Winsor-P95 clip, gamma threshold, ham drift stop."""
from ..core import junior_absmean, ham_pq
def winsor_clip(vals):
    s=sorted(abs(float(v)) for v in vals); cap=s[int((len(s)-1)*0.95)] if s else 0
    return [max(-cap,min(cap,float(v))) for v in vals],cap
def gamma_filter(vals,gamma): return [1 if v>0.5*gamma else -1 if v<-0.5*gamma else 0 for v in vals]
def drift_stop(a,b,threshold=0.5):
    pa,pb=junior_absmean(a),junior_absmean(b); ham=ham_pq(pa,pb); return {"ham":ham,"drift":ham/max(1,2*len(a)),"stop":ham/max(1,2*len(a))>=threshold}
