#!/usr/bin/env python3
# filepath: goldend/corpus_ledger_feed.py
# SPDX-License-Identifier: MIT
"""Corpus ledger feed 133: internal local corpus passes -> ledger stream.

Aligns internal corpus training/inference math into the ledgers feed
the Deck console consumes (juniorllm-inference-run/1 records).
Alignment + ledgering only: train=false HARD, no weight updates run,
no model serving claim, weights_state=weights_absent, Track C
deterministic labelled. Custody enforced in code, not prose:
 heldout788 (train_custody131 mod7 split, sha-list c0572381...) is
 eval-only, never in the train-eligible pool a pass fits on;
 candidate6097 refused unless Cloud adoption flag passed explicitly;
 WikiText trainable=false refused; JEPA lambda0.5 seed4 sealed
 NOT_RUN, executing it raises. Goldend goldend-osai-omega/1 rate0.05
 loopback127.0.0.1, trit-only no SVD, watts_measured=false.
Deterministic: integer milli metrics, no wall-clock/float in seal.
"""
from __future__ import annotations
import collections, hashlib, json, os
from fractions import Fraction

AUDIT_DATE = "2026-12-31"
SALT = "train-custody131:"
HELDOUT_SHA_LIST = "c0572381af8ef40c4e52a098c1bf802e42a6d6ea1afc89b71eed4853cfa01484"
TRAIN_SHA_LIST = "d478073417c78241d9673fc5d49c3972457c5f6342bd36823e88d12ccc05f597"
FLAGS = {"mint": False, "socket": False, "fetch": False,
         "model_pull": False, "ue5_launch": False, "ml_kem": False,
         "train": False}
SEED4 = {"jepa_base": 311, "ste_base": 321, "eval_rng": 305,
         "head_init_seed": 7, "arms": ["control_lambda0", "const_lambda0.5"],
         "status": "NOT_RUN_SEALED_AWAITING_CLOUD_WORD", "train": False}


class CustodyViolation(RuntimeError):
    pass


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def is_heldout(record_sha: str) -> bool:
    return int(_sha((SALT + record_sha).encode()), 16) % 7 == 0


def list_hash(shas) -> str:
    return _sha("\n".join(sorted(shas)).encode())


def guard_flags(flags=None):
    f = FLAGS if flags is None else flags
    for k, v in FLAGS.items():
        if f.get(k) is not False:
            raise CustodyViolation(f"flag {k} must be false hard, got {f.get(k)!r}")
    return True


def guard_corpus(name, cloud_adopted=False):
    if name == "wikitext":
        raise CustodyViolation("WikiText trainable=false (shard1 missing, "
                               "shard0 duplicated); refused")
    if name == "candidate6097" and not cloud_adopted:
        raise CustodyViolation("candidate6097 not adopted; adoption is "
                               "Cloud's call, pass cloud_adopted=True only "
                               "on his explicit word")
    if name not in ("canonical5445", "candidate6097"):
        raise CustodyViolation(f"unknown corpus {name!r}")
    return True


def run_seed4(*_a, **_k):
    raise CustodyViolation("seed4 sealed NOT_RUN; execution needs Cloud's "
                           "explicit word naming it (train=false hard)")


def decode(hexs):
    out = []
    for b in bytes.fromhex(hexs):
        for j in range(4):
            c = (b >> (2 * j)) & 3
            out.append(0 if c == 0 else 1 if c == 1 else -1)
    return out[:64]


def masks(hexs):  # gaia I2_S dim64: 0->0,+1->1,-1->2, 2 bits/trit LSB
    pos = neg = 0
    for i, b in enumerate(bytes.fromhex(hexs)):
        for j in range(4):
            c = (b >> (2 * j)) & 3
            k = i * 4 + j
            if c == 1:
                pos |= 1 << k
            elif c == 2:
                neg |= 1 << k
    return pos, neg


def key(a, b):  # legacy scorer 11*dot-9*ham_L1, gate-320
    dot = ((a[0] & b[0]).bit_count() + (a[1] & b[1]).bit_count()
           - (a[0] & b[1]).bit_count() - (a[1] & b[0]).bit_count())
    ham = (a[0] ^ b[0]).bit_count() + (a[1] ^ b[1]).bit_count()
    return 11 * dot - 9 * ham


def tanimoto(a, b):  # exact Fraction, candidate policy never default
    agree = dis = ea = eb = 0
    for x, y in zip(a, b):
        if x:
            ea += 1
        if y:
            eb += 1
        if x and y:
            if x == y:
                agree += 1
            else:
                dis += 1
    den = ea + eb - agree - dis
    return Fraction(agree - dis, den) if den else Fraction(0, 1)


