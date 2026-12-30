# SPDX-License-Identifier: MIT
"""Dual-window active token culler (pack99): JuniorFetch ->
JuniorMemSys-style verbatim vaulting + response loop culling.

Gemini RTF section 3 reviewed; corrections: no MemSys clone read/
processed (approval gate holds) -- vault records are JSONL-ready
in-memory dicts, memsys:// stubs only; no Ollama/BitNet daemon
contacted, no KV cache touched (prefix-stable assembly is a text
contract, cache-hit benefit unmeasured here); token counts are
chars/4 estimates labelled; utility weights are draft constants,
quality unproven -- culling never deletes: evicted chunks vaulted
verbatim for exact recall. Filter rule: fixed trit signature both
sides, soft utility, no per-row key Goodhart (budget by utility is
context assembly, not routing; retrieval index untouched pack78).
"""
from __future__ import annotations
import hashlib, json, re
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from .constellation import text_trits, thermal_lane
from .stars import pack_layout, energy

BUDGETS = {"NOMINAL": 8192, "THERMAL_GUARD_SHED_CAD": 2048,
           "SURVIVAL_TRACK_C": 512}

def est_tokens(text):
    return max(1, (len(str(text)) + 3) // 4)

def chunk_semantic(text):
    """Paragraph / fenced-code / turn units kept whole."""
    parts = re.split(r"\n\s*\n", str(text).strip())
    return [p for p in (x.strip() for x in parts) if p]

def _ham(a, b):
    return sum(1 for x, y in zip(a, b) if x != y)

def cull_context(query, chunks, temp_c=55.0, battery_soc_pct=100.0,
                 budget_tokens=None, prefix="[protocol goldend-osai-omega/1 rate=0.05 loopback]",
                 pinned_facts=()):
    """Window1: score chunks vs query, keep under thermal budget,
    vault evicted verbatim. Assembly prefix-stable: prefix+pinned+
    stub index+survivors in original order."""
    thermal = thermal_lane(temp_c, battery_soc_pct)
    budget = budget_tokens or BUDGETS[thermal]
    q = text_trits(query)
    trits_all = [text_trits(c) for c in chunks]  # compute once
    scored = []
    for i, ch in enumerate(chunks):
        t = trits_all[i]
        dot = sum(a * b for a, b in zip(q, t))
        dot_norm = dot / max(1, energy(q))
        peer = max((_ham(t, trits_all[j]) for j in range(len(chunks))
                    if j != i), default=64)
        overlap = 1.0 - peer / 64.0
        utility = round(0.45 * dot_norm + 0.30 * (1 - _ham(q, t) / 128.0)
                        + 0.15 * (i + 1) / max(1, len(chunks))
                        - 0.35 * overlap, 4)
        scored.append({"idx": i, "text": ch, "tokens_est": est_tokens(ch),
                       "utility": utility, "dot": dot, "ham": _ham(q, t),
                       "energy": energy(t)})
    ranked = sorted(scored, key=lambda s: (-s["utility"], s["idx"]))
    base = est_tokens(prefix) + sum(est_tokens(p) for p in pinned_facts)
    # Dynamic stub budget (pack101 forensic fix): stub index tokens
    # are part of assembled prompt; reserve them iteratively so
    # final <= budget even with many vaulted chunks (draft fixed-96
    # reserve overflowed at ~12 stubs).
    def stub_tokens(n_evicted):
        if not n_evicted: return 0
        stubs = " ".join("memsys://wing/context/hall/culled/room/%d" % i
                         for i in range(n_evicted))
        return est_tokens("[evicted stubs] " + stubs) + 1
    keep, used = set(), base
    for s in ranked:  # greedy skip-oversize (pack78 context pack)
        evicted_after = len(chunks) - len(keep) - 1
        if used + s["tokens_est"] + stub_tokens(evicted_after) <= budget:
            keep.add(s["idx"]); used += s["tokens_est"]
    used += stub_tokens(len(chunks) - len(keep))
    survivors = [s for s in scored if s["idx"] in keep]
    vault = []
    for s in scored:
        if s["idx"] in keep:
            continue
        sig = text_trits(s["text"], 32)
        packed = pack_layout(sig)
        vault.append({"drawer": "memsys://wing/context/hall/culled/"
                      f"room/{s['idx']}", "verbatim": s["text"],
                      "tokens_est": s["tokens_est"],
                      "signature_layout": packed["format"],
                      "signature_bytes": packed["bytes"],
                      "sha256": hashlib.sha256(
                          s["text"].encode()).hexdigest()})
    stubs = [v["drawer"] for v in vault]
    assembled = "\n\n".join([prefix, *pinned_facts,
                             *(["[evicted stubs] " + " ".join(stubs)]
                               if stubs else []),
                             *[s["text"] for s in survivors]])
    total = sum(s["tokens_est"] for s in scored)
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "thermal_state": thermal, "budget_tokens": budget,
            "tokens_est_total": total, "tokens_est_kept": used,
            "kept_idx": sorted(keep), "vaulted": len(vault),
            "vault": vault, "assembled": assembled,
            "prefix_stable": assembled.startswith(prefix),
            "verbatim_recall_exact": all(
                v["verbatim"] == chunks[int(v["drawer"].rsplit("/", 1)[1])]
                for v in vault),
            "daemon_contacted": False, "kv_cache_touched": False,
            "memsys_clone_processed": False, "watts_measured": False}

