# SPDX-License-Identifier: MIT
"""Stage128: legacy scorer rating/routing modernization.

Cloud directive 2026-12-30: audit, iterate, develop, test-bench
and codify the legacy scorer rating/routings, modernizing
towards research local inference, against the component
attribution table appended to the JuniorAssets dual-parity
proofs the same day.

Attribution (external assessment, consistent with our measured
proofs; labelled external-unmeasured opinion, not evidence):
  - AbsMean ternary + I2_S packing: BitNet b1.58 prior art.
    Internal wire here is gaia I2_S ([0,1,-1,0] -> 0x24);
    the MS layout (0x49) is labelled export only.
  - Winsor-P95 pre-clip (junior_absmean, never renamed): known
    PTQ technique, custom fixed front-stage contract.
  - Pos/neg bit-plane popcount: standard ternary/bitset
    practice.
  - Dual-parity Tanimoto J = (a-d)/U: signed-Jaccard
    generalization, derived in this stack to fix the legacy
    scorer flip asymmetry (agreement +11 vs disagreement -29,
    see legacy_weights below).
  - Zero-FN energy window: classic Jaccard length-filter
    bound (AllPairs/PPJoin) lifted to ternary L0 buckets.
Positioning: deterministic, zero-float signed-Tanimoto
retrieval engine with BitNet-compatible I2_S packing. This is
a ternary retrieval / rating / routing surface for the local
inference pipes (jepa_pipe128, rope_ternary_embed128), not a
novel LLM inference layer: J's nonlinear union denominator
does not replace BitLinear GEMV; it rates and routes around
the model.

Legacy scorer as it stands (default routing everywhere;
nothing in this module flips it):
  key(q, r) = 11*dot - 9*ham_l1, gate key >= -320 at dim64.
  In agreement/disagreement/singleton counts (a, d, s):
  key = 11a - 29d - 9s. The 29-vs-11 asymmetry is exact:
  key(q,-r) + key(q,r) = -18(a+d+s) != 0, so a flipped row
  is not the negation of the original rating. Tanimoto has
  exact flip parity by construction: J(q,-r) = -J(q,r),
  J(-q,-r) = J(q,r), |J| = 1 iff r = +/-q, disjoint = 0.
  Prior proofs: parity_tanimoto120 exhaustive dim6 (531,441
  pairs), legacy key identity, zero-FN window checks;
  freedman_dualparity121 exact D = 1 - J.

Modern rating surface: exact Fraction J from pos/neg bit
planes via popcount; integer threshold check
  q_num*|a-d| >= p_num*(Eq + Er - a - d)
with no float and no division in the routing path; energy
window routing from |J| <= min(Eq,Er)/max(Eq,Er), i.e. a row
can only reach |J| >= p/q when its L0 energy Er lies in
[ceil(p*Eq/q), floor(q*Eq/p)] -- zero false negatives for
both signs, integer bounds only.

Routing contract for the inference pipes:
  route(query_row, table_rows, policy_id, k) ->
    ranked rows + abstention (horizon rule, reported never
    forced) + stage survivor counts; seal_route(...) wraps
    a run in a Flagstaff 6/6 receipt, dual-tag sha_tag126
    close_256 of record + trit256 candidate, deterministic
    rerun exact, tamper fails, no wall-clock and no float in
    sealed bodies (ratings sealed as integer milli / exact
    numerator-denominator pairs). Native kernel candidates
    sit behind the capability probe (safe FFI first, absent
    = labelled skip, Python reference canonical until parity
    exact). Policies are candidates; adoption is the
    operator's call, never a silent default flip. Stdlib
    only. Protocol goldend-osai-omega/1, rate 0.05, loopback.
"""
from __future__ import annotations

from fractions import Fraction

from .core import PROTOCOL, RATE, BIND, FLAGS, flagstaff_votes
from .rope_ternary_embed128 import capability_probe
from . import sha_tag126
from . import trit256

GENESIS_256 = "0" * 64
DIM = 64
LEGACY_W_DOT = 11
LEGACY_W_HAM = 9
LEGACY_GATE = -320
POLICIES = ("legacy", "tanimoto", "legacy_gate_tanimoto",
            "energy_tanimoto")
DEFAULT_POLICY = "legacy"  # standing default; candidate != flip

NAMES = {
    "module": "scorer_modern128",
    "legacy_key": "11*dot - 9*ham_l1, gate -320 dim64; "
                  "11a - 29d - 9s in count form",
    "tanimoto": "J = (a-d)/U exact Fraction, dual-parity",
    "energy_window": "AllPairs length-filter bound on ternary "
                     "L0 buckets, zero false negatives",
    "positioning": "deterministic zero-float signed-Tanimoto "
                   "retrieval engine, gaia I2_S internal, "
                   "MS export-only",
    "close_256": "sha_tag126 chain identity, stored full",
    "trit256": "candidate dual-tag, non-cryptographic",
}

