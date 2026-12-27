# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Black-box deterministic verifiers, Web3Node 5-viewport math, and JuniorMCE envelope for `goldend`.

Execution layer: pure user-space (127.0.0.1 loopback only; no kernel hooks, no model downloads).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from .agent_swarm_bus import DurableTritBus, EqualSwarmRouter, verify_t67_header_only_kinship
from .forward_infer import run_forward_inference_pipeline
from .protocol import (
    BIND_HOST,
    FLAGS,
    GENESIS_CLOSE,
    PROTOCOL_ID,
    RATE,
    ReceiptChain,
    assert_loopback_host,
    canonical_close,
    evaluate_flagstaff_votes,
    seal_triple_hash,
)
from .trit_pack import (
    ham_pq,
    text_to_field_vector,
    translate_i2s_rails,
    winsor_p95_absmean_pack,
)

EXECUTION_LAYER = "user-space"
VIEWPORT_KEYS: Tuple[str, ...] = ("rotations", "state", "phase", "integrity", "match")
PHI = (1.0 + math.sqrt(5.0)) / 2.0
DIHEDRAL_ARC_DEG = round(math.degrees(math.acos(1.0 / math.sqrt(5.0))), 4)
FLOAT_EXCEPTION_SCOPE = "web3node_stellations_only"
PAPER_MAX_NOTIONAL_PCT = 0.05
JUNIOR_SVD = 0


def _canonical_digest(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def padic_distance(a: int, b: int, p: int = 3) -> float:
    """Exact p-adic ultrametric distance d_p(a, b) = p^(-v_p(a - b)) (p=3 matches ternary base)."""
    if p < 2:
        raise ValueError("p must be >= 2")
    diff = abs(int(a) - int(b))
    if diff == 0:
        return 0.0
    v = 0
    while diff % p == 0:
        diff //= p
        v += 1
    return round(float(p) ** (-v), 8)


def log_phi_spectral_windows(vec: Sequence[float]) -> Dict[str, float]:
    """Decompose field vector into 3 logarithmic-phi frequency windows (zero SVD)."""
    n = len(vec) or 1
    bands: Dict[str, float] = {}
    for band_name, freqs in (("low_band", (1, 2)), ("mid_band", (3, 5)), ("high_band", (8, 13))):
        energy = 0.0
        for k in freqs:
            re_acc = sum(float(vec[i]) * math.cos(2.0 * math.pi * k * i / n) for i in range(n))
            im_acc = sum(float(vec[i]) * math.sin(2.0 * math.pi * k * i / n) for i in range(n))
            energy += math.sqrt(re_acc * re_acc + im_acc * im_acc) / n
        bands[band_name] = round(energy / len(freqs), 6)
    return bands


def omega_tensor_fold_to_32(matrix_rows: Sequence[Sequence[float]]) -> List[float]:
    """Deterministic tensor fold projecting M x N matrix into n=32 fieldcore."""
    out = [0.0] * 32
    if not matrix_rows:
        return out
    count = 0
    for r_idx, row in enumerate(matrix_rows):
        for c_idx, val in enumerate(row):
            slot = (r_idx * 7 + c_idx) & 31
            sign = 1.0 if ((r_idx + c_idx) % 2 == 0) else -1.0
            out[slot] += float(val) * sign
            count += 1
    scale = max(1.0, math.sqrt(float(count) / 32.0))
    return [v / scale for v in out]


@dataclass(frozen=True)
class BlackBoxAuditResult:
    name: str
    deterministic: bool
    tamper_rejected: bool
    digest_a: str
    digest_b: str
    tampered_digest: str
    close: str
    flagstaff_all_pass: bool
    execution_layer: str = EXECUTION_LAYER

    def as_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "ok": self.deterministic and self.tamper_rejected and self.flagstaff_all_pass,
            "deterministic": self.deterministic,
            "tamper_rejected": self.tamper_rejected,
            "digest_a": self.digest_a,
            "digest_b": self.digest_b,
            "tampered_digest": self.tampered_digest,
            "close": self.close,
            "flagstaff_all_pass": self.flagstaff_all_pass,
            "execution_layer": self.execution_layer,
            "protocol": PROTOCOL_ID,
        }


