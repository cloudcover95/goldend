# SPDX-License-Identifier: MIT
"""Stage128: RoPE (rotary) ternary embedding inference projection.

Cloud directive 2026-12-30: redesign for RoPE rotary ternary
embedding inference projection, under the crash-safe runtime rule
(probe capability through safe FFI before loading native code;
capability absent is a labelled skip, never a crash, never a
silent fallback to a different result).

Five surfaces, one pipe:

1. Embedding table. Dim64 trit rows quantized junior_absmean/gamma
   from float source rows (or ingested pre-quantized, e.g. corpus
   i2s_hex), gaia I2_S packed (proof vector [0,1,-1,0] -> 0x24;
   MS export labelled only, 0x49). The table registers under the
   plane_interp127 schematic dataset grammar
   (DS-<PLANE>-<CLASS>-<STATE>); corpus5445 is the anchor-eligible
   source. Synthetic rows are labelled at source; a table mixing
   synthetic and file-derived rows is rejected unless the caller
   passes allow_mixed=True, which is recorded in the seal -- never
   mixed silently.

2. RoPE rotary projection. A trit row is rotated at its sequence
   position on the Q15 fixed-point path (plane_interp127 integer
   CORDIC angle table; rope_rotary121 stays the float reference
   home) and gamma-requantized back to a trit row. No float feeds
   a digest: rotation is integer, requantize thresholds are
   compared in integer milli-units, sealed bodies carry integers
   and strings only (source- and value-checked by standing tests).
   Relative-position property: the integer Q15 score
   <R_m q, R_n k> depends only on m-n up to a bounded Q15 error
   (analytic bound in relative_score_bound, measured in bench).

3. Inference projection. A query trit row, RoPE-positioned at m,
   is scored against the positioned table two-stage (memsys
   pattern): stage1 protocol gate key 11*dot-9*ham_l1 >= -320,
   stage2 signed-ternary Tanimoto rerank (parity_tanimoto120
   exact Fraction). Deterministic tie-break (-tanimoto, -key,
   row_id). Horizon abstention: zero-energy query, no stage1
   pass, or best Tanimoto agreement <= 0 -> abstained, reported
   with reason, never forced to a nearest row.

4. Runtime execution contract. Any native kernel path (C11 /
   NEON / Metal-MLX candidate) sits behind capability_probe():
   capability is proven through safe FFI / filesystem / platform
   checks BEFORE any native library load; importing a crash-prone
   native module to test for it is forbidden here (the Seatbelt
   mlx.core SIGABRT class). Capability absent -> labelled skip in
   the receipt (SKIPPED_*), canonical Python reference serves,
   result identical by construction. A native path may serve only
   after parity_exact() proves bit-exact agreement with the
   Python reference on probe rows; parity failure is a labelled
   refusal, never a silent different result.

5. Seal. Flagstaff 6-vote receipt, dual-tag sha_tag126 close_256
   of record + trit256 candidate, deterministic rerun exact,
   tamper fails verify_run, no wall-clock in seals.

Evidence labels, honest: bench quality is same-domain@5 on a
corpus5445 probe subset, RoPE-positioned vs position-blind,
delta reported either sign. No trained-model claim; train=false
stands; the JuniorLLM overlay is absent and never invented;
candidate not wired as default anywhere. Stdlib only. Protocol
goldend-osai-omega/1, rate 0.05, loopback; flags mint/socket/
fetch/model_pull/ue5_launch/ml_kem/train all false.
"""
from __future__ import annotations

import ctypes.util
import os
import platform
import random
import struct
import sys
from fractions import Fraction

from .core import (PROTOCOL, RATE, BIND, FLAGS, flagstaff_votes,
                   pack_i2s_hex, unpack_trits)
from .gamma_scale121 import gamma_of
from .parity_tanimoto120 import tanimoto
from .plane_interp127 import (DIM, PLANES, get_dataset,
                              rope_rotate_q15_int)
from . import sha_tag126
from . import trit256

GENESIS_256 = "0" * 64
GATE_KEY = -320
Q15_ONE = 32768
# Per-entry Q15 rotation error bound in Q15 units (cos/sin table
# rounding + CORDIC residual, two terms per entry). Measured max
# deviation is reported by the bench; tests assert inside bound.
Q15_ENTRY_ERR = 3