INVARIANTS = (
    "legacy scorer remains default routing; no silent flip",
    "flip parity exact for Tanimoto; legacy asymmetry measured",
    "no float and no division in the routing path",
    "energy window zero false negatives for both signs",
    "horizon abstention reported with reason, never forced",
    "no float in any sealed body; ratings as milli or p/q ints",
    "native capability probed via safe FFI before load; absent "
    "= labelled skip, canonical Python serves",
    "close_256 stored; alias16 display-only; no wall-clock",
    "deterministic rerun reproduces closes exactly",
    "candidate policies adopted only on operator word",
)


def _popcount(x):
    return bin(x).count("1")


def planes(row):
    """Pos/neg bit planes of a trit row as Python ints."""
    pos = 0
    neg = 0
    for i, v in enumerate(row):
        if v == 1:
            pos |= 1 << i
        elif v == -1:
            neg |= 1 << i
        elif v != 0:
            raise ValueError("trit row values must be -1/0/+1")
    return pos, neg


def counts(q, r):
    """(a, d, s, Eq, Er): agreements, disagreements,
    singletons (exactly one side nonzero), L0 energies."""
    qp, qn = planes(q)
    rp, rn = planes(r)
    a = _popcount(qp & rp) + _popcount(qn & rn)
    d = _popcount(qp & rn) + _popcount(qn & rp)
    eq = _popcount(qp) + _popcount(qn)
    er = _popcount(rp) + _popcount(rn)
    s = eq + er - 2 * (a + d)
    return a, d, s, eq, er


def dot_ham(q, r):
    a, d, s, _, _ = counts(q, r)
    return a - d, 2 * d + s


def legacy_key(q, r):
    dot, ham = dot_ham(q, r)
    return LEGACY_W_DOT * dot - LEGACY_W_HAM * ham


def legacy_weights():
    """Count-form weights: key = 11a - 29d - 9s (exact)."""
    return {"agreement": 11, "disagreement": -29, "singleton": -9,
            "asymmetry_ratio": "29/11",
            "flip_sum": "-18*(a+d+s) != 0"}


def legacy_flip_deviation(q, r):
    """key(q,-r) + key(q,r); zero iff flip-symmetric. Exact
    value -18*(a+d+s); measured in the bench, asserted here."""
    neg_r = [-v for v in r]
    return legacy_key(q, neg_r) + legacy_key(q, r)


def tanimoto(q, r):
    """Dual-parity signed Tanimoto J = (a-d)/U, exact Fraction.
    U = Eq + Er - (a+d). Disjoint or empty union -> 0."""
    a, d, _s, eq, er = counts(q, r)
    u = eq + er - (a + d)
    if u == 0:
        return Fraction(0, 1)
    return Fraction(a - d, u)


def passes_threshold(q, r, p_num, q_num):
    """Integer check |J| >= p_num/q_num with no float and no
    division: q_num*|a-d| >= p_num*(Eq+Er-a-d)."""
    if q_num <= 0 or p_num < 0:
        raise ValueError("threshold needs p>=0, q>0")
    a, d, _s, eq, er = counts(q, r)
    u = eq + er - a - d
    if u == 0:
        return p_num == 0  # J = 0 by definition; no vacuous pass
    return q_num * abs(a - d) >= p_num * u


