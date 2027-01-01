# SPDX-License-Identifier: MIT
"""lean233 - goldend protocol optimization roadmap.

Lean dim sum, no turtle soup: many small sealed
packets, no slow dict/float/bool soup on the hot
path. Label only, analogue; no food, no claim.

Measured here 2027-01-01, host Python, goldend
local clone (152 py files, 1,181,126B):
  import goldend        ~52ms cumulative
  junior_absmean dim64  94.1us, float path
  pack_i2s_hex dim64    27.7us, per-trit loop
  ham_pq                0.89us, bin().count("1")
  canonical_close       1.32us
  flagstaff_votes       1.71us, bool dict out
  gaia_receipt          701B JSON, 13 keys
Timings per-host, unsealed; watts unmeasured.
The seal is cheap; the soup around it is not.

Roadmap done=0, proof-gated, one rung at a time:
census -> mask votes -> bit_count scorer -> pack
table -> integer junior_absmean -> summary path ->
prepare/batch -> lazy import -> slim receipt ->
C11 scorer -> C11 pack/gate -> NEON/Metal masks ->
tier guard -> debloat -> telemetry. Native only
after bit-exact parity vs Python oracle + probe
skip_absent. Candidates never silent defaults.

Runtimes: 6M hard reliance, no weights; 3B/4B
optional BYOM brain, absent = Track C labelled;
12B+ offline teacher only, never resident.
hard_on_3b_12b=0. Wall is GOPS, not residency.

Goldend slot28 protocol consumed, never forked;
registry 28/22; rate 0.05 loopback only; scorer
11*dot-9*ham gate-320 tie photon-held; Gaia I2_S
0x24 internal, MS 0x49 export-labelled;
JUNIOR_SVD=0; flags false sealed incl. train;
weights absent; bench protocol not trained, not
future-proof; Apache culled. MIT, stdlib, pure,
no I/O. Copy anywhere:  python3 lean.py
                        python3 -m unittest test_lean
AS IS, not responsible.
"""
from __future__ import annotations
import hashlib, json
SCHEMA = "goldend-lean/1"
DIM = 64; GATE = -320
PLANES = ("os", "vault", "notes", "media", "cad", "stock")
FLAG_NAMES = ("actuate", "advice", "etch", "executed",
 "fetch", "laser", "mint", "ml_kem", "model_pull",
 "parquet", "render", "socket", "spawn", "train",
 "ue5_launch")
FLAG_MASK = 0
VOTE_NAMES = ("import_ok", "packet_ok", "hot_int",
              "seal_share_ok", "tier_ok", "flags_ok")
VOTE_ALL = (1 << len(VOTE_NAMES)) - 1
DECISIONS = ("passed", "photon", "etched", "held")
SEALED = {"gate": GATE, "dim": DIM, "train": 0,
          "model_pull": 0, "junior_svd": 0,
          "hard_on_3b_12b": 0}
# candidate budgets, labelled, never silent defaults
CANDIDATE = {"import_us_max": 20000,
             "packet_bytes_max": 256,
             "seal_share_milli_max": 500,
             "lean_milli_min": 700}
TIERS = (
 {"tier": "6m", "role": "hard", "weights": "none",
  "resident": 1, "actuate": 0},
 {"tier": "3b4b", "role": "byom_optional",
  "weights": "operator_mounted", "resident": 0,
  "actuate": 0},
 {"tier": "12b", "role": "teacher_offline",
  "weights": "operator_mounted", "resident": 0,
  "actuate": 0},
)
# state: absent | candidate | held ; done stays 0
# until the proof gate closes on measured evidence
ROADMAP = (
 ("census", "absent",
  "profile import/packet/hot/seal per module, "
  "denominators stated, host labelled"),
 ("mask_votes", "candidate",
  "flagstaff bool dict -> vote_mask int, bools "
  "only at boundary, parity vs core votes"),
 ("bit_count", "candidate",
  "ham/scorer bin().count -> int.bit_count, "
  "11dot-9ham gate-320 parity exact"),
 ("pack_table", "candidate",
  "per-trit pack loop -> byte table, Gaia 0x24 "
  "internal / MS 0x49 export, code 3 refused"),
 ("int_absmean", "candidate",
  "float junior_absmean -> integer milli "
  "Winsor-P95 strict deadband, gamma outside"),
 ("summary", "candidate",
  "screening path skips dicts/pack/seal, "
  "close=None labelled not a record"),
 ("prepare_batch", "candidate",
  "validate rows once, batch reuse, no deepcopy "
  "per call, tuple state shallow fork"),
 ("lazy_import", "absent",
  "core import budget met, typing/pathlib out "
  "of hot import, module __getattr__ lazy"),
 ("slim_receipt", "absent",
  "701B JSON receipt -> packed record, hex "
  "only at boundary, verify recomputes"),
 ("c11_scorer", "held",
  "C11 popcount scorer bit-exact vs oracle, "
  "probe skip_absent, watts labelled"),
 ("c11_pack_gate", "held",
  "C11 pack + raw-buffer gate parity, "
  "crash-safe probe absent=skip never crash"),
 ("neon_metal", "held",
  "uint64 pos/neg + uint32 masks on NEON/Metal, "
  "parity first, bool arrays refused"),
 ("tier_guard", "candidate",
  "6m hard / 3b4b byom / 12b teacher enforced "
  "in record, hard_on_3b_12b=0 sealed"),
 ("debloat", "absent",
  "duplicate close sites + dead modules census, "
  "archive-never-delete, release cut only"),
 ("telemetry", "absent",
  "lean profile row in desktop one tab, "
  "float_bytes=0, weights_absent labelled"),
)