NAMES = {
    "module": "rope_ternary_embed128",
    "table": "dim64 trit embedding table, schematic-registered, "
             "synthetic labelled at source",
    "projection": "Q15 RoPE rotation at sequence position + gamma "
                  "requantize back to trits",
    "inference": "two-stage gate-320 -> Tanimoto rerank, horizon "
                 "abstention, deterministic tie-break",
    "runtime_contract": "capability probe via safe FFI before any "
                        "native load; absent = labelled skip; "
                        "native serves only on parity exact",
    "close_256": "sha_tag126 chain identity, stored full 64-hex",
    "trit256": "candidate dual-tag, 82-hex gaia packed, "
               "non-cryptographic, never default",
}

INVARIANTS = (
    "synthetic rows labelled at source; mixed tables rejected "
    "unless allow_mixed recorded in seal",
    "no float in any sealed body; Q15 integer rotation only",
    "abstention reported with reason, never forced to nearest row",
    "gaia I2_S internal; MS packing labelled export only",
    "native capability probed via safe FFI before load; absent = "
    "labelled skip, canonical Python serves",
    "native path serves only after parity exact vs Python reference",
    "close_256 stored; alias16 display-only; no wall-clock in seals",
    "deterministic rerun reproduces closes exactly; seed recorded",
    "train=false; overlay absent; candidate not a default",
)


# --- 1. Embedding table --------------------------------------------------

def _validate_trit_row(row, what="row"):
    if not isinstance(row, (list, tuple)) or len(row) != DIM:
        raise ValueError(f"{what} must be a dim64 trit row")
    out = []
    for t in row:
        if isinstance(t, bool) or t not in (-1, 0, 1):
            raise ValueError(f"{what} non-trit rejected: {t!r}")
        out.append(int(t))
    return out


def quantize_row(values):
    """Float source row -> (trits, gamma_micro) via gamma quant."""
    vals = [float(v) for v in values]
    if len(vals) != DIM:
        raise ValueError("source row must be dim64")
    g = gamma_of(vals)
    return g["trits"], round(g["gamma"] * 1000000)


def build_table(rows, dataset="corpus5445", allow_mixed=False):
    """Build a schematic-registered ternary embedding table.

    Each row: {row_id, position, label, synthetic, and one of
    values (float dim64) / trits / i2s_hex}. Synthetic rows must
    declare synthetic=True; mixing synthetic with file-derived
    rows raises unless allow_mixed=True.
    """
    entry = get_dataset(dataset)
    if not rows:
        raise ValueError("embedding table needs at least one row")
    seen = set()
    built = []
    for r in rows:
        if not isinstance(r, dict):
            raise ValueError("table row must be a dict")
        row_id = r.get("row_id")
        if not isinstance(row_id, str) or not row_id:
            raise ValueError("row_id must be a non-empty string")
        if row_id in seen:
            raise ValueError(f"duplicate row_id {row_id!r}")
        seen.add(row_id)
        pos = r.get("position")
        if isinstance(pos, bool) or not isinstance(pos, int) or pos < 0:
            raise ValueError("row position must be a non-negative int")
        synthetic = r.get("synthetic")
        if not isinstance(synthetic, bool):
            raise ValueError(
                "row synthetic flag must be declared bool; "
                "provenance is never assumed")
        if "values" in r:
            trits, gamma_micro = quantize_row(r["values"])
            source = "float_gamma_quant"
        elif "trits" in r:
            trits = _validate_trit_row(r["trits"], "table row")
            gamma_micro = None
            source = "prequantized_trits"
        elif "i2s_hex" in r:
            raw = bytes.fromhex(r["i2s_hex"])
            trits = unpack_trits(raw, DIM, "gaia")
            if pack_i2s_hex(trits, "gaia") != r["i2s_hex"]:
                raise ValueError(
                    f"row {row_id} i2s_hex does not round-trip gaia")
            gamma_micro = None
            source = "prequantized_i2s_gaia"
        else:
            raise ValueError(
                f"row {row_id} needs values, trits, or i2s_hex")
        built.append({
            "row_id": row_id,
            "position": pos,
            "label": r.get("label"),
            "synthetic": synthetic,
            "source": source,
            "gamma_micro": gamma_micro,
            "trits": trits,
            "i2s_hex": pack_i2s_hex(trits, "gaia"),
            "i2s_hex_ms_export_only": pack_i2s_hex(trits, "ms"),
            "energy": sum(1 for t in trits if t),
        })
    n_synth = sum(1 for r in built if r["synthetic"])
    if 0 < n_synth < len(built) and not allow_mixed:
        raise ValueError(
            "table mixes synthetic and file-derived rows; pass "
            "allow_mixed=True to record the mix in the seal")
    return {
        "dataset": entry["name"],
        "schematic_name": entry["schematic_name"],
        "plane": entry["plane"],
        "anchor_eligible": entry["anchor_eligible"],
        "rows": built,
        "row_count": len(built),
        "synthetic_count": n_synth,
        "allow_mixed": bool(allow_mixed),
    }