def energy_window(eq, p_num, q_num):
    """Inclusive [lo, hi] L0-energy bounds a row must satisfy
    to reach |J| >= p_num/q_num against a query of energy eq.
    Integer ceil/floor only. Zero false negatives both signs."""
    if q_num <= 0 or p_num < 0:
        raise ValueError("threshold needs p>=0, q>0")
    if p_num == 0:
        return (0, 1 << 62)
    lo = -(-p_num * eq // q_num)          # ceil(p*eq/q)
    hi = (q_num * eq) // p_num            # floor(q*eq/p)
    return (lo, hi)


def _rank(scored, k):
    """Deterministic rank: score desc, row_id asc tie-break.
    scored: list of (score, row_id); score int or Fraction."""
    return sorted(scored, key=lambda t: (-t[0], t[1]))[:k]


def route(query, table, policy_id=DEFAULT_POLICY, k=5,
          threshold=(1, 5)):
    """Routing contract: query trit row + policy id -> ranked
    rows + abstention + stage survivor counts.

    table: list of (row_id, trit_row). threshold (p, q) is the
    |J| floor for the energy-window policy. Horizon rule:
    abstain when the best rating shows no positive agreement
    (legacy key at/below the -320 gate floor for legacy;
    best J <= 0 for Tanimoto policies), reported with reason.
    """
    if policy_id not in POLICIES:
        raise ValueError("unknown policy: %r" % (policy_id,))
    eq = sum(1 for v in query if v != 0)
    stages = {"table": len(table)}
    abstain = None
    if policy_id == "legacy":
        scored = [(legacy_key(query, row), rid)
                  for rid, row in table]
        stages["scored"] = len(scored)
        ranked = _rank(scored, k)
        if not ranked or ranked[0][0] < LEGACY_GATE:
            abstain = "best_legacy_key_below_gate_-320"
    elif policy_id == "tanimoto":
        scored = [(tanimoto(query, row), rid)
                  for rid, row in table]
        stages["scored"] = len(scored)
        ranked = _rank(scored, k)
        if not ranked or ranked[0][0] <= 0:
            abstain = "no_positive_tanimoto_agreement"
    elif policy_id == "legacy_gate_tanimoto":
        kept = [(rid, row) for rid, row in table
                if legacy_key(query, row) >= LEGACY_GATE]
        stages["after_legacy_gate"] = len(kept)
        scored = [(tanimoto(query, row), rid) for rid, row in kept]
        ranked = _rank(scored, k)
        if not ranked or ranked[0][0] <= 0:
            abstain = "no_positive_tanimoto_agreement"
    else:  # energy_tanimoto
        p_num, q_num = threshold
        lo, hi = energy_window(eq, p_num, q_num)
        kept = []
        for rid, row in table:
            er = sum(1 for v in row if v != 0)
            if lo <= er <= hi and passes_threshold(
                    query, row, p_num, q_num):
                kept.append((rid, row))
        stages["after_energy_window"] = len(kept)
        scored = [(tanimoto(query, row), rid) for rid, row in kept]
        ranked = _rank(scored, k)
        if not ranked or ranked[0][0] <= 0:
            abstain = "no_row_inside_energy_window_threshold"
    return {
        "policy": policy_id,
        "ranked": [{"row_id": rid,
                    "score_num": int(sc.numerator)
                    if isinstance(sc, Fraction) else int(sc),
                    "score_den": int(sc.denominator)
                    if isinstance(sc, Fraction) else 1}
                   for sc, rid in ranked],
        "abstained": abstain is not None,
        "abstain_reason": abstain,
        "stages": stages,
        "query_energy": eq,
    }


def seal_route(run_body, prev_256=GENESIS_256, trit_prev=None):
    """Flagstaff 6/6 receipt + dual-tag seal over a route run
    summary body (ints/strings only; no float, no wall-clock)."""
    probes = capability_probe()
    note = ("scorer_modern128 policy=%s queries=%s abstentions=%s"
            % (run_body.get("policy", "?"),
               run_body.get("queries", "?"),
               run_body.get("abstentions", "?")))
    votes = flagstaff_votes(note, prev_256, b"scorer-route")
    if not all(votes.values()):
        raise ValueError("Flagstaff denied scorer_modern128: %s"
                         % (votes,))
    body = dict(run_body)
    body.update({
        "kind": "scorer_modern128_route",
        "protocol": PROTOCOL,
        "rate_milli": round(RATE * 1000),
        "bind": BIND,
        "flags": {k: bool(v) for k, v in FLAGS.items()},
        "probes": [{"candidate": p["candidate"],
                    "present": p["present"], "label": p["label"],
                    "method": p["method"]} for p in probes],
        "served_by": "python_reference",
        "flagstaff_votes": votes,
        "train": False,
        "candidate_default": False,
    })
    close = sha_tag126.close_256(prev_256, body)
    trit = trit256.close(trit_prev or prev_256, body)
    receipt = {
        "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
        "flags": dict(FLAGS), "votes": votes,
        "votes_passed": sum(votes.values()), "note": note,
        "prev_256": prev_256, "close": close[:16],
        "close_256": close, "alias16": close[:16],
        "arc_key_16": sha_tag126.arc_key_16(body),
        "trit_prev": trit_prev or prev_256,
        "trit256_close": trit["digest"],
        "trit256_alias16": trit["alias16"],
        "trit256_form": trit["form"],
        "label": "dual-tag: sha256 of record, trit256 candidate",
    }
    return {"module": "scorer_modern128", "seal_body": body,
            "receipt": receipt, "close": close[:16],
            "close_256": close, "trit256_close": trit["digest"]}


def verify_seal(sealed):
    body = sealed["seal_body"]
    receipt = sealed["receipt"]
    if sha_tag126.close_256(receipt["prev_256"], body) \
            != sealed["close_256"]:
        return False
    trit = trit256.close(receipt["trit_prev"], body)
    if trit["digest"] != sealed["trit256_close"]:
        return False
    return receipt["votes_passed"] == 6


def status():
    """Read-only MCP-shaped status; no write tools."""
    return {
        "module": "scorer_modern128",
        "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
        "policies": list(POLICIES),
        "default_policy": DEFAULT_POLICY,
        "legacy_gate": LEGACY_GATE,
        "legacy_weights": legacy_weights(),
        "native_probe": {p["candidate"]: p["label"]
                         for p in capability_probe()},
        "read_only": True, "write_tools": [],
        "candidate_not_default": True,
    }