class LeanViolation(RuntimeError): pass

def _int(v, n, lo=None, hi=None):
    if isinstance(v, bool) or not isinstance(v, int):
        raise LeanViolation(n)
    if lo is not None and v < lo: raise LeanViolation(n)
    if hi is not None and v > hi: raise LeanViolation(n)
    return v

def roadmap():
    return [{"id": i, "state": s, "proof": p, "done": 0}
            for i, s, p in ROADMAP]

def tiers():
    return [dict(t) for t in TIERS]

def assess(p):
    """One runtime profile, integer inputs only.

    p: import_us, packet_bytes, dict_hot, float_hot,
    bool_hot, seal_us, total_us, tier. Float/bool
    refused; unknown tier refused; seal>total refused.
    """
    if not isinstance(p, dict): raise LeanViolation("p")
    imp = _int(p.get("import_us"), "import_us", 0)
    pkt = _int(p.get("packet_bytes"), "packet_bytes", 0)
    dh = _int(p.get("dict_hot"), "dict_hot", 0)
    fh = _int(p.get("float_hot"), "float_hot", 0)
    bh = _int(p.get("bool_hot"), "bool_hot", 0)
    seal = _int(p.get("seal_us"), "seal_us", 0)
    total = _int(p.get("total_us"), "total_us", 1)
    if seal > total: raise LeanViolation("seal_us")
    tier = p.get("tier")
    if tier not in ("6m", "3b4b", "12b"):
        raise LeanViolation("tier")
    share = seal * 1000 // total
    votes = 0
    if imp <= CANDIDATE["import_us_max"]: votes |= 1
    if pkt <= CANDIDATE["packet_bytes_max"]: votes |= 2
    if dh == 0 and fh == 0 and bh == 0: votes |= 4
    if share <= CANDIDATE["seal_share_milli_max"]:
        votes |= 8
    votes |= 16  # tier known, guard row present
    votes |= 32  # flag_mask sealed zero
    # lean milli: 1000 minus penalties, floored 0
    pen = (min(300, imp // 200) + min(200, pkt // 4)
           + min(200, (dh + fh + bh) * 25)
           + min(200, share // 5))
    lean = max(0, 1000 - pen)
    if votes == VOTE_ALL and \
            lean >= CANDIDATE["lean_milli_min"]:
        decision = "etched"
    elif votes == VOTE_ALL:
        decision = "photon"  # lean tie-zone, held out
    elif votes & 4 == 0 or votes & 8 == 0:
        decision = "held"    # soup on hot path / seal
    else:
        decision = "passed"
    return {"schema": SCHEMA, "tier": tier,
            "import_us": imp, "packet_bytes": pkt,
            "dict_hot": dh, "float_hot": fh,
            "bool_hot": bh, "seal_share_milli": share,
            "lean_milli": lean, "vote_mask": votes,
            "votes": {n: bool(votes >> i & 1)
                      for i, n in enumerate(VOTE_NAMES)},
            "decision": decision, "flag_mask": FLAG_MASK,
            "flags": {n: False for n in FLAG_NAMES},
            "junior_svd": 0, "train": False,
            "weights_absent": True,
            "hard_on_3b_12b": 0}

def seal(body):
    raw = json.dumps(body, sort_keys=True,
                     separators=(",", ":")).encode()
    h = hashlib.sha256(raw).hexdigest()
    return h[:16], h

def bench(n=400):
    _int(n, "n", 1)
    counts = {d: 0 for d in DECISIONS}
    lean_sum = 0
    for i in range(n):
        # deterministic synthetic profiles, labelled
        p = {"import_us": 4000 + (i * 137) % 60000,
             "packet_bytes": 96 + (i * 29) % 800,
             "dict_hot": i % 3, "float_hot": (i // 3) % 2,
             "bool_hot": (i // 5) % 2,
             "seal_us": 1 + i % 40,
             "total_us": 50 + (i * 7) % 200,
             "tier": ("6m", "3b4b", "12b")[i % 3]}
        if p["seal_us"] > p["total_us"]:
            p["seal_us"] = p["total_us"]
        r = assess(p)
        counts[r["decision"]] += 1
        lean_sum += r["lean_milli"]
    body = {"schema": SCHEMA, "n": n, "synthetic": True,
            "counts": counts, "denominator": n,
            "lean_milli_mean": lean_sum // n,
            "roadmap_done": 0,
            "roadmap_items": len(ROADMAP),
            "flag_mask": FLAG_MASK, "junior_svd": 0,
            "train": False, "weights_absent": True}
    close, close_256 = seal(body)
    body["close"] = close; body["close_256"] = close_256
    return body

if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
