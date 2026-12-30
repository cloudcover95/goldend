# SPDX-License-Identifier: MIT
"""kv_cache121 — the transformer KV-cache manager the
JuniorLLM schematic's Stage 04 panel names, built the
JuniorCloud way: trit score/filtering under the goldend
protocol, aligned with the inference hot core (16c1r hot
tier), the blackbox Freedman lineage, and Flagstaff.

Design (and how it differs from the KV-cache patent
surface recorded in JuniorAssets PATENT_PRIOR_ART120):
culling is DETERMINISTIC trit score/filtering at the
cache boundary — canonical route score 11*dot - 9*ham_l1
against the live query trit signature, gate -320 at
dim64 (scaled linearly by dim, labelled). No trained
mask-generation network inside attention; no per-layer
learned cache sizing. Budgets are fixed operator values;
admission/eviction are score bounds, not learned policy.

Managers braided in:
- trit score/filter: entries below the gate are culled
  on cull(); attention reads only gate-passing entries.
- Freedman redundancy (blackbox lineage): entries whose
  3-bin trit histogram sits within eps of a higher-scored
  kept entry are culled as redundant (the dual-window /
  STOP_REDUNDANT_LOOP discipline). The histogram distance
  is defined HERE; the legacy V301 freedman_distance had
  a wrong-axis defect and is not reused.
- Flagstaff: a PINNED entry (prefix/system) evicts only
  on a 6-vote AND — score below gate, age over max,
  redundant twin found, budget exceeded, plane allows,
  not operator-locked. Any single NO keeps it.
- Tiers: hot tier (16c1r) holds float values; cold tier
  stores junior_absmean-quantized values (labelled lossy,
  dequantized on read).

Stdlib only. Cache math is float by port disposition
(F32 accumulator_only); keys are stored as trit
signatures for scoring."""
from __future__ import annotations
from goldend.core import junior_absmean

GATE_DIM64 = -320

def route_score(q_trits, k_trits):
    dot = sum(a * b for a, b in zip(q_trits, k_trits))
    ham = sum(abs(a - b) for a, b in zip(q_trits, k_trits))
    return 11 * dot - 9 * ham

def gate_for(dim):
    return GATE_DIM64 * dim // 64

def freedman_hist(a_trits, b_trits):
    """SUPERSEDED by freedman_dualparity121 (exact
    dual-parity ladder distance). Kept for back-compat;
    the cull path uses the dual-parity form."""
    def hist(t):
        n = len(t) or 1
        return [(sum(1 for x in t if x == v)) / n for v in (-1, 0, 1)]
    ha, hb = hist(a_trits), hist(b_trits)
    return sum(abs(x - y) for x, y in zip(ha, hb))

class KVCache:
    def __init__(self, dim, budget=512, eps=0.05, max_age=None):
        self.dim = dim
        self.budget = budget
        self.eps = eps
        self.max_age = max_age if max_age is not None else budget * 4
        self.entries = []   # {pos, k_trits, v, pinned, locked, born}
        self.clock = 0
        self.stats = {"appended": 0, "culled_gate": 0,
                      "culled_redundant": 0, "pinned_kept": 0}

    def append(self, pos, k_trits, v, pinned=False, locked=False):
        self.entries.append({"pos": pos, "k": list(k_trits),
                             "v": list(v), "pinned": pinned,
                             "locked": locked, "born": self.clock})
        self.clock += 1
        self.stats["appended"] += 1
        if len(self.entries) > self.budget:
            self.cull(None)

    def _flagstaff_votes(self, e, score, redundant, over_budget):
        return {
            "score_below_gate": score < gate_for(self.dim),
            "age_over_max": (self.clock - e["born"]) > self.max_age,
            "redundant_twin": redundant,
            "budget_exceeded": over_budget,
            "plane_allows": True,
            "not_operator_locked": not e["locked"],
        }

    def cull(self, query_trits):
        """Score/filter pass. query None => score against
        the newest entry's key (housekeeping cull)."""
        if not self.entries:
            return {"kept": 0, "culled": 0}
        q = query_trits if query_trits is not None else self.entries[-1]["k"]
        scored = [(route_score(q, e["k"]), e) for e in self.entries]
        scored.sort(key=lambda se: -se[0])
        over = len(self.entries) > self.budget
        kept, culled = [], 0
        for score, e in scored:
            from goldend.freedman_dualparity121 import redundant as _dp_red
            redundant = any(_dp_red(k["k"], e["k"]) for _, k in kept)
            if e["pinned"]:
                votes = self._flagstaff_votes(e, score, redundant, over)
                if all(votes.values()):
                    culled += 1
                else:
                    kept.append((score, e)); self.stats["pinned_kept"] += 1
                continue
            if score < gate_for(self.dim):
                self.stats["culled_gate"] += 1; culled += 1; continue
            if redundant:
                self.stats["culled_redundant"] += 1; culled += 1; continue
            kept.append((score, e))
        # budget: drop lowest-scored non-pinned first
        kept.sort(key=lambda se: -se[0])
        while len(kept) > self.budget:
            for i in range(len(kept) - 1, -1, -1):
                if not kept[i][1]["pinned"]:
                    kept.pop(i); culled += 1; break
            else:
                break
        self.entries = [e for _, e in kept]
        return {"kept": len(kept), "culled": culled}

    def attend(self, query_trits):
        """Gate-passing entries + their route scores, in
        position order (the read the attention layer uses)."""
        g = gate_for(self.dim)
        live = [(route_score(query_trits, e["k"]), e) for e in self.entries]
        live = [(s, e) for s, e in live if s >= g or e["pinned"]]
        live.sort(key=lambda se: se[1]["pos"])
        return {"positions": [e["pos"] for _, e in live],
                "scores": [s for s, _ in live],
                "values": [e["v"] for _, e in live]}

    def cold_store(self, entry):
        """Cold tier: junior_absmean-quantized value
        (labelled lossy)."""
        q = junior_absmean(entry["v"])
        return {"k": entry["k"], "trits": q["trits"], "scale": q["scale"],
                "lossy": True}

    def cold_load(self, stored):
        return [t * stored["scale"] for t in stored["trits"]]

def kv_cache121_status(prev="bcca06152086b418"):
    return {"slice": "kv_cache121", "prev_pack_close": prev,
            "ecosystem_modules": 133,
            "managers": ["trit_score_filter", "freedman_dualparity_redundancy",
                         "flagstaff_pinned_quorum", "hot_cold_tiers"],
            "hot_tier": "16c1r",
            "gate_dim64": GATE_DIM64,
            "trained_mask_network": False,
            "learned_layer_sizing": False,
            "flags": {"train": False, "model_pull": False}}