def load_canonical(bench_root):
    guard_flags()
    guard_corpus("canonical5445")
    raw = open(os.path.join(bench_root, "corpus/corpus.jsonl"), "rb").read()
    rows = [json.loads(l) for l in raw.decode().splitlines() if l.strip()]
    shas = [r["sha256"] for r in rows]
    if len(rows) != 5445 or len(set(shas)) != 5445:
        raise CustodyViolation("canonical5445 purity broken: "
                               f"{len(rows)} rows {len(set(shas))} unique")
    held = [r for r in rows if is_heldout(r["sha256"])]
    elig = [r for r in rows if not is_heldout(r["sha256"])]
    if list_hash([r["sha256"] for r in held]) != HELDOUT_SHA_LIST:
        raise CustodyViolation("heldout sha-list hash mismatch vs custody131")
    if list_hash([r["sha256"] for r in elig]) != TRAIN_SHA_LIST:
        raise CustodyViolation("train-eligible sha-list hash mismatch")
    if {r["sha256"] for r in held} & {r["sha256"] for r in elig}:
        raise CustodyViolation("heldout/train-eligible overlap")
    return rows, held, elig


def record(seq, source, policy_id, detail, metrics_milli, survivors,
           abstention):
    """One juniorllm-inference-run/1 record, deck-console consumable."""
    rec = {"schema": "juniorllm-inference-run/1", "seq": seq,
           "source": source, "policy_id": policy_id,
           "query_shape": "corpus_pass_dim64_trit",
           "weights_state": "weights_absent",
           "track": "C_deterministic_labelled",
           "train": False, "model_pull": False,
           "abstention": abstention, "survivors": survivors,
           "metrics_milli": metrics_milli, "detail": detail,
           "hardware_label": "x86_vm_watts_unmeasured",
           "audit_date": AUDIT_DATE, "evidence": "measured-here"}
    validate(rec)
    rec["close"] = _sha(json.dumps(rec, sort_keys=True,
                                   separators=(",", ":")).encode())[:16]
    return rec


def validate(rec):
    if rec.get("train") is not False or rec.get("model_pull") is not False:
        raise CustodyViolation("record train/model_pull must be false")
    if rec.get("weights_state") != "weights_absent":
        raise CustodyViolation("weights_state must be weights_absent")
    if not rec.get("evidence") or not rec.get("audit_date"):
        raise CustodyViolation("record missing evidence/audit_date")
    for k, v in rec.items():
        if k in ("ts", "timestamp", "wall_clock", "elapsed_ms"):
            raise CustodyViolation(f"wall-clock key {k} in record")
        if isinstance(v, float):
            raise CustodyViolation(f"float in seal field {k}")
    return True