def fixture_table(seed=128, count=24, dataset="corpus5445",
                  spacing=4):
    """Seeded synthetic fixture table, labelled at source.

    Rows cluster around per-label base patterns so retrieval has
    structure to measure; they are NOT rows of the named dataset.
    """
    rng = random.Random(seed)
    labels = ("alpha", "beta", "gamma")
    bases = {lab: [rng.choice((-1, 0, 1)) for _ in range(DIM)]
             for lab in labels}
    rows = []
    for i in range(count):
        lab = labels[i % len(labels)]
        row = list(bases[lab])
        for _ in range(5):
            row[rng.randrange(DIM)] = rng.choice((-1, 0, 1))
        rows.append({"row_id": f"fixture-{i:03d}",
                     "position": i * spacing, "label": lab,
                     "synthetic": True, "trits": row})
    return build_table(rows, dataset=dataset)


# --- 2. RoPE rotary projection -------------------------------------------

def project_row(trits, pos):
    """RoPE-rotate a trit row at `pos` (Q15), gamma-requantize.

    Returns (projected_trits, drift_ham_l1). Integer rotation;
    requantize compares Q15 magnitudes against the gamma
    threshold in integer units: gamma over |rotated|/32768 with
    winsor cap, thresh = gamma/2 -- computed on integers scaled
    by 32768 so no float enters the result.
    """
    row = _validate_trit_row(trits, "project row")
    if isinstance(pos, bool) or not isinstance(pos, int) or pos < 0:
        raise ValueError("position must be a non-negative int")
    if pos == 0:
        return list(row), 0
    rot = rope_rotate_q15_int(row, pos)  # Q15-scaled ints
    mags = sorted(abs(v) for v in rot)
    cap = mags[int((DIM - 1) * 0.95)]
    capped_sum = sum(min(m, cap) for m in mags)
    # thresh_q15 = 0.5 * (capped_sum/DIM); compare 2*DIM*|v| vs sum
    out = []
    for v in rot:
        clipped = max(-cap, min(cap, v))
        if 2 * DIM * clipped > capped_sum:
            out.append(1)
        elif 2 * DIM * clipped < -capped_sum:
            out.append(-1)
        else:
            out.append(0)
    drift = sum(abs(a - b) for a, b in zip(out, row))
    return out, drift


def score_q15(q, m, k, n):
    """Integer <R_m q, R_n k> on Q15-rotated rows (exact ints)."""
    rq = rope_rotate_q15_int(_validate_trit_row(q, "query"), m)
    rk = rope_rotate_q15_int(_validate_trit_row(k, "key"), n)
    return sum(a * b for a, b in zip(rq, rk))


def relative_score_bound(q, k):
    """Analytic bound on |score_q15(q,m+s,k,n+s)-score_q15(q,m,k,n)|.

    Each rotated entry carries <= Q15_ENTRY_ERR units of table/
    CORDIC error; the dot deviation is bounded by the sum of
    per-entry products of magnitude and error. Depends on row
    energies only, not on absolute positions.
    """
    eq = sum(1 for t in q if t)
    ek = sum(1 for t in k if t)
    # |rotated entry| <= sqrt(2)*Q15_ONE for trit pairs; use 2*Q15
    # as a safe integer envelope.
    per = 2 * Q15_ONE * Q15_ENTRY_ERR + Q15_ENTRY_ERR ** 2
    return DIM * per * 2 + (eq + ek) * per


def q15_rotation_error(trits, positions):
    """Max |Q15 - float rope_rotary121| rotation error, measured.

    Float reference is parity evidence only, never seal input.
    """
    from .plane_interp127 import q15_parity
    return q15_parity([float(t) for t in trits], positions)


# --- 3. Inference projection ----------------------------------------------

def _gate_key(q, r):
    return (11 * sum(x * y for x, y in zip(q, r))
            - 9 * sum(abs(x - y) for x, y in zip(q, r)))


