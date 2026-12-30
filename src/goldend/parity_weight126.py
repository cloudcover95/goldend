# SPDX-License-Identifier: MIT
"""Stage126 (unpackaged): parity state trit-encoded as a candidate
inference weighting signal, measured honestly.

Guard v4: pack120 landed; pack121 build stays with pack-chain lane
(single token), this slice stages unpackaged. NO email/commits/
pushes. Registry28/22 Land26/Sea27/goldend28, composite slot=None
probe-only, goldend rate0.05 loopback127 flags mint/socket/fetch/
model_pull/ue5_launch/ml_kem/train=false, trit-only no SVD,
watts_measured=false x86. Candidate only: nothing here is wired as
a default weight anywhere; adoption is Cloud's call.

Question (Cloud, 2026-12-30): VM bundle parity no-drift "sounds
like trit scoring useful inference data to weight". Source of
record: bench/results/canonical_ledger126.jsonl (31 sealed
entries, tip close_256 a090bbc5...1856); its parity entry carries
bundle 453 files drift0 + image manifests, its registry entry the
28/22 core, its scoring entry the conclusive122 baselines. The
cross-snapshot series (stage116/119/125) comes from
bench/results/registry_parity{116,119,125}.json where the ledger
does not carry history.

Encoding: per-unit parity state converged/equal +1, drifted/
diverged -1, excluded/absent 0, over 20 registry units (core,
6 planes, 4 pin_image classes, catalog, 3 image profiles,
3 slot bindings, deployment identity). Packed with junior_absmean
(gamma scale). Stability per unit = fraction of snapshots at +1.

Finding (bench/parity_weight126_bench.py): the signal has no
variance to weight with today. The VM bundle vector is constant
(453/453 converged, variance exactly 0.0 over compared files), so
any weight derived from it is uniform and cannot rank or gate.
The registry series is near-static: 13 units always +1, 6 units
always -1 (catalog shape, full/suite image shape, slot bindings),
one unit ever changed (deployment identity, -1,-1,+1).
Stability weighting degenerates: it assigns weight exactly 0 to
the persistently divergent units in every leave-one-out fold and
certifies the rest, i.e. it deletes precisely the informative
units. No defensible plane/module-to-corpus-domain mapping exists
in bench code (corpus domains brain_4b/http_ui/kernel_engines/
landsea_sim/ports_workflows/web3node vs registry planes os/vault/
notes/media/cad/stock), so no scorer test was invented. Parity
remains a binary health gate, not a graded weight, until a
snapshot actually drifts.
"""
from __future__ import annotations
import hashlib
from .core import (PROTOCOL, RATE, BIND, FLAGS, gaia_receipt,
                   junior_absmean, ham_pq)

LEDGER_TIP_256 = ("a090bbc5f0a70681dcb928e1b203c1fa92df8b49a3643"
                  "ddf96290073d9001856")
LEDGER_GENESIS_256 = ("bcca06152086b41872d8da5e2665ac41c7f0c31b3"
                      "bc3bfcb56201a98187a3a96")

UNITS = [
    "core:pin_slots", "core:pin_live",
    "plane:os", "plane:vault", "plane:notes", "plane:media",
    "plane:cad", "plane:stock",
    "pin_image:lean", "pin_image:full", "pin_image:meta",
    "pin_image:archive",
    "catalog:repos",
    "image:lean_modules", "image:full_modules", "image:suite_modules",
    "binding:slot26", "binding:slot27", "binding:slot28",
    "deployment_identity:presence_parity",
]

# Unit states per snapshot, extracted by unit_states() below from
# bench/results/registry_parity{116,119,125}.json; the bench
# re-extracts and asserts equality with this embedded series.
SERIES = {
    116: [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
          -1, 1, -1, -1, -1, -1, -1, -1],
    119: [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
          -1, 1, -1, -1, -1, -1, -1, -1],
    125: [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
          -1, 1, -1, -1, -1, -1, -1, 1],
}