def corpus_pass(bench_root):
    """Deterministic corpus pass: fit on train-eligible only, eval heldout.

    Passes: (1) STARS retrieval legacy scorer + Tanimoto rerank top50,
    gate-320 abstention; (2) soft-meteor centroid vs unweighted sign
    centroid classification. Labels = scorer cross-consistency, not
    ground truth. No weight updates: centroids are ledger math only.
    """
    rows, held, elig = load_canonical(bench_root)
    evecs = [masks(r["i2s_hex"]) for r in elig]
    etrits = [decode(r["i2s_hex"]) for r in elig]
    edom = [r["domain"] for r in elig]
    domains = sorted(set(edom))

    # soft-meteor centroids fit on train-eligible ONLY (heldout unseen)
    cent = {}
    for d in domains:
        idx = [i for i in range(len(elig)) if edom[i] == d]
        cent[d] = [sum(etrits[i][j] for i in idx) / len(idx)
                   for j in range(64)]

    hits5 = hits5_t = any5 = abst = soft_ok = sign_ok = 0
    per_dom = collections.Counter()
    per_dom_ok = collections.Counter()
    for r in held:
        qv, qt, qd = masks(r["i2s_hex"]), decode(r["i2s_hex"]), r["domain"]
        ranked = sorted(range(len(elig)),
                        key=lambda i: (key(qv, evecs[i]), -i),
                        reverse=True)
        if key(qv, evecs[ranked[0]]) < -320:
            abst += 1
        top5 = ranked[:5]
        h = sum(1 for i in top5 if edom[i] == qd)
        hits5 += h
        any5 += 1 if h else 0
        rerank = sorted(ranked[:50],
                        key=lambda i: tanimoto(qt, etrits[i]), reverse=True)
        hits5_t += sum(1 for i in rerank[:5] if edom[i] == qd)
        soft = max(domains, key=lambda d: sum(qt[j] * cent[d][j]
                                              for j in range(64)))
        sign = max(domains, key=lambda d: sum(
            qt[j] * (1 if cent[d][j] > 0 else -1 if cent[d][j] < 0 else 0)
            for j in range(64)))
        soft_ok += soft == qd
        sign_ok += sign == qd
        per_dom[qd] += 1
        per_dom_ok[qd] += soft == qd
    n = len(held)
    milli = lambda a, b: int(round(1000 * a / b))
    records = [
        record(1, "corpus_ledger_feed", "legacy_11dot_9ham_gate320",
               f"STARS retrieval heldout{n} queries vs train-eligible"
               f"{len(elig)} pool, heldout never fitted",
               {"same_domain_at5": milli(hits5, 5 * n),
                "recall_at5_any_hit": milli(any5, n),
                "gate320_abstain": milli(abst, n)},
               len(elig), "gate320_top1" if abst else "none_fired"),
        record(2, "corpus_ledger_feed", "tanimoto_rerank_top50_candidate",
               "Tanimoto rerank candidate, never default without Cloud",
               {"same_domain_at5": milli(hits5_t, 5 * n)},
               50, "gate320_top1" if abst else "none_fired"),
        record(3, "corpus_ledger_feed", "soft_meteor_centroid_candidate",
               "soft centroid fit train-eligible only, eval heldout; "
               "labels scorer cross-consistency not ground truth",
               {"soft_centroid_acc": milli(soft_ok, n),
                "sign_centroid_acc": milli(sign_ok, n)},
               len(domains), "weights_absent"),
        record(4, "corpus_ledger_feed", "custody131",
               f"heldout{n} never-train sha-list {HELDOUT_SHA_LIST[:16]}; "
               "candidate6097 not adopted; wikitext trainable=false; "
               "seed4 sealed NOT_RUN; train=false hard",
               {"heldout": n, "train_eligible": len(elig),
                "corpus_records": len(rows)},
               len(rows), "weights_absent"),
    ]
    summary = {"n_heldout": n, "n_train_eligible": len(elig),
               "per_domain_heldout": dict(sorted(per_dom.items())),
               "per_domain_soft_ok": dict(sorted(per_dom_ok.items())),
               "metrics_milli": {r["policy_id"]: r["metrics_milli"]
                                 for r in records}}
    return records, summary


def emit_jsonl(records):
    return "\n".join(json.dumps(r, sort_keys=True,
                                separators=(",", ":")) for r in records) + "\n"


# --- Mem ledger protocol surface (goldend kernel alignment) ---
# Registry32 (16 pipeline + 8 coral + 8 mem) + close-linked records +
# Flagstaff 6-vote pore, aligned with web3node mem_ledger_array.
# Candidates labelled never defaults; sealed variables raise on change.
MEM_REGISTRY32 = {'tile_size': (4, (2, 8), 'candidate', 'vault_array134 tile4 robust'), 'tile_offsets': ('0,2', ('0', '0,2', '0,1,2,3'), 'candidate', 'two-halves analogue offsets'), 'tile_alpha': (1, (1, 10), 'candidate', 'Laplace smoothing count'), 'survivors': (32, (8, 128), 'candidate', 'Betti survivor graph topN'), 'edge_key_thr': (0, (-320, 320), 'candidate', 'survivor edge key>thr'), 'b1_thr_mode': ('inner_median', ('inner_median',), 'candidate', 'threshold from inner-validation only'), 'margin_thr_mode': ('inner_median', ('inner_median',), 'candidate', 'threshold from inner-validation only'), 'gate320': (-320, (-320, -320), 'default', 'legacy scorer gate dim64, frozen'), 'scorer_policy': ('legacy_11dot_9ham', ('legacy_11dot_9ham', 'tanimoto_rerank_candidate', 'soft_meteor_candidate', 'tile_array_candidate'), 'default', 'candidates labelled, never default'), 'pore_votes': (6, (6, 6), 'default', 'Flagstaff 6-vote AND frozen'), 'confidence_temp_milli': (0, (0, 32000), 'candidate', '0=calibrate inner-val; else fixed T'), 'confidence_bins': (10, (5, 20), 'candidate', 'ECE reliability bins'), 'jepa_lambda_milli': (500, (500, 500), 'sealed', 'lambda0.5 candidate, seed4 NOT_RUN sealed'), 'seed4_status': ('NOT_RUN_SEALED', ('NOT_RUN_SEALED',), 'sealed', 'execution needs Cloud explicit word'), 'train': (False, (False,), 'sealed', 'train=false HARD'), 'model_pull': (False, (False,), 'sealed', 'model_pull=false HARD'), 'polyp_gate_mode': ('inner_median_retracted', ('inner_median_retracted',), 'candidate', 'retract thr inner-validation only'), 'polyp_unit': ('tile_position', ('tile_position',), 'candidate', 'one polyp per tile position per offset array'), 'skeleton_strut_min_weight': (8, (1, 128), 'candidate', 'co-survivor strut kept at weight>=min'), 'skeleton_passes': ('inner_then_heldout', ('inner_then_heldout',), 'candidate', 'skeleton secreted inner, read heldout'), 'bleach_loss_milli': (250, (0, 500), 'candidate', 'admin node-loss fraction simulated'), 'bleach_alert_milli': (700, (0, 1000), 'candidate', 'fragmented fraction alert threshold'), 'regrowth_recruit': (32, (0, 64), 'candidate', 'larval recruits beyond top32 survivors'), 'coral_policy': ('coral_candidate', ('coral_candidate',), 'candidate', 'candidate labelled, never default'), 'mem_chain_passes': (3, (1, 8), 'candidate', 'sequential train-eligible chain chunks'), 'mem_context_topk': (8, (1, 32), 'candidate', 'MemSys rerank context size'), 'mem_rerank_pool': (50, (8, 128), 'candidate', 'legacy STARS topN before Tanimoto rerank'), 'mem_longform_min_tokens': (1024, (0, 2048), 'candidate', 'long-form record threshold tokens_est'), 'mem_fusion_lambda_milli': (0, (0, 4000), 'candidate', '0=select inner-val; else fixed lambda'), 'mem_retrieval_policy': ('two_stage_tanimoto_candidate', ('two_stage_tanimoto_candidate',), 'candidate', 'MemSys 0.5315 candidate, never default'), 'mem_chain_anchor': ('canonical_ledger126_tip', ('canonical_ledger126_tip',), 'candidate', 'genesis prev_close anchor, drift labelled'), 'mem_policy': ('longchain_mem_candidate', ('longchain_mem_candidate',), 'candidate', 'candidate labelled, never default')}


