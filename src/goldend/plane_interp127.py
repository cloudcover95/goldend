# SPDX-License-Identifier: MIT
"""Stage127: plane interpolation integration pipe.

Cloud directive 2026-12-30: integrate RoPE (rotary) BitNet dataset
automation, the tritpack compiler engine, and the goldend protocol
for data interpolation into a plane. Four surfaces, one pipe:

1. BitNet dataset automation. The live dataset classes register
   under schematic names (DS-<PLANE>-<CLASS>-<STATE>) with plane,
   provenance, purity/synthetic label, completeness, and a
   trainable flag. Incomplete or unadopted datasets register as
   trainable=false and anchor-ineligible; they are never silently
   completed or adopted by this module. Registration is validated
   and additive: register_dataset returns a new registry and never
   mutates the canonical one.

2. RoPE (rotary) positions. Sequence positions over dataset rows
   use the canonical rope_rotary121 home for the float reference
   path. Anything feeding a digest uses the fixed-point Q15 angle
   path below: integer frequency constants, integer CORDIC, no
   float in the Q15 segment (source-checked by the standing
   tests). Q15-vs-float rotation error is measured in tests and
   bounded; the float path is parity evidence, not seal input.

3. Data interpolation into plane. Anchors are dim64 trit rows
   (junior_absmean/gamma quant on output). RoPE positions the
   anchors; the deterministic RoPE kernel over relative position
   (mean pair cosine, Q15 integer) sets integer permille weights
   (largest-remainder normalization, exact-node property). Anchor
   latents themselves stay unrotated -- RoPE positions queries and
   keys, values are interpolated as content -- then the weighted
   latent is gamma-quantized back to trits routed to the target
   plane.
   Horizon abstention (seqmodel121 pattern): when the anchors'
   mean scorer agreement with their context mean is <= 0, or a
   query has no positive RoPE kernel, the row abstains -- reported
   with plane=None, never forced into a plane. No randomness in
   the pipe; fixture anchors are seeded and the seed is recorded
   in the receipt.

4. Tritpack compiler engine + protocol seal. Accepted rows pack
   gaia I2_S (proof vector [0,1,-1,0] -> 0x24; MS export labelled
   only, 0x49) into a TPK1 container byte-compatible with
   tritpack-compiler-engine (MAGIC + u32be header_len + JSON
   header + payload + sha256 trailer), scored with the exact
   compiler trit256_score body shape so the compiler's
   score_container/parse_container verify it round-trip. A scored
   listing binds every row record (accepted and abstained) plus
   the container. The run seals dual-tag: sha_tag126 close_256 of
   record plus trit256 candidate, under a Flagstaff 6-vote receipt
   carrying dataset names, plane, anchor count, abstention count,
   and close. No wall-clock enters any seal; deterministic rerun
   reproduces closes exactly.

Evidence labels, honest: interpolation quality is measured only as
leave-one-out anchor-reconstruction error on fixture/probe rows.
No trained-model claim; train=false stands; the JuniorLLM overlay
is absent and never invented; trit256 remains a non-cryptographic
candidate behind sha_tag126. Stdlib only. Protocol
goldend-osai-omega/1, rate 0.05, loopback; flags mint/socket/
fetch/model_pull/ue5_launch/ml_kem/train all false.
"""
from __future__ import annotations

import copy
import hashlib
import json
import random
import re
import struct

from .core import (PROTOCOL, RATE, BIND, FLAGS, flagstaff_votes,
                   pack_i2s_hex, pack_trits, unpack_trits)
from .gamma_scale121 import gamma_of
from .rope_rotary121 import rope_rotate
from . import sha_tag126
from . import trit256

DIM = 64
PLANES = ("os", "vault", "notes", "media", "cad", "stock")
PLANE_ROLES = {
    "os": "protocol core, registry, sealed ledgers",
    "vault": "custody, identity, raw shard holding",
    "notes": "corpus and knowledge rows",
    "media": "scene, frame, generative surfaces",
    "cad": "design, drive, fabrication geometry",
    "stock": "finance lakes and quant rows",
}
GENESIS_256 = "0" * 64
CONTAINER_MAGIC = b"TPK1"
CONTAINER_ENGINE = "tritpack-compiler"
CONTAINER_VERSION = "1.3.0"
CONTAINER_FORMAT = "i2s_gaia"
LISTING_FORM = "trit256/162trit gaia-i2s plane-interp127 listing"
CONTAINER_SCORE_FORM = "trit256/162trit gaia-i2s compiler-score126"

NAMES = {
    "module": "plane_interp127",
    "dataset_schematic": "DS-<PLANE>-<CLASS>-<STATE>, plane segment "
                         "must match the entry plane",
    "rope_q15": "fixed-point Q15 RoPE angle path; integer CORDIC; "
                "the only RoPE form allowed to feed a digest",
    "rope_float": "rope_rotary121.rope_rotate reference path; "
                  "parity evidence only, never seal input",
    "horizon_abstention": "agreement with context mean <= 0 or no "
                          "positive RoPE kernel -> abstain, "
                          "plane=None, reported not forced",
    "container": "TPK1 tritpack-compiler container shape; sha256 "
                 "trailer of record, trit256 score alongside",
    "close_256": "sha_tag126 chain identity, stored full 64-hex",
    "trit256": "candidate dual-tag, 82-hex gaia packed, "
               "non-cryptographic, never default",
}