def cull_response(blocks, similarity_limit=0.88):
    """Window2: detect redundant decode loops; vault raw trace
    verbatim, keep executive (non-loop) blocks only."""
    kept, vault, seen = [], [], []
    stopped = False
    for i, b in enumerate(blocks):
        t = text_trits(b)
        sim = max((1.0 - _ham(t, s) / 64.0 for s in seen), default=0.0)
        if sim > similarity_limit and kept:
            stopped = True
            vault.append({"drawer": f"memsys://hall/reasoning_traces/room/{i}",
                          "verbatim": b, "similarity": round(sim, 4)})
            continue
        seen.append(t); kept.append(b)
    return {"kept_blocks": kept, "vault": vault,
            "signal": "STOP_REDUNDANT_LOOP" if stopped else "CONTINUE",
            "verbatim_recall_exact": all(
                v["verbatim"] == blocks[int(v["drawer"].rsplit("/", 1)[1])]
                for v in vault),
            "daemon_contacted": False, "watts_measured": False}

class VerbatimVault:
    """Dedupe by content sha256; recall verifies tamper (fail-closed)."""
    def __init__(self): self._index = {}; self.records = []
    def vault_chunk(self, content, reason="culled"):
        sha = hashlib.sha256(str(content).encode()).hexdigest()
        if sha in self._index: return self._index[sha]
        rec = {"drawer": f"memsys://wing/context/hall/culled/room/{len(self.records)}",
               "verbatim": str(content), "sha256": sha, "reason": reason}
        self.records.append(rec); self._index[sha] = rec; return rec
    def recall(self, drawer):
        for rec in self.records:
            if rec["drawer"] == drawer:
                if hashlib.sha256(rec["verbatim"].encode()).hexdigest() != rec["sha256"]:
                    raise ValueError(f"vault tamper detected {drawer}")
                return rec["verbatim"]
        return None

class ThinkStreamStripper:
    """Stateful cross-chunk <think>...</think> stripper (pack101):
    split tags across streamed blocks never leak CoT to kept text;
    stripped reasoning vaulted verbatim with sha256."""
    def __init__(self):
        self._in_think = False; self._buf = []; self.vault = VerbatimVault()
        self._pending = ""
    def feed(self, text):
        text = self._pending + str(text); self._pending = ""; out = []
        # hold back partial "<think" / "</think" suffix split across chunks
        low_all = text.lower()
        for tag in ("<think>", "</think>"):
            for k in range(min(len(tag) - 1, len(text)), 0, -1):
                if low_all.endswith(tag[:k]) and not low_all.endswith(tag):
                    self._pending = text[-k:]; text = text[:-k]; break
            if self._pending: break
        while text:
            low = text.lower()
            if self._in_think:
                end = low.find("</think>")
                if end < 0:
                    self._buf.append(text); return "".join(out)
                self._buf.append(text[:end + 8])
                self.vault.vault_chunk("".join(self._buf), "cot_offloaded")
                self._buf = []; self._in_think = False
                text = text[end + 8:]; continue
            start = low.find("<think>")
            if start < 0:
                out.append(text); break
            out.append(text[:start]); self._in_think = True
            text = text[start:]
        return "".join(out)
    def flush(self):
        pending, self._pending = self._pending, ""
        if self._in_think and self._buf:
            self.vault.vault_chunk("".join(self._buf), "cot_unterminated")
            self._buf = []; self._in_think = False
        return "" if self._in_think else pending

def fetch_cull(query, docs, temp_c=55.0, battery_soc_pct=100.0,
               budget_tokens=None):
    """JuniorFetch (slot6, offline, fetch=false) -> semantic chunks
    -> dual-window cull. Retrieval index untouched (pack78 rule):
    culling is context assembly, vaulted chunks recall verbatim."""
    chunks, origin = [], []
    for di, doc in enumerate(docs):
        for ch in chunk_semantic(doc):
            chunks.append(ch); origin.append(di)
    r = cull_context(query, chunks, temp_c, battery_soc_pct, budget_tokens)
    r["fetch"] = {"slot": 6, "network": False, "docs": len(docs),
                  "chunks": len(chunks),
                  "kept_docs": sorted({origin[i] for i in r["kept_idx"]})}
    return r

def culler_status(prev="0" * 16):
    r = gaia_receipt("dual window context culler memsys verbatim vault",
                     prev, hashlib.sha256(b"culler").hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": {k: FLAGS[k] for k in ("mint", "socket", "fetch",
                      "model_pull", "ue5_launch", "ml_kem")},
            "budgets": BUDGETS, "receipt": r, "close": r["close"],
            "watts_measured": False}

def inference(prev="0" * 16):
    return culler_status(prev)

if __name__ == "__main__":
    import sys
    print(json.dumps(culler_status(), indent=1)); sys.exit(0)