class VariableViolation(RuntimeError):
    pass


def resolve_mem_vars(overrides=None):
    snap = {k: v[0] for k, v in MEM_REGISTRY32.items()}
    for k, val in (overrides or {}).items():
        if k not in MEM_REGISTRY32:
            raise VariableViolation(f"unknown inference variable {k!r}")
        default, allowed, label, _src = MEM_REGISTRY32[k]
        if label == "sealed" and val != default:
            raise VariableViolation(f"{k} sealed at {default!r}")
        if len(allowed) == 2 and all(isinstance(a, (int, float)) and not isinstance(a, bool) for a in allowed):
            if not (allowed[0] <= val <= allowed[1]):
                raise VariableViolation(f"{k}={val!r} outside {allowed}")
        elif val not in allowed:
            raise VariableViolation(f"{k}={val!r} not in {allowed}")
        snap[k] = val
    return snap


def flagstaff_route(votes):
    """6-vote AND pore: routed only when all six pass."""
    if len(votes) != 6:
        raise VariableViolation("Flagstaff pore requires exactly 6 votes")
    return "routed" if all(votes) else "abstain_labelled"


def emit_mem_record(seq, prev_close, source, metrics_milli, variables=None):
    snap = resolve_mem_vars(variables)
    rec = {"schema": "juniorllm-inference-run/1", "seq": seq,
           "prev_close": prev_close, "source": source,
           "protocol": "goldend-osai-omega/1", "flags": dict(FLAGS),
           "weights_state": "weights_absent",
           "track": "C_deterministic_labelled",
           "abstention": "weights_absent",
           "metrics_milli": dict(metrics_milli), "variables": snap,
           "variables_close": hashlib.sha256(json.dumps(
               snap, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16],
           "candidate_never_default": True}
    blob = json.dumps(rec, sort_keys=True, separators=(",", ":")).encode()
    rec["close_256"] = hashlib.sha256(blob).hexdigest()
    rec["close"] = rec["close_256"][:16]
    return rec


def verify_mem_chain(records):
    prev = records[0]["prev_close"] if records else "0" * 16
    for i, rec in enumerate(records):
        if rec["prev_close"] != prev:
            return {"ok": False, "entries": len(records), "first_bad": i}
        body = {k: v for k, v in rec.items() if k not in ("close", "close_256")}
        blob = json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
        if hashlib.sha256(blob).hexdigest()[:16] != rec["close"]:
            return {"ok": False, "entries": len(records), "first_bad": i}
        prev = rec["close"]
    return {"ok": True, "entries": len(records), "tip": prev}