def project_table(table):
    """Position every table row; returns rows with projected trits."""
    out = []
    for r in table["rows"]:
        proj, drift = project_row(r["trits"], r["position"])
        out.append({**r, "projected": proj, "drift_ham_l1": drift,
                    "projected_i2s_hex": pack_i2s_hex(proj, "gaia")})
    return out


def infer(query_trits, query_pos, table, top_k=5,
          positioned=True, projected_rows=None):
    """Two-stage inference projection against the table.

    positioned=True RoPE-projects query and rows at their sequence
    positions; positioned=False is the position-blind baseline
    (all positions zero). projected_rows may carry a precomputed
    project_table(table) so repeated queries do not re-rotate the
    table. Horizon abstention is reported, never forced.
    Deterministic tie-break (-tanimoto, -key, row_id).
    """
    q = _validate_trit_row(query_trits, "query")
    if isinstance(query_pos, bool) or not isinstance(query_pos, int) \
            or query_pos < 0:
        raise ValueError("query position must be a non-negative int")
    if isinstance(top_k, bool) or not isinstance(top_k, int) \
            or top_k < 1:
        raise ValueError("top_k must be a positive int")
    base = {"query_position": query_pos, "positioned": positioned,
            "table_rows": table["row_count"], "top_k": top_k}
    if not any(q):
        return {**base, "abstained": True,
                "reason": "zero_query_energy", "stage1_passed": 0,
                "results": []}
    if positioned:
        q_proj, q_drift = project_row(q, query_pos)
        rows = (projected_rows if projected_rows is not None
                else project_table(table))
    else:
        q_proj, q_drift = list(q), 0
        rows = [{**r, "projected": list(r["trits"]),
                 "drift_ham_l1": 0} for r in table["rows"]]
    scored = []
    for r in rows:
        key = _gate_key(q_proj, r["projected"])
        if key >= GATE_KEY:
            scored.append((r, key, tanimoto(q_proj, r["projected"])))
    if not scored:
        return {**base, "abstained": True,
                "reason": "no_stage1_gate_pass",
                "stage1_passed": 0, "query_drift_ham_l1": q_drift,
                "results": []}
    scored.sort(key=lambda t: (-t[2], -t[1], t[0]["row_id"]))
    best = scored[0][2]
    if best <= 0:
        return {**base, "abstained": True,
                "reason": "horizon_agreement_nonpositive",
                "stage1_passed": len(scored),
                "best_tanimoto_num": best.numerator,
                "best_tanimoto_den": best.denominator,
                "query_drift_ham_l1": q_drift, "results": []}
    results = [{
        "row_id": r["row_id"], "label": r["label"],
        "position": r["position"], "synthetic": r["synthetic"],
        "gate_key": key,
        "tanimoto_num": tan.numerator,
        "tanimoto_den": tan.denominator,
        "drift_ham_l1": r["drift_ham_l1"],
    } for r, key, tan in scored[:top_k]]
    return {**base, "abstained": False, "reason": None,
            "stage1_passed": len(scored),
            "query_drift_ham_l1": q_drift, "results": results}


# --- 4. Runtime execution contract -----------------------------------------
# Capability is probed through safe FFI / filesystem / platform
# checks BEFORE any native load. Importing a crash-prone native
# module (mlx.core under Seatbelt) to test for it is the crash
# class this contract exists to prevent; it never happens here.

NATIVE_CANDIDATES = ("c11_trit_kernel", "neon", "metal_mlx")


def _probe_c11():
    path = os.environ.get("GOLDEND_TRIT_KERNEL_LIB", "")
    if path and os.path.isfile(path):
        return {"candidate": "c11_trit_kernel", "present": True,
                "method": "env_path_isfile", "label": "PRESENT",
                "detail": "library file exists; not loaded by probe"}
    found = ctypes.util.find_library("goldend_trit_kernel")
    return {"candidate": "c11_trit_kernel",
            "present": bool(found),
            "method": "ctypes_util_find_library",
            "label": "PRESENT" if found else "SKIPPED_NO_C11_KERNEL",
            "detail": "find_library only; no load attempted"}


def _probe_neon():
    machine = platform.machine().lower()
    present = machine in ("arm64", "aarch64")
    return {"candidate": "neon", "present": present,
            "method": "platform_machine",
            "label": "PRESENT" if present else "SKIPPED_NO_NEON",
            "detail": f"machine={machine or 'unknown'}"}


