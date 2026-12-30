# SPDX-License-Identifier: MIT
"""freedman_dualparity121 — the V301 Freedman ladder,
modernized to a dual-parity lean trit scoring/filtering
manager under the goldend protocol.

Legacy form (V301 sov_omni_kernel.map_freedman_ladder):
D_k = sqrt( sum_r S_r^2 * (Vt[r,k] - Vt[r,std])^2 ) — an
energy-weighted distance from a standard-candle column
in a reduced SVD temporal basis. Two legacy defects are
NOT carried over: the SVD basis itself (JUNIOR_SVD=0 in
the active path) and the wrong-axis indexing the audit
found in the V301 line (an explicit axis contract below
raises on dim mismatch instead of silently slicing).

Modern form, structurally faithful:
- basis: trit signatures (junior_absmean) on separated
  pos/neg planes instead of Vt rows;
- energy weight: per-entry active energy (er) plays the
  S_r^2 role — reported per rung and as an energy-share
  weighted distance;
- distance: EXACT dual-parity Tanimoto (parity_tanimoto
  120 counts; J = (a-d)/U as a Fraction, polarity kept:
  agree mass a/U and oppose mass d/U reported separately,
  never collapsed to an unsigned float);
- ladder distance D = 1 - J in [0, 2]: 0 identical,
  1 disjoint/orthogonal, 2 exact opposite.

The manager (FreedmanFilter) is the scoring/filtering
surface: standard-candle ladder + canonical route-score
gate (11*dot - 9*ham_l1, -320 at dim64 scaled by dim),
close-chained receipts, goldend-osai-omega/1, flags
false. kv_cache121 redundancy now reads its distance
from here (superseding the 3-bin histogram L1).
Stdlib only."""
from __future__ import annotations
import hashlib, json
from fractions import Fraction
from goldend.parity_tanimoto120 import counts, tanimoto, legacy_key
from goldend.core import junior_absmean

PROTOCOL = "goldend-osai-omega/1"
GATE_DIM64 = -320

def signature(vec):
    return junior_absmean(vec)["trits"]

def ladder_rung(std, entry):
    """One rung: exact dual-parity distance of entry from
    the standard candle."""
    if len(std) != len(entry):
        raise ValueError("axis contract: dim mismatch (V301 defect class)")
    a, d, eq, er, u = counts(std, entry)
    j = tanimoto(std, entry)
    return {"a": a, "d": d, "eq": eq, "er": er, "U": u,
            "J": j, "D": Fraction(1, 1) - j,
            "agree_mass": Fraction(a, u) if u else Fraction(0, 1),
            "oppose_mass": Fraction(d, u) if u else Fraction(0, 1),
            "energy": er,
            "route_score": legacy_key(std, entry)}

def ladder(entries, standard_idx=0):
    """The full ladder, rungs sorted by D ascending
    (nearest the candle first). Energy-share weight is
    the S^2 analogue: d_weighted = D * er / max_er."""
    if not entries:
        return []
    std = entries[standard_idx]
    rungs = []
    for i, e in enumerate(entries):
        r = ladder_rung(std, e)
        r["idx"] = i
        rungs.append(r)
    max_er = max(r["er"] for r in rungs) or 1
    for r in rungs:
        r["d_weighted"] = r["D"] * Fraction(r["er"], max_er)
    rungs.sort(key=lambda r: (r["D"], r["idx"]))
    return rungs

def redundant(std_entry, other, eps=Fraction(1, 20)):
    """Redundancy under the modernized distance: D <= eps
    (default eps 0.05, the kv_cache121 histogram eps
    carried over in dual-parity units)."""
    return ladder_rung(std_entry, other)["D"] <= eps

def _close(prev, record):
    body = {k: v for k, v in record.items() if k != "close"}
    return hashlib.sha256((prev + json.dumps(body, sort_keys=True,
                          default=str)).encode()).hexdigest()[:16]

class FreedmanFilter:
    """Scoring/filtering manager: gate + ladder receipts
    under the goldend protocol."""
    def __init__(self, dim):
        self.dim = dim
        self.prev = ""
        self.stats = {"queries": 0, "passed": 0, "gated": 0}

    def gate(self):
        return GATE_DIM64 * self.dim // 64

    def filter(self, query_trits, entries, standard_idx=0):
        if len(query_trits) != self.dim:
            raise ValueError("axis contract: query dim mismatch")
        g = self.gate()
        kept = []
        for i, e in enumerate(entries):
            if len(e) != self.dim:
                raise ValueError("axis contract: entry dim mismatch")
            s = legacy_key(query_trits, e)
            if s >= g:
                kept.append(i)
        rungs = ladder([entries[i] for i in kept],
                       standard_idx=0) if kept else []
        self.stats["queries"] += 1
        self.stats["passed"] += len(kept)
        self.stats["gated"] += len(entries) - len(kept)
        row = {"ok": True, "kept": kept,
               "ladder_D": [str(r["D"]) for r in rungs],
               "gate": g, "protocol": PROTOCOL}
        row["close"] = _close(self.prev, row); self.prev = row["close"]
        return row

def freedman_dualparity121_status(prev="bcca06152086b418"):
    return {"slice": "freedman_dualparity121", "prev_pack_close": prev,
            "ecosystem_modules": 133,
            "legacy_form": "SVD-basis energy-weighted ladder (V301)",
            "modern_form": "dual-parity exact Tanimoto ladder, trit planes",
            "defects_not_carried": ["svd_basis", "wrong_axis_indexing"],
            "consumers": ["kv_cache121 redundancy"],
            "flags": {"train": False, "model_pull": False, "svd": False}}