INVARIANTS = (
    "incomplete/unadopted datasets trainable=false, never silently "
    "completed or adopted",
    "no float in the Q15 RoPE segment or in any sealed body",
    "abstained rows carry plane=None and are reported, never forced",
    "gaia I2_S internal; MS packing labelled export only",
    "close_256 stored; alias16 display-only; no wall-clock in seals",
    "deterministic rerun reproduces closes exactly; seed recorded",
    "fixture rows labelled synthetic; no trained-model claim",
    "train=false; overlay absent; trit256 candidate only",
)

# --- 1. BitNet dataset automation: schematic registry -------------------
# Records/provenance are the measured bench state (corpus purity
# gate120, corpus_refresh117, tda121/122 candidate state,
# drive_parquet117 shard state, black_hole117 finance lakes,
# canonical_ledger126 sealed export). This registry is bookkeeping
# and routing metadata; it does not load dataset rows.
DATASETS = (
    {
        "schematic_name": "DS-NOTES-CORPUS-5445-CANONICAL",
        "name": "corpus5445",
        "plane": "notes",
        "provenance": "bench/corpus canonical corpus; purity_gate120 "
                      "file-derived audit 5445/5445",
        "purity": "file_derived_pure",
        "synthetic": False,
        "completeness": "complete",
        "records": 5445,
        "trainable": True,
        "anchor_eligible": True,
        "notes": "canonical corpus of record; same-domain@5 0.5209",
    },
    {
        "schematic_name": "DS-NOTES-CORPUS-DELTA117-UNADOPTED",
        "name": "corpus117_delta",
        "plane": "notes",
        "provenance": "bench/corpus/corpus117_delta.jsonl; "
                      "corpus_refresh117 delta469",
        "purity": "file_derived_delta_unadopted",
        "synthetic": False,
        "completeness": "candidate",
        "records": 469,
        "trainable": False,
        "anchor_eligible": False,
        "notes": "merged5914 candidate not adopted; dilution "
                 "-0.0065 vs canonical hold",
    },
    {
        "schematic_name": "DS-NOTES-CORPUS-6097-CANDIDATE",
        "name": "candidate6097",
        "plane": "notes",
        "provenance": "canonical5445 + corpus117 delta469 + "
                      "corpus119 delta183; tda121/tda122 state",
        "purity": "file_derived_candidate_unadopted",
        "synthetic": False,
        "completeness": "candidate",
        "records": 6097,
        "trainable": False,
        "anchor_eligible": False,
        "notes": "full@5 0.5148 < canonical 0.5209; adoption is "
                 "Cloud's call, never silent",
    },
    {
        "schematic_name": "DS-VAULT-WIKITEXT-SHARDS-INCOMPLETE",
        "name": "wikitext_shards",
        "plane": "vault",
        "provenance": "Drive shard files; drive_parquet117 measured "
                      "shard0 duplicated, shard1 absent",
        "purity": "external_incomplete",
        "synthetic": False,
        "completeness": "incomplete",
        "records": 900675,
        "unique_records": 496535,
        "missing": ["shard1"],
        "duplicates": 1,
        "trainable": False,
        "anchor_eligible": False,
        "notes": "900675 observed shard0 rows, 35.3% empty; never "
                 "labelled full, never silently completed",
    },
    {
        "schematic_name": "DS-STOCK-FINANCE-LAKES1935-FROZEN",
        "name": "finance_lakes",
        "plane": "stock",
        "provenance": "WEB3_FINANCE_LAKE Drive files; "
                      "black_hole117 measured state",
        "purity": "frozen_placeholder_field",
        "synthetic": False,
        "completeness": "frozen",
        "records": 1935,
        "lakes": 4,
        "trainable": False,
        "anchor_eligible": False,
        "notes": "q>=0.85 zero rows; liq_align constant 0.5 "
                 "placeholder, never computed",
    },
    {
        "schematic_name": "DS-OS-CANONICAL-LEDGER126-SEALED",
        "name": "canonical_ledger126",
        "plane": "os",
        "provenance": "bench/canonical_ledger126.py sealed export; "
                      "dual-tagged sha256 + trit256",
        "purity": "sealed_export",
        "synthetic": False,
        "completeness": "sealed_export",
        "records": 31,
        "trainable": False,
        "anchor_eligible": False,
        "notes": "sealed pack-side export of record; not latent "
                 "training rows",
    },
)

_SCHEMATIC_RE = re.compile(
    r"^DS-(OS|VAULT|NOTES|MEDIA|CAD|STOCK)-[A-Z0-9]+"
    r"(?:-[A-Z0-9]+)*$")
_COMPLETENESS = ("complete", "incomplete", "candidate", "frozen",
                 "sealed_export")
_REQUIRED_FIELDS = frozenset({
    "schematic_name", "name", "plane", "provenance", "purity",
    "synthetic", "completeness", "records", "trainable",
    "anchor_eligible", "notes",
})