def _probe_metal_mlx():
    if sys.platform != "darwin":
        return {"candidate": "metal_mlx", "present": False,
                "method": "platform_check",
                "label": "SKIPPED_NO_METAL_PLATFORM",
                "detail": f"platform={sys.platform}"}
    # darwin: safe FFI precheck -- ctypes-load the Metal framework
    # and call MTLCreateSystemDefaultDevice(); only a non-null
    # device pointer licenses any later mlx import, and that
    # import still happens child-isolated, never here.
    try:
        import ctypes
        metal = ctypes.CDLL(
            "/System/Library/Frameworks/Metal.framework/Metal")
        metal.MTLCreateSystemDefaultDevice.restype = ctypes.c_void_p
        device = metal.MTLCreateSystemDefaultDevice()
    except Exception as exc:  # probe failure is a labelled skip
        return {"candidate": "metal_mlx", "present": False,
                "method": "ctypes_mtl_create_system_default_device",
                "label": "SKIPPED_METAL_PROBE_FAILED",
                "detail": type(exc).__name__}
    return {"candidate": "metal_mlx", "present": bool(device),
            "method": "ctypes_mtl_create_system_default_device",
            "label": "PRESENT" if device else "SKIPPED_NO_METAL_DEVICE",
            "detail": "device pointer non-null" if device
                      else "device pointer null (sandbox-hidden)"}


_PROBES = {"c11_trit_kernel": _probe_c11, "neon": _probe_neon,
           "metal_mlx": _probe_metal_mlx}


def capability_probe(candidates=NATIVE_CANDIDATES):
    """Probe native candidates without loading any of them."""
    out = []
    for name in candidates:
        if name not in _PROBES:
            raise ValueError(f"unknown native candidate {name!r}")
        out.append(_PROBES[name]())
    return out


def parity_exact(native_fn, probe_rows):
    """True iff native_fn matches the Python reference bit-exactly.

    probe_rows: [(trits, pos), ...]. Any exception or mismatch is
    False -- a labelled refusal, never a silent different result.
    """
    try:
        for trits, pos in probe_rows:
            ref, _ = project_row(trits, pos)
            if list(native_fn(list(trits), pos)) != ref:
                return False
    except Exception:
        return False
    return True


def serve_projection(trits, pos, prefer_native=None,
                     native_fn=None):
    """Project one row under the runtime contract.

    Canonical Python reference serves unless a native candidate is
    present AND parity-exact. Absent/unproven native paths are
    labelled skips in the returned record; the result is always
    the canonical result or a parity-proven identical one.
    """
    ref, drift = project_row(trits, pos)
    record = {"served_by": "python_reference",
              "native_requested": prefer_native,
              "native_label": "NOT_REQUESTED",
              "projected": ref, "drift_ham_l1": drift}
    if prefer_native is None:
        return record
    probe = capability_probe((prefer_native,))[0]
    record["probe"] = probe
    if not probe["present"]:
        record["native_label"] = probe["label"]
        return record
    if native_fn is None:
        record["native_label"] = "SKIPPED_NO_NATIVE_BINDING"
        return record
    probes = [(trits, pos), ([0, 1, -1, 0] + [0] * 60, 1),
              ([1] * DIM, 7), ([-1, 0, 1, 0] * 16, 13)]
    if not parity_exact(native_fn, probes):
        record["native_label"] = "REFUSED_PARITY_NOT_EXACT"
        return record
    record["served_by"] = f"native:{prefer_native}"
    record["native_label"] = "PARITY_EXACT"
    record["projected"] = list(native_fn(list(trits), pos))
    return record


# --- 5. Seal ----------------------------------------------------------------