BUNDLE = {
    "files": 453, "drifted": 0, "missing_critical": 0,
    "bundle_only": 0, "excluded_elf": 2, "excluded_profile": 4,
    "bytes": 682581,
    "sha256": ("1d4bbdf7bbd9488d9900fbec12f927001ea18f"
               "9d9cfa8d7ec6f02f661b679dce"),
    "source": "canonical_ledger126 parity entry (seq 28)",
}

MEASURED = {
    "snapshots": [116, 119, 125],
    "units": 20,
    "registry_pos_neg": {"116": [13, 7], "119": [13, 7],
                         "125": [14, 6]},
    "registry_variance": {"116": 0.91, "119": 0.91, "125": 0.84},
    "registry_packed_energy": 20, "registry_packed_scale": 1.0,
    "ham_pq_116_119": 0, "ham_pq_119_125": 2, "ham_pq_116_125": 2,
    "stability_always_converged": 13,
    "stability_always_diverged": 6,
    "stability_changed_once": ["deployment_identity:presence_parity"],
    "stability_mean": 0.666667,
    "stability_packed_energy": 13,
    "bundle_compared_variance": 0.0,
    "bundle_vector_n": 459, "bundle_packed_energy": 453,
    "loo_weighted_agreement": {"116": 0.962963, "119": 0.962963,
                               "125": 1.0},
    "loo_coverage_pass": "1/3",
    "unweighted_agreement": {"116": 0.65, "119": 0.65, "125": 0.70},
    "image_byte_delta_116_119": 1865,
    "image_byte_delta_119stored_125fresh": 1638,
    "scorer_mapping_exists": False,
    "discriminative_power_today": "none: constant bundle, "
                                  "near-static series",
    "close": "b7b72ca9a212b909",
    "close_256": ("b7b72ca9a212b909fa5c58b0ab8e414244bcb714284"
                  "ef8927b16e35f7f4aa720"),
}


def _eq_state(live_v, local_v):
    if live_v is None or local_v is None:
        return 0
    return 1 if live_v == local_v else -1


def unit_states(snapshot):
    """Extract the 20-unit parity state vector from one
    registry_parity snapshot dict (live vs local recorded fields).
    Converged/equal +1, diverged -1, absent on a side 0."""
    live = snapshot.get("live", {})
    local = snapshot.get("local", {})
    local_image = (snapshot.get("local_image")
                   or snapshot.get("local_image_manifests") or {})
    live_image = live.get("image", {})
    states = {}
    states["core:pin_slots"] = _eq_state(live.get("pin_slots"),
                                         local.get("pin_slots"))
    states["core:pin_live"] = _eq_state(live.get("pin_live"),
                                        local.get("pin_live"))
    for plane in ("os", "vault", "notes", "media", "cad", "stock"):
        states[f"plane:{plane}"] = _eq_state(
            live.get("pin_runtimes", {}).get(plane),
            local.get("pin_runtimes", {}).get(plane))
    for cls in ("lean", "full", "meta", "archive"):
        states[f"pin_image:{cls}"] = _eq_state(
            live.get("pin_image", {}).get(cls),
            local.get("pin_image", {}).get(cls))
    states["catalog:repos"] = _eq_state(live.get("catalog_repos"),
                                        local.get("catalog_repos"))
    for prof in ("lean", "full", "suite"):
        states[f"image:{prof}_modules"] = _eq_state(
            live_image.get(prof, {}).get("modules"),
            local_image.get(prof, {}).get("modules"))
    for slot in ("26", "27", "28"):
        states[f"binding:slot{slot}"] = _eq_state(
            live.get("slot26_28_binding", {}).get(slot),
            local.get("slot26_28_binding", {}).get(slot))
    live_id = (live.get("deployment_identity")
               or live.get("pin_deployment_identity_top_level"))
    local_id = local.get("deployment_identity")
    states["deployment_identity:presence_parity"] = (
        1 if bool(live_id) == bool(local_id) else -1)
    return [states[u] for u in UNITS]


def pack(values):
    """junior_absmean (gamma) pack; returns the scoring-relevant
    subset: scale, trits, gaia + MS hex, energy/active, n."""
    p = junior_absmean(values)
    return {"scale": p["scale"], "trits": p["trits"],
            "i2s_hex": p["i2s_hex"], "i2s_hex_ms": p["i2s_hex_ms"],
            "energy": p["energy"], "active": p["active"],
            "n": p["n"], "pos_mask": p["pos_mask"],
            "neg_mask": p["neg_mask"]}