def validate_dataset_entry(entry):
    """Validate one schematic dataset entry; returns a clean copy.

    Fail-closed: an incomplete/candidate/frozen/sealed dataset may
    not register trainable, a synthetic dataset may not claim
    file-derived purity, and the schematic plane segment must match
    the entry plane.
    """
    if not isinstance(entry, dict):
        raise ValueError("dataset entry must be a dict")
    missing = _REQUIRED_FIELDS - set(entry)
    if missing:
        raise ValueError(f"dataset entry missing fields {sorted(missing)}")
    e = copy.deepcopy(entry)
    if e["plane"] not in PLANES:
        raise ValueError(f"unknown plane {e['plane']!r}; planes {PLANES}")
    if not isinstance(e["schematic_name"], str) or \
            not _SCHEMATIC_RE.match(e["schematic_name"]):
        raise ValueError(
            f"schematic_name {e['schematic_name']!r} must match "
            "DS-<PLANE>-<CLASS>-<STATE>")
    if e["schematic_name"].split("-")[1].lower() != e["plane"]:
        raise ValueError("schematic plane segment must match plane")
    if not isinstance(e["name"], str) or not e["name"]:
        raise ValueError("dataset name must be a non-empty string")
    for field in ("provenance", "purity", "notes"):
        if not isinstance(e[field], str) or not e[field]:
            raise ValueError(f"dataset {field} must be non-empty text")
    for field in ("synthetic", "trainable", "anchor_eligible"):
        if not isinstance(e[field], bool):
            raise ValueError(f"dataset {field} must be bool")
    if e["completeness"] not in _COMPLETENESS:
        raise ValueError(
            f"completeness must be one of {_COMPLETENESS}")
    if e["completeness"] != "complete" and e["trainable"]:
        raise ValueError(
            "incomplete/candidate/frozen/sealed datasets register "
            "trainable=false; never silently completed")
    if e["synthetic"] and e["purity"] == "file_derived_pure":
        raise ValueError(
            "synthetic dataset may not claim file_derived_pure")
    if e["records"] is not None and (
            isinstance(e["records"], bool)
            or not isinstance(e["records"], int)
            or e["records"] < 0):
        raise ValueError("records must be a non-negative int or None")
    return e


def validate_registry(entries=DATASETS):
    """Validate a whole registry; returns clean copies."""
    clean = [validate_dataset_entry(e) for e in entries]
    schematics = [e["schematic_name"] for e in clean]
    names = [e["name"] for e in clean]
    if len(set(schematics)) != len(schematics):
        raise ValueError("duplicate schematic_name in registry")
    if len(set(names)) != len(names):
        raise ValueError("duplicate dataset name in registry")
    return clean


def register_dataset(entry, registry=DATASETS):
    """Additive registration: returns a NEW validated registry.

    The canonical DATASETS tuple is never mutated; adoption of a
    candidate or completion of an incomplete dataset is an explicit
    new entry state, not a silent flip here.
    """
    clean = validate_registry(registry)
    clean.append(validate_dataset_entry(entry))
    return validate_registry(clean)


def get_dataset(name_or_schematic, registry=DATASETS):
    for e in validate_registry(registry):
        if name_or_schematic in (e["name"], e["schematic_name"]):
            return e
    raise ValueError(f"unregistered dataset {name_or_schematic!r}")


def dataset_registry():
    """Canonical registry + plane roles, dual-tag sealed."""
    entries = validate_registry()
    body = {
        "kind": "plane_interp127_dataset_registry",
        "planes": list(PLANES),
        "plane_roles": dict(PLANE_ROLES),
        "datasets": entries,
        "trainable": [e["name"] for e in entries if e["trainable"]],
        "anchor_eligible": [e["name"] for e in entries
                            if e["anchor_eligible"]],
    }
    close = sha_tag126.close_256(GENESIS_256, body)
    trit = trit256.close(trit256.GENESIS, body)
    return {**body, "close_256": close, "alias16": close[:16],
            "trit256_close": trit["digest"],
            "trit256_alias16": trit["alias16"]}


# --- 2. RoPE (rotary) Q15 fixed-point path ------------------------------
# Q15-BEGIN: integer arithmetic only below this marker until Q15-END.
# Frequency constants are round(10000^(-j/32) * 2^32) radians per
# position for pair j of dim64 (theta_j = pos * base^(-2j/64),
# base 10000, the rope_rotary121 schedule), embedded as integer
# literals generated offline. Cos/sin via integer CORDIC (Q30
# internal, Q15 output). This segment feeds digests; the standing
# tests source-check it for non-integer tokens.
_FREQ_Q32 = (
    4294967296, 3220771105, 2415237601, 1811172691, 1358187913,
    1018497251, 763765191, 572743094, 429496730, 322077110,
    241523760, 181117269, 135818791, 101849725, 76376519, 57274309,
    42949673, 32207711, 24152376, 18111727, 13581879, 10184973,
    7637652, 5727431, 4294967, 3220771, 2415238, 1811173, 1358188,
    1018497, 763765, 572743,
)
_ATAN_Q30 = (
    843314857, 497837829, 263043837, 133525159, 67021687, 33543516,
    16775851, 8388437, 4194283, 2097149, 1048576, 524288, 262144,
    131072, 65536, 32768, 16384, 8192, 4096, 2048, 1024, 512, 256,
    128,
)
_CORDIC_GAIN_INV_Q30 = 652032874
_PI_Q30 = 3373259426
_TWO_PI_Q32 = 26986075409
_Q15_ONE = 32768