def run_blackbox_probe(
    name: str,
    fn: Callable[[Any], Any],
    nominal_input: Any,
    tampered_input: Any,
    wire: str = "junior://osai/golden",
    job_kind: str = "infer",
) -> BlackBoxAuditResult:
    """Execute a pure black-box determinism + tamper-sensitivity audit."""
    out_a = fn(nominal_input)
    out_b = fn(nominal_input)
    out_t = fn(tampered_input)
    digest_a = _canonical_digest(out_a)
    digest_b = _canonical_digest(out_b)
    digest_t = _canonical_digest(out_t)
    deterministic = digest_a == digest_b
    tamper_rejected = digest_t != digest_a
    note = f"blackbox:{name} det={deterministic} tamper_veto={tamper_rejected} rate={RATE}"
    pack_hex = digest_a[:16]
    votes = evaluate_flagstaff_votes(note=note, prev=GENESIS_CLOSE, pack=pack_hex, wire=wire, job_kind=job_kind)
    close = canonical_close(GENESIS_CLOSE, pack_hex, note)
    return BlackBoxAuditResult(
        name=name,
        deterministic=deterministic,
        tamper_rejected=tamper_rejected,
        digest_a=digest_a,
        digest_b=digest_b,
        tampered_digest=digest_t,
        close=close,
        flagstaff_all_pass=all(votes.values()),
    )


def verify_blackbox_inference(prompt: str = "goldend osai touring sea", steps: int = 2) -> Dict[str, Any]:
    """Black-box audit of the BPE + BitNet b1.58 STE forward inference pipeline."""
    def _run(text: str) -> Dict[str, Any]:
        res = run_forward_inference_pipeline(prompt=text, max_new_tokens=6, ste_steps=steps)
        # Project deterministic numeric/hash fields (exclude wall-clock timings if present)
        det_keys = (
            "ok", "protocol", "rate", "bind_host", "flags", "parameter_count",
            "vocab_size", "ste_loss_before", "ste_loss_after", "ste_improved",
            "prompt_tokens", "generated_tokens", "decoded_preview", "i2s_hex", "votes_passed",
        )
        return {k: res.get(k) for k in det_keys}

    audit = run_blackbox_probe(
        name="goldend_forward_infer",
        fn=_run,
        nominal_input=prompt,
        tampered_input="bitnet swarm ternary trit protocol omega",
        wire="junior://osai/golden",
        job_kind="infer",
    )
    return audit.as_dict()


def verify_blackbox_bus(seed_text: str = "goldend swarm delta") -> Dict[str, Any]:
    """Black-box audit of I2_S rail translation + T67 header-only kinship filter."""
    def _run(text: str) -> Dict[str, Any]:
        vec = text_to_field_vector(text, dim=32)
        pk = winsor_p95_absmean_pack(vec, mode="gaia")
        ms_hex = translate_i2s_rails(pk["i2s_hex"], n_trits=len(pk["trits"]), src="gaia", dst="ms")
        back_hex = translate_i2s_rails(ms_hex, n_trits=len(pk["trits"]), src="ms", dst="gaia")
        hdr = hashlib.sha256(text.encode("utf-8")).hexdigest()
        t67 = verify_t67_header_only_kinship(hdr)
        return {
            "gaia_hex": pk["i2s_hex"],
            "ms_hex": ms_hex,
            "lossless_roundtrip": back_hex == pk["i2s_hex"],
            "t67_ok": bool(t67.get("ok", False)),
        }

    audit = run_blackbox_probe(
        name="goldend_bus_and_rails",
        fn=_run,
        nominal_input=seed_text,
        tampered_input=seed_text + " [tamper]",
        wire="junior://osai/golden",
        job_kind="swarm",
    )
    return audit.as_dict()