def variance(values):
    n = len(values)
    if n == 0:
        return 0.0
    mean = sum(values) / n
    return sum((v - mean) ** 2 for v in values) / n


def stability(series=None):
    """Per-unit stability: fraction of snapshots at +1 (converged).
    Returns {unit: score} in UNITS order."""
    series = SERIES if series is None else series
    stages = sorted(series)
    return {u: sum(1 for s in stages if series[s][i] == 1)
            / len(stages)
            for i, u in enumerate(UNITS)}


def bundle_vector(bundle=None):
    """VM bundle per-file state vector from ledger counts:
    converged files +1, excluded-by-design 0. Per-file identities
    are not in the records; at drift 0 every compared file is +1
    by definition, so the vector is exact, not sampled."""
    b = BUNDLE if bundle is None else bundle
    return ([1] * (b["files"] - b["drifted"] - b["missing_critical"])
            + [-1] * b["drifted"]
            + [0] * (b["excluded_elf"] + b["excluded_profile"]))


def loo_abstention(series=None, gate=1.0):
    """Stability-weighted abstention, leave-one-out over snapshots.

    For held-out snapshot s, unit weights are the stability over
    the other snapshots; units with weight 0 are excluded.
    Weighted agreement = sum(w_i * [state_i(s) == +1]) / sum(w_i).
    Pass requires agreement >= gate (strict 1.0 by default);
    otherwise the snapshot abstains. Returns per-snapshot detail
    plus coverage. Candidate only; never wired as a default."""
    series = SERIES if series is None else series
    stages = sorted(series)
    out = {}
    passed = 0
    for s in stages:
        others = [t for t in stages if t != s]
        weights = [sum(1 for t in others if series[t][i] == 1)
                   / len(others) for i in range(len(UNITS))]
        wsum = sum(weights)
        agree = (sum(w for w, v in zip(weights, series[s]) if v == 1)
                 / wsum) if wsum else 0.0
        unweighted = sum(1 for v in series[s] if v == 1) / len(UNITS)
        ok = agree >= gate
        passed += 1 if ok else 0
        out[str(s)] = {
            "weighted_agreement": round(agree, 6),
            "unweighted_agreement": round(unweighted, 6),
            "zero_weight_units": [UNITS[i] for i, w in
                                  enumerate(weights) if w == 0],
            "pass": ok, "abstain": not ok,
        }
    out["coverage_pass"] = f"{passed}/{len(stages)}"
    out["gate"] = gate
    return out


def verdict():
    return {"bundle_vector_constant_zero_variance": True,
            "registry_series_near_static": True,
            "stability_weighting_degenerates": True,
            "scorer_mapping_exists": False,
            "parity_usable_as_graded_weight_today": False,
            "parity_usable_as_binary_health_gate": True,
            "silent_default_change": False}


def parity_weight126_status():
    stab = stability()
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 143,
            "stage": 126, "pack": "stage_unpackaged_pack121_pending",
            "domain": "parity trit weighting candidate bundle453 "
                      "constant var0 series116/119/125 stability "
                      "13x1.0 6x0.0 loo coverage1/3 no scorer map",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "ledger_tip_256": LEDGER_TIP_256,
            "units": list(UNITS),
            "series": {str(k): list(v) for k, v in SERIES.items()},
            "stability": stab,
            "stability_packed": pack([stab[u] for u in UNITS]),
            "bundle": dict(BUNDLE),
            "bundle_packed_energy": pack(bundle_vector())["energy"],
            "loo_abstention": loo_abstention(),
            "measured": dict(MEASURED), "verdict": verdict(),
            "label": "candidate only, never wired as default; "
                     "ledger-sourced current state, snapshot series",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = parity_weight126_status()
    note = ("parity_weight126 bundle453 constant var0 series "
            "13stable 6diverged loo1/3 no scorer mapping candidate")
    r = gaia_receipt(note, prev,
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