def _round_div(numer, denom):
    if numer >= 0:
        return (numer + denom // 2) // denom
    return -((-numer + denom // 2) // denom)


def angle_q15(pos, pair, dim=DIM):
    """(cos_q15, sin_q15) for RoPE pair `pair` at position `pos`.

    Integer only. Canonical dim64 (32 pairs); other dims are
    rejected rather than approximated off-schedule.
    """
    if dim != DIM:
        raise ValueError("Q15 RoPE table is canonical dim64 only")
    if isinstance(pos, bool) or not isinstance(pos, int):
        raise ValueError("position must be an int")
    if isinstance(pair, bool) or not isinstance(pair, int) \
            or not 0 <= pair < DIM // 2:
        raise ValueError("pair must be in [0, 32)")
    angle = ((pos * _FREQ_Q32[pair]) % _TWO_PI_Q32) >> 2
    if angle > _PI_Q30:
        angle -= 2 * _PI_Q30
    sign = 1
    half_pi = _PI_Q30 // 2
    if angle > half_pi:
        angle -= _PI_Q30
        sign = -1
    elif angle < -half_pi:
        angle += _PI_Q30
        sign = -1
    x = _CORDIC_GAIN_INV_Q30
    y = 0
    for i in range(len(_ATAN_Q30)):
        if angle >= 0:
            x, y, angle = x - (y >> i), y + (x >> i), \
                angle - _ATAN_Q30[i]
        else:
            x, y, angle = x + (y >> i), y - (x >> i), \
                angle + _ATAN_Q30[i]
    return (sign * _round_div(x, 1 << 15),
            sign * _round_div(y, 1 << 15))


def angle_table_q15(max_pos, dim=DIM):
    """Precomputed Q15 (cos, sin) per (pos, pair), integer only."""
    if isinstance(max_pos, bool) or not isinstance(max_pos, int) \
            or max_pos < 0:
        raise ValueError("max_pos must be a non-negative int")
    return tuple(
        tuple(angle_q15(pos, pair, dim) for pair in range(DIM // 2))
        for pos in range(max_pos))


def rope_rotate_q15_int(vec, pos, dim=DIM):
    """Rotate a dim64 vector by RoPE at `pos`; Q15-scaled ints out.

    Input entries are ints (trits for anchors); output entry i is
    round(32768 * rotated_i) up to CORDIC/table error, computed
    with integer arithmetic only.
    """
    if dim != DIM or len(vec) != DIM:
        raise ValueError("Q15 RoPE rotation is canonical dim64 only")
    out = [0] * DIM
    for pair in range(DIM // 2):
        c, s = angle_q15(pos, pair, dim)
        x, y = vec[2 * pair], vec[2 * pair + 1]
        out[2 * pair] = x * c - y * s
        out[2 * pair + 1] = x * s + y * c
    return out


def rope_kernel_q15(delta):
    """Mean cos over RoPE pairs at relative position delta, Q15 int.

    Depends only on the relative position (the RoPE relative
    property), integer only; this is the interpolation kernel.
    """
    total = sum(angle_q15(delta, pair)[0]
                for pair in range(DIM // 2))
    return _round_div(total, DIM // 2)
# Q15-END


def rope_rotate_q15(vec, pos):
    """Q15 rotation scaled back to floats, for parity reporting."""
    return [v / _Q15_ONE for v in rope_rotate_q15_int(vec, pos)]


def q15_parity(vec, positions):
    """Max |Q15 - float rope_rotary121| rotation error, measured."""
    worst = 0.0
    for pos in positions:
        ref = rope_rotate(vec, pos)
        got = rope_rotate_q15(vec, pos)
        worst = max(worst,
                    max(abs(a - b) for a, b in zip(ref, got)))
    return worst


# --- 3. Data interpolation into plane -----------------------------------

def _scorer(a, b):
    """Protocol scorer key 11*dot - 9*ham_l1 (dim64, gate -320)."""
    return (11 * sum(x * y for x, y in zip(a, b))
            - 9 * sum(abs(x - y) for x, y in zip(a, b)))


def _mean_trits(rows):
    return [round(sum(r[i] for r in rows) / len(rows))
            for i in range(DIM)]


def context_agreement(anchor_rows):
    """Mean scorer agreement of anchors with their context mean.

    seqmodel121 horizon pattern: at or below zero the mean pack
    represents nothing the context said -- abstain.
    """
    if not anchor_rows:
        return None
    mean = _mean_trits(anchor_rows)
    scores = [_scorer(mean, r) for r in anchor_rows]
    return sum(scores) / len(scores)


def _validate_trit_row(row, what="row"):
    if not isinstance(row, (list, tuple)) or len(row) != DIM:
        raise ValueError(f"{what} must be a dim64 trit row")
    out = []
    for t in row:
        if isinstance(t, bool) or t not in (-1, 0, 1):
            raise ValueError(f"{what} non-trit rejected: {t!r}")
        out.append(int(t))
    return out


def _normalize_anchors(anchors, allow_ineligible=False):
    if not anchors:
        raise ValueError("at least one anchor is required")
    out = []
    for i, a in enumerate(anchors):
        if not isinstance(a, dict):
            raise ValueError("anchor must be a dict")
        entry = get_dataset(a.get("dataset"))
        pos = a.get("position")
        if isinstance(pos, bool) or not isinstance(pos, int) or pos < 0:
            raise ValueError("anchor position must be a non-negative int")
        if not entry["anchor_eligible"] and not allow_ineligible:
            raise ValueError(
                f"dataset {entry['name']} is anchor-ineligible "
                f"({entry['completeness']}); pass "
                "allow_ineligible=True to override explicitly")
        out.append({
            "index": i,
            "dataset": entry["name"],
            "schematic_name": entry["schematic_name"],
            "dataset_plane": entry["plane"],
            "dataset_completeness": entry["completeness"],
            "anchor_eligible": entry["anchor_eligible"],
            "position": pos,
            "row": _validate_trit_row(a.get("row"), "anchor row"),
            "label": a.get("label"),
            "row_provenance": a.get(
                "row_provenance", "caller_supplied_probe_row"),
        })
    return out


def _weights_permille(query_pos, anchors):
    """Deterministic integer permille weights from RoPE positions.

    Exact-node property: a query on an anchor position weights only
    the anchors on that position (split evenly). Otherwise weight
    is the fourth power of the positive RoPE kernel over relative
    position, normalized to permille by largest remainder with
    anchor-index tie-break. Returns (weights, kernels_q15) or
    (None, kernels_q15) when no kernel is positive.
    """
    kernels = [rope_kernel_q15(query_pos - a["position"])
               for a in anchors]
    exact = [i for i, a in enumerate(anchors)
             if a["position"] == query_pos]
    if exact:
        weights = [0] * len(anchors)
        base, rem = divmod(1000, len(exact))
        for rank, i in enumerate(exact):
            weights[i] = base + (1 if rank < rem else 0)
        return weights, kernels
    raw = [max(0, k) ** 4 for k in kernels]
    total = sum(raw)
    if total <= 0:
        return None, kernels
    weights = [r * 1000 // total for r in raw]
    remainders = sorted(
        range(len(raw)),
        key=lambda i: (-(raw[i] * 1000 - weights[i] * total), i))
    for i in remainders[:1000 - sum(weights)]:
        weights[i] += 1
    return weights, kernels


def _interpolate_rows(anchors, query_positions, target_plane):
    agreement = context_agreement([a["row"] for a in anchors])
    rows = []
    for qi, qpos in enumerate(query_positions):
        base = {
            "query_index": qi,
            "query_position": qpos,
            "intended_plane": target_plane,
            "agreement_milli": (None if agreement is None
                                else round(agreement * 1000)),
        }
        if agreement is None or agreement <= 0:
            rows.append({**base, "abstained": True, "plane": None,
                         "reason": "horizon_agreement_nonpositive",
                         "weights": []})
            continue
        weights, kernels = _weights_permille(qpos, anchors)
        weight_rows = [{
            "anchor_index": a["index"],
            "dataset": a["dataset"],
            "schematic_name": a["schematic_name"],
            "anchor_position": a["position"],
            "kernel_q15": kernels[i],
            "weight_permille": (0 if weights is None
                                else weights[i]),
        } for i, a in enumerate(anchors)]
        if weights is None:
            rows.append({**base, "abstained": True, "plane": None,
                         "reason": "no_positive_rope_kernel",
                         "weights": weight_rows})
            continue
        latent = [0.0] * DIM
        for i, a in enumerate(anchors):
            if weights[i] == 0:
                continue
            # Values interpolate as content; RoPE positioned the
            # anchors and set the kernel weights above.
            scale = weights[i] / 1000
            for j in range(DIM):
                latent[j] += a["row"][j] * scale
        g = gamma_of(latent)
        trits = g["trits"]
        rows.append({
            **base,
            "abstained": False,
            "plane": target_plane,
            "reason": None,
            "weights": weight_rows,
            "latent_milli": [round(v * 1000) for v in latent],
            "gamma_micro": round(g["gamma"] * 1000000),
            "trits": trits,
            "i2s_hex": pack_i2s_hex(trits, "gaia"),
            "i2s_hex_ms_export_only": pack_i2s_hex(trits, "ms"),
        })
    return rows, agreement


def anchor_reconstruction(anchors):
    """Leave-one-out anchor reconstruction error, fixture-grade.

    Each anchor is predicted from the remaining anchors at its own
    position; error is ham_l1 between predicted and actual trit
    rows. This is the only interpolation-quality claim this module
    makes, and only over the supplied probe/fixture rows.
    """
    if len(anchors) < 2:
        return {"anchors": len(anchors), "scored": 0,
                "abstained": 0, "ham_l1_total": 0,
                "ham_l1_mean_milli": None, "exact_rows": 0,
                "label": "leave_one_out_probe_rows_only"}
    scored = abstained = exact = ham_total = 0
    for i, a in enumerate(anchors):
        rest = anchors[:i] + anchors[i + 1:]
        rows, _ = _interpolate_rows(rest, [a["position"]], "os")
        if rows[0]["abstained"]:
            abstained += 1
            continue
        ham = sum(abs(x - y)
                  for x, y in zip(rows[0]["trits"], a["row"]))
        ham_total += ham
        scored += 1
        exact += 1 if ham == 0 else 0
    return {
        "anchors": len(anchors), "scored": scored,
        "abstained": abstained, "ham_l1_total": ham_total,
        "ham_l1_mean_milli": (None if not scored else
                              round(ham_total * 1000 / scored)),
        "exact_rows": exact,
        "label": "leave_one_out_probe_rows_only",
    }


def fixture_anchors(seed=127, count=4, dataset="corpus5445",
                    spacing=8):
    """Seeded synthetic fixture anchors, labelled at source.

    Rows are synthetic probes around a shared base pattern; they are
    NOT rows drawn from the named dataset. The seed travels into
    the run receipt when the caller passes it through.
    """
    rng = random.Random(seed)
    base = [rng.choice((-1, 0, 1)) for _ in range(DIM)]
    anchors = []
    for i in range(count):
        row = list(base)
        for _ in range(6):
            row[rng.randrange(DIM)] = rng.choice((-1, 0, 1))
        anchors.append({
            "dataset": dataset,
            "position": i * spacing,
            "row": row,
            "label": f"fixture_anchor_{i}",
            "row_provenance": "synthetic_fixture_not_dataset_rows",
        })
    return anchors


# --- 4. Tritpack container, scored listing, protocol seal ---------------

def _canonical_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def build_container(rows, target_plane):
    """TPK1 container over accepted rows, compiler-shaped.

    Byte layout mirrors tritpack-compiler-engine compile_container
    with format i2s_gaia: MAGIC + u32be header_len + JSON header +
    gaia payload + sha256(header+payload) trailer. The compiler's
    parse_container/score_container verify this round-trip (tested
    against the engine tree when present).
    """
    accepted = [r for r in rows if not r["abstained"]]
    trits = []
    for r in accepted:
        trits.extend(r["trits"])
    payload = pack_trits(trits, "gaia") if trits else b""
    nnz = sum(1 for t in trits if t)
    header = {
        "engine": CONTAINER_ENGINE,
        "version": CONTAINER_VERSION,
        "format": CONTAINER_FORMAT,
        "n": len(trits),
        "nnz": nnz,
        "zero_fraction": (0.0 if not trits
                          else (len(trits) - nnz) / len(trits)),
        "payload_bytes": len(payload),
        "actual_bpw": (0.0 if not trits
                       else len(payload) * 8 / len(trits)),
        "source": f"plane_interp127:{target_plane}",
    }
    hj = _canonical_json(header).encode("utf-8")
    body = hj + payload
    blob = (CONTAINER_MAGIC + struct.pack(">I", len(hj)) + body
            + hashlib.sha256(body).digest())
    return blob, header


def score_container(blob, prev=GENESIS_256):
    """Trit256 container score, exact compiler score body shape.

    Mirrors tritpack.trit256_score.score_container: verifies the
    sha256 trailer (reject, not repair), then seals header facts +
    trailer digest under trit256 chained from prev. The trailer
    remains the integrity record; this is the dual-tag companion.
    """
    if len(blob) < 4 + 4 + 32 or blob[:4] != CONTAINER_MAGIC:
        raise ValueError("not a TPK1 container")
    (hlen,) = struct.unpack(">I", blob[4:8])
    if len(blob) < 8 + hlen + 32:
        raise ValueError("container truncated")
    hj = blob[8:8 + hlen]
    payload = blob[8 + hlen:-32]
    trailer = blob[-32:]
    if hashlib.sha256(hj + payload).digest() != trailer:
        raise ValueError("container sha256 mismatch: corrupt/tampered")
    header = json.loads(hj)
    if len(payload) != header["payload_bytes"]:
        raise ValueError("payload length mismatch")
    body = {"kind": "tpk_container",
            "engine": header.get("engine"),
            "version": header.get("version"),
            "format": header.get("format"),
            "n": header.get("n"),
            "nnz": header.get("nnz"),
            "payload_bytes": header.get("payload_bytes"),
            "trailer_sha256": trailer.hex(),
            "blob_sha256": hashlib.sha256(blob).hexdigest(),
            "bytes": len(blob)}
    sealed = trit256.close(prev, body)
    return {"trit256_close": sealed["digest"],
            "trit256_alias16": sealed["alias16"],
            "trit256_form": CONTAINER_SCORE_FORM,
            "sha256": body["blob_sha256"],
            "trailer_sha256": body["trailer_sha256"],
            "bytes": len(blob),
            "header": header}


def _listing_entries(rows, blob, target_plane):
    entries = []
    for r in rows:
        record = _canonical_json(r).encode("utf-8")
        plane = r["plane"] if not r["abstained"] else "abstained"
        entries.append({
            "path": f"plane/{plane}/row-{r['query_index']:04d}"
                    f"-pos{r['query_position']:06d}.json",
            "size": len(record),
            "sha256": hashlib.sha256(record).hexdigest(),
        })
    entries.append({
        "path": f"plane/{target_plane}/interpolated.tpk",
        "size": len(blob),
        "sha256": hashlib.sha256(blob).hexdigest(),
    })
    entries.sort(key=lambda e: e["path"])
    return entries


def score_listing(entries, prev_256):
    """Per-entry trit256 tags + chained listing close.

    Same binding shape as bench pack_trit256_score126: tags bind
    (path, size, sha256); the chain seals each entry body in path
    order from prev_256.
    """
    rows = sorted(entries, key=lambda e: e["path"])
    paths = [e["path"] for e in rows]
    if len(set(paths)) != len(paths):
        raise ValueError("listing contains duplicate paths")
    prev = prev_256
    tags = []
    for e in rows:
        if not isinstance(e["size"], int) or e["size"] < 0:
            raise ValueError(f"listing size invalid for {e['path']!r}")
        if not isinstance(e["sha256"], str) \
                or len(e["sha256"]) != 64:
            raise ValueError(
                f"listing sha256 must be 64 hex for {e['path']!r}")
        int(e["sha256"], 16)
        tag = trit256.trit256_hex(
            f"{e['path']}|{e['size']}|{e['sha256']}".encode("utf-8"))
        tags.append({"path": e["path"], "trit256_tag": tag})
        body = {"kind": "plane_interp127_file", "path": e["path"],
                "size": e["size"], "sha256": e["sha256"],
                "trit256_tag": tag}
        prev = trit256.close(prev, body)["digest"]
    return {"trit256_listing_close": prev,
            "trit256_alias16": prev[:16],
            "trit256_files": len(rows),
            "trit256_form": LISTING_FORM,
            "trit256_tags": tags}


def run_plane_interpolation(anchors, target_plane,
                            query_positions=None,
                            prev_256=GENESIS_256, trit_prev=None,
                            seed=None, allow_ineligible=False):
    """Full pipe: registry -> RoPE Q15 -> interpolate -> seal.

    Returns rows (accepted routed to target_plane, abstained with
    plane=None), the TPK1 container (hex), scored listing, and a
    Flagstaff 6-vote dual-tag receipt. Deterministic: no wall-clock
    or unseeded randomness anywhere in the seal.
    """
    if target_plane not in PLANES:
        raise ValueError(f"unknown plane {target_plane!r}; {PLANES}")
    norm = _normalize_anchors(anchors,
                              allow_ineligible=allow_ineligible)
    if query_positions is None:
        positions = sorted({a["position"] for a in norm})
        if len(positions) == 1:
            query_positions = positions
        else:
            query_positions = [
                (positions[i] + positions[i + 1]) // 2
                for i in range(len(positions) - 1)]
    queries = []
    for q in query_positions:
        if isinstance(q, bool) or not isinstance(q, int) or q < 0:
            raise ValueError(
                "query positions must be non-negative ints")
        queries.append(q)
    rows, agreement = _interpolate_rows(norm, queries, target_plane)
    reconstruction = anchor_reconstruction(norm)
    blob, header = build_container(rows, target_plane)
    container_score = score_container(blob, prev=prev_256)
    entries = _listing_entries(rows, blob, target_plane)
    listing = score_listing(entries, prev_256)
    accepted = [r for r in rows if not r["abstained"]]
    abstained = [r for r in rows if r["abstained"]]
    datasets = sorted({a["dataset"] for a in norm})
    schematics = sorted({a["schematic_name"] for a in norm})
    note = (f"plane_interp127 datasets={','.join(datasets)} "
            f"plane={target_plane} anchors={len(norm)} "
            f"accepted={len(accepted)} abstained={len(abstained)}")
    votes = flagstaff_votes(note, prev_256, blob)
    if not all(votes.values()):
        raise ValueError(f"Flagstaff denied plane_interp127: {votes}")
    body = {
        "kind": "plane_interp127_run",
        "protocol": PROTOCOL,
        "rate_milli": round(RATE * 1000),
        "bind": BIND,
        "flags": {k: bool(v) for k, v in FLAGS.items()},
        "datasets": datasets,
        "schematic_names": schematics,
        "plane": target_plane,
        "anchor_count": len(norm),
        "query_positions": queries,
        "accepted_count": len(accepted),
        "abstention_count": len(abstained),
        "agreement_milli": (None if agreement is None
                            else round(agreement * 1000)),
        "allow_ineligible": bool(allow_ineligible),
        "ineligible_datasets_used": sorted({
            a["dataset"] for a in norm if not a["anchor_eligible"]}),
        "row_provenance": sorted({a["row_provenance"] for a in norm}),
        "seed": seed,
        "reconstruction": reconstruction,
        "container_sha256": container_score["sha256"],
        "container_bytes": len(blob),
        "container_trit256_close": container_score["trit256_close"],
        "listing_trit256_close": listing["trit256_listing_close"],
        "listing_files": listing["trit256_files"],
        "flagstaff_votes": votes,
        "rows": [{
            "query_index": r["query_index"],
            "query_position": r["query_position"],
            "abstained": r["abstained"],
            "plane": r["plane"],
            "reason": r["reason"],
            "i2s_hex": r.get("i2s_hex"),
            "gamma_micro": r.get("gamma_micro"),
            "weights_permille": [w["weight_permille"]
                                 for w in r["weights"]],
        } for r in rows],
        "label": "probe_rows_only_no_trained_model_claim",
        "train": False,
        "overlay_present": False,
    }
    close = sha_tag126.close_256(prev_256, body)
    trit = trit256.close(trit_prev or prev_256, body)
    receipt = {
        "protocol": PROTOCOL,
        "rate": RATE,
        "bind": BIND,
        "flags": dict(FLAGS),
        "votes": votes,
        "votes_passed": sum(votes.values()),
        "note": note,
        "datasets": datasets,
        "schematic_names": schematics,
        "plane": target_plane,
        "anchor_count": len(norm),
        "accepted_count": len(accepted),
        "abstention_count": len(abstained),
        "seed": seed,
        "prev_256": prev_256,
        "close": close[:16],
        "close_256": close,
        "alias16": close[:16],
        "arc_key_16": sha_tag126.arc_key_16(body),
        "trit_prev": trit_prev or prev_256,
        "trit256_close": trit["digest"],
        "trit256_alias16": trit["alias16"],
        "trit256_form": trit["form"],
        "label": "dual-tag: sha256 of record, trit256 candidate",
    }
    return {
        "module": "plane_interp127",
        "plane": target_plane,
        "anchors": [{k: a[k] for k in (
            "index", "dataset", "schematic_name", "dataset_plane",
            "dataset_completeness", "anchor_eligible", "position",
            "label", "row_provenance")} for a in norm],
        "rows": rows,
        "reconstruction": reconstruction,
        "container_hex": blob.hex(),
        "container_header": header,
        "container_score": container_score,
        "listing": entries,
        "listing_score": listing,
        "seal_body": body,
        "receipt": receipt,
        "close": close[:16],
        "close_256": close,
        "trit256_close": trit["digest"],
    }


def verify_run(result):
    """Recompute every seal surface; True iff all verify.

    Tamper-evident: body, receipt counts, listing, container, row
    packing, plane routing, and Flagstaff votes are all recomputed
    or cross-checked. Any mismatch or malformed field is False,
    never repaired.
    """
    try:
        body = result["seal_body"]
        receipt = result["receipt"]
        prev_256 = receipt["prev_256"]
        if sha_tag126.close_256(prev_256, body) != \
                receipt["close_256"]:
            return False
        if receipt["close"] != receipt["close_256"][:16]:
            return False
        if result["close_256"] != receipt["close_256"]:
            return False
        trit = trit256.close(receipt["trit_prev"], body)
        if trit["digest"] != receipt["trit256_close"]:
            return False
        if result["trit256_close"] != receipt["trit256_close"]:
            return False
        for field in ("datasets", "schematic_names", "plane",
                      "anchor_count", "accepted_count",
                      "abstention_count", "seed"):
            if receipt[field] != body[field]:
                return False
        blob = bytes.fromhex(result["container_hex"])
        note = receipt["note"]
        votes = flagstaff_votes(note, prev_256, blob)
        if votes != receipt["votes"] or not all(votes.values()):
            return False
        if votes != body["flagstaff_votes"]:
            return False
        cscore = score_container(blob, prev=prev_256)
        if cscore["sha256"] != body["container_sha256"]:
            return False
        if cscore["trit256_close"] != \
                body["container_trit256_close"]:
            return False
        if result["container_score"]["trit256_close"] != \
                cscore["trit256_close"]:
            return False
        entries = _listing_entries(result["rows"], blob,
                                   result["plane"])
        if entries != result["listing"]:
            return False
        listing = score_listing(entries, prev_256)
        if listing["trit256_listing_close"] != \
                body["listing_trit256_close"]:
            return False
        if result["listing_score"]["trit256_listing_close"] != \
                listing["trit256_listing_close"]:
            return False
        rows = result["rows"]
        if len(rows) != body["accepted_count"] + \
                body["abstention_count"]:
            return False
        for r, sealed in zip(rows, body["rows"]):
            if r["abstained"] != sealed["abstained"]:
                return False
            if r["plane"] != sealed["plane"]:
                return False
            if r["abstained"]:
                if r["plane"] is not None:
                    return False
            else:
                if r["plane"] != result["plane"]:
                    return False
                if pack_i2s_hex(r["trits"], "gaia") != r["i2s_hex"]:
                    return False
                if pack_i2s_hex(r["trits"], "ms") != \
                        r["i2s_hex_ms_export_only"]:
                    return False
                if sum(w["weight_permille"]
                       for w in r["weights"]) != 1000:
                    return False
        # Container payload must be exactly the accepted gaia rows.
        accepted = [r for r in rows if not r["abstained"]]
        trits = []
        for r in accepted:
            trits.extend(r["trits"])
        header = cscore["header"]
        if header["n"] != len(trits):
            return False
        (hlen,) = struct.unpack(">I", blob[4:8])
        payload = blob[8 + hlen:-32]
        if payload != (pack_trits(trits, "gaia") if trits else b""):
            return False
        if unpack_trits(payload, len(trits), "gaia") != trits:
            return False
        return True
    except Exception:
        return False


def plane_interp127_status():
    from .ecosystem import MODULE_MAP
    registry = dataset_registry()
    return {
        "module": "plane_interp127",
        "protocol": PROTOCOL,
        "rate": RATE,
        "bind": BIND,
        "flags": dict(FLAGS),
        "ecosystem_modules": len(MODULE_MAP),
        "stage": 127,
        "planes": list(PLANES),
        "datasets": [e["schematic_name"] for e in DATASETS],
        "trainable": registry["trainable"],
        "anchor_eligible": registry["anchor_eligible"],
        "registry_close": registry["alias16"],
        "registry_close_256": registry["close_256"],
        "registry_trit256_close": registry["trit256_close"],
        "rope": "rope_rotary121 float reference; Q15 integer path "
                "feeds digests",
        "container": "TPK1 tritpack-compiler shape, dual-tag scored",
        "label": "probe/fixture reconstruction only; no trained "
                 "model; train=false; overlay absent",
        "watts_measured": False,
    }


def inference(prev="0" * 16):
    """Deterministic fixture run as the module inference surface."""
    result = run_plane_interpolation(
        fixture_anchors(seed=127), "notes", seed=127)
    status = plane_interp127_status()
    return {**status,
            "fixture_close": result["close"],
            "fixture_close_256": result["close_256"],
            "fixture_trit256_close": result["trit256_close"],
            "fixture_accepted": result["receipt"]["accepted_count"],
            "fixture_abstained":
                result["receipt"]["abstention_count"],
            "reconstruction": result["reconstruction"],
            "verified": verify_run(result),
            "close": result["close"]}