def compute_web3node_5viewports(
    signal_vec: Sequence[float],
    reference_vec: Optional[Sequence[float]] = None,
) -> Dict[str, Any]:
    """Web3Node 5-viewport I2_S inference math bridge aligned to goldend-osai-omega/1.

    Viewports: rotations | state | phase | integrity | match.
    Guards: JUNIOR_SVD=0, mint=False, paper_only=True, bind=127.0.0.1.
    """
    base = [float(x) for x in signal_vec] or [math.sin((i + 1) * PHI) for i in range(32)]
    while len(base) < 32:
        base.append(math.sin((len(base) + 1) * PHI))
    base = base[:32]
    ref = [float(x) for x in reference_vec] if reference_vec else [math.cos((i + 1) * PHI) for i in range(32)]
    while len(ref) < 32:
        ref.append(math.cos((len(ref) + 1) * PHI))
    ref = ref[:32]

    base_pk = winsor_p95_absmean_pack(base, mode="gaia")
    ref_pk = winsor_p95_absmean_pack(ref, mode="gaia")
    ham = ham_pq(base_pk, ref_pk)
    spectral = log_phi_spectral_windows(base)

    vp_inputs = {
        "rotations": [base[i] * math.cos((i + 1) * math.pi / 16.0) for i in range(32)],
        "state": base,
        "phase": [base[(i + 3) % 32] - base[i] * (1.0 / PHI) for i in range(32)],
        "integrity": [base[i] + ref[i] for i in range(32)],
        "match": [base[i] * ref[i] for i in range(32)],
    }
    viewports: Dict[str, Dict[str, Any]] = {}
    for key in VIEWPORT_KEYS:
        pk = winsor_p95_absmean_pack(vp_inputs[key], mode="gaia")
        ms_hex = translate_i2s_rails(pk["i2s_hex"], n_trits=len(pk["trits"]), src="gaia", dst="ms")
        viewports[key] = {
            "gaia_i2s_hex": pk["i2s_hex"],
            "ms_i2s_hex": ms_hex,
            "active_trits": sum(1 for t in pk["trits"] if t != 0),
            "scale": pk["scale"],
        }

    # Ultrametric p=3 distance between base and reference ternary integer fingerprints
    base_fp = sum((t + 1) * (3 ** (i % 6)) for i, t in enumerate(base_pk["trits"][:12]))
    ref_fp = sum((t + 1) * (3 ** (i % 6)) for i, t in enumerate(ref_pk["trits"][:12]))
    p3_dist = padic_distance(base_fp, ref_fp, p=3)

    payload = {
        "protocol": PROTOCOL_ID,
        "execution_layer": EXECUTION_LAYER,
        "svd_removed": JUNIOR_SVD == 0,
        "junior_svd": JUNIOR_SVD,
        "paper_only": True,
        "mint": False,
        "paper_max_notional_pct": PAPER_MAX_NOTIONAL_PCT,
        "dihedral_arc_deg": DIHEDRAL_ARC_DEG,
        "float_exception_scope": FLOAT_EXCEPTION_SCOPE,
        "ham_pq": ham,
        "padic_p3_distance": p3_dist,
        "log_phi_spectral_windows": spectral,
        "viewports": viewports,
    }
    seal = seal_triple_hash(payload)
    close = canonical_close(GENESIS_CLOSE, seal["sha256"][:16], f"web3node_5vp ham={ham} p3={p3_dist}")
    payload["seal"] = seal
    payload["close"] = close
    return payload


def evaluate_mce_envelope(
    bind_host: str = BIND_HOST,
    invariants: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Evaluate JuniorMCE (Mesh x Compute x Envelope) contract for `goldend`."""
    inv = {"protocol": PROTOCOL_ID, "rate": RATE, "bind": bind_host, **FLAGS}
    if invariants:
        inv.update(invariants)
    loopback_ok = True
    try:
        assert_loopback_host(str(inv.get("bind", "")))
    except ValueError:
        loopback_ok = False

    bb_bus = verify_blackbox_bus()
    vp = compute_web3node_5viewports(text_to_field_vector("goldend mce envelope", dim=32))

    note = f"mce_eval bind={inv.get('bind')} rate={inv.get('rate')} svd={JUNIOR_SVD} layer={EXECUTION_LAYER}"
    votes = evaluate_flagstaff_votes(
        note=note,
        prev=GENESIS_CLOSE,
        pack=vp["close"],
        wire="junior://osai/gaia.system",
        job_kind="audit",
        invariants=inv,
    )
    mesh_ok = all(votes.values()) and bool(vp["seal"]["sha256"])
    compute_ok = bool(bb_bus["ok"]) and JUNIOR_SVD == 0
    envelope_ok = loopback_ok and all(
        inv.get(k) is False for k in ("mint", "socket", "fetch", "layer_one", "model_pull", "ue5_launch", "ml_kem", "train")
    )
    overall_ok = mesh_ok and compute_ok and envelope_ok
    close = canonical_close(vp["close"], bb_bus["close"], f"mce ok={overall_ok}")
    return {
        "ok": overall_ok,
        "protocol": PROTOCOL_ID,
        "execution_layer": EXECUTION_LAYER,
        "rate": RATE,
        "bind": str(inv.get("bind")),
        "mesh": {"ok": mesh_ok, "flagstaff_votes": votes, "viewport_close": vp["close"]},
        "compute": {"ok": compute_ok, "blackbox_bus_ok": bb_bus["ok"], "junior_svd": JUNIOR_SVD},
        "envelope": {"ok": envelope_ok, "loopback_ok": loopback_ok, "flags": {k: inv.get(k) for k in FLAGS}},
        "close": close,
    }


def _selftest() -> int:
    bb_inf = verify_blackbox_inference(steps=1)
    bb_bus = verify_blackbox_bus()
    mce = evaluate_mce_envelope()
    ok = bool(bb_inf["ok"] and bb_bus["ok"] and mce["ok"])
    print(json.dumps({"ok": ok, "execution_layer": EXECUTION_LAYER, "blackbox_infer": bb_inf["close"], "blackbox_bus": bb_bus["close"], "mce_close": mce["close"]}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="goldend black-box, Web3Node 5-viewport & JuniorMCE verifier")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    sys.exit(_selftest() if args.selftest else 0)