def run_projection(query_trits, query_pos, table, top_k=5,
                   prev_256=GENESIS_256, trit_prev=None, seed=None,
                   prefer_native=None):
    """Full pipe: probe -> infer -> Flagstaff dual-tag seal."""
    probes = capability_probe()
    served = serve_projection(query_trits, query_pos,
                              prefer_native=prefer_native)
    result = infer(query_trits, query_pos, table, top_k=top_k,
                   positioned=True)
    accepted = 0 if result["abstained"] else len(result["results"])
    note = (f"rope_ternary_embed128 dataset={table['dataset']} "
            f"rows={table['row_count']} qpos={query_pos} "
            f"abstained={result['abstained']} accepted={accepted}")
    pack = pack_i2s_hex(_validate_trit_row(query_trits, "query"),
                        "gaia").encode("utf-8")
    votes = flagstaff_votes(note, prev_256, pack)
    if not all(votes.values()):
        raise ValueError(f"Flagstaff denied rope_ternary_embed128: "
                         f"{votes}")
    body = {
        "kind": "rope_ternary_embed128_run",
        "protocol": PROTOCOL,
        "rate_milli": round(RATE * 1000),
        "bind": BIND,
        "flags": {k: bool(v) for k, v in FLAGS.items()},
        "dataset": table["dataset"],
        "schematic_name": table["schematic_name"],
        "plane": table["plane"],
        "table_rows": table["row_count"],
        "synthetic_count": table["synthetic_count"],
        "allow_mixed": table["allow_mixed"],
        "query_position": query_pos,
        "query_i2s_hex": pack.decode("utf-8"),
        "top_k": top_k,
        "abstained": result["abstained"],
        "abstain_reason": result["reason"],
        "stage1_passed": result["stage1_passed"],
        "query_drift_ham_l1": result.get("query_drift_ham_l1"),
        "results": result["results"],
        "probes": [{"candidate": p["candidate"],
                    "present": p["present"], "label": p["label"],
                    "method": p["method"]} for p in probes],
        "served_by": served["served_by"],
        "native_label": served["native_label"],
        "flagstaff_votes": votes,
        "seed": seed,
        "label": "probe_rows_only_no_trained_model_claim",
        "train": False,
        "overlay_present": False,
        "candidate_default": False,
    }
    close = sha_tag126.close_256(prev_256, body)
    trit = trit256.close(trit_prev or prev_256, body)
    receipt = {
        "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
        "flags": dict(FLAGS), "votes": votes,
        "votes_passed": sum(votes.values()), "note": note,
        "dataset": table["dataset"],
        "schematic_name": table["schematic_name"],
        "prev_256": prev_256, "close": close[:16],
        "close_256": close, "alias16": close[:16],
        "arc_key_16": sha_tag126.arc_key_16(body),
        "trit_prev": trit_prev or prev_256,
        "trit256_close": trit["digest"],
        "trit256_alias16": trit["alias16"],
        "trit256_form": trit["form"],
        "label": "dual-tag: sha256 of record, trit256 candidate",
    }
    return {"module": "rope_ternary_embed128", "inference": result,
            "probes": probes, "served": {k: served[k] for k in
                    ("served_by", "native_requested",
                     "native_label")},
            "seal_body": body, "receipt": receipt,
            "close": close[:16], "close_256": close,
            "trit256_close": trit["digest"]}


def verify_run(result):
    """Recompute every seal surface; True iff all verify."""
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
        pack = body["query_i2s_hex"].encode("utf-8")
        votes = flagstaff_votes(receipt["note"], prev_256, pack)
        if votes != receipt["votes"] or not all(votes.values()):
            return False
        if votes != body["flagstaff_votes"]:
            return False
        if body["abstained"] != result["inference"]["abstained"]:
            return False
        if body["results"] != result["inference"]["results"]:
            return False
        if body["stage1_passed"] != \
                result["inference"]["stage1_passed"]:
            return False
        # No float may enter a sealed body, at any depth.
        stack = [body]
        while stack:
            item = stack.pop()
            if isinstance(item, float):
                return False
            if isinstance(item, dict):
                stack.extend(item.values())
            elif isinstance(item, (list, tuple)):
                stack.extend(item)
        return True
    except Exception:
        return False


def rope_ternary_embed128_status():
    from .ecosystem import MODULE_MAP
    return {
        "module": "rope_ternary_embed128",
        "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
        "flags": dict(FLAGS),
        "ecosystem_modules": len(MODULE_MAP),
        "stage": 128,
        "planes": list(PLANES),
        "gate_key": GATE_KEY,
        "probes": capability_probe(),
        "label": "ternary embedding projection probe; no trained "
                 "model; train=false; overlay absent; candidate "
                 "not a default",
        "watts_measured": False,
    }


def inference(prev="0" * 16):
    """Deterministic fixture run as the module inference surface."""
    table = fixture_table(seed=128)
    query = table["rows"][0]["trits"]
    result = run_projection(query, 0, table, seed=128)
    status = rope_ternary_embed128_status()
    return {**status,
            "fixture_close": result["close"],
            "fixture_close_256": result["close_256"],
            "fixture_trit256_close": result["trit256_close"],
            "fixture_abstained": result["inference"]["abstained"],
            "fixture_stage1_passed":
                result["inference"]["stage1_passed"],
            "verified": verify_run(result),
            "close": result["close"]}
