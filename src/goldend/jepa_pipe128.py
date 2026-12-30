# SPDX-License-Identifier: MIT
"""Stage128: JEPA as a protocol inference pipe (lambda 0.5 main).

Cloud directive 2026-12-30: the protocol JEPA shake-up of the
model protocol as an inference pipe; main JEPA lambda 0.5;
train remains false; open weights mount whenever supplied.

Pipe shape:
  context trit rows (dim64, junior_absmean/gamma)
    -> context encoder (mean latent over context window)
    -> latent predictor (pre-quantized TritLinear head,
       planned-action conditioning supported)
    -> predicted target latent
    -> cosine scoring vs actual target latent when supplied
    -> horizon abstention when agreement <= 0 (seqmodel121
       pattern: abstention reported, never forced).

Lambda 0.5 is CONFIGURATION identity, not a training run:
the SIGReg-shaped operating point jepa_gate121 judged NOMINAL
on 3/3 recorded seed sets (route score 13/13/13). The flip to
any default remains the operator's call, never silent. Prior
measured formation evidence is cited, not re-claimed: Land/Sea
JEPA held-out cos land 0.8145 / sea 0.8140, planned-action
dominant, SIGReg neutral at formation scale.

Open-weights interface is the overlay121 mount contract:
manifest + full sha256 per entry + host-supplied loader.
Weights states: absent / fixture / mounted / rejected (plus
mounted_unloaded when verified but no loader was supplied).
Absent reports "absent", never faked. Fixture weights are
seeded, labelled fixture, and exist for pipe verification
only. There is no training path and no acquisition path in
this module: flags stay false, a train attempt is rejected
fail-closed, and standing tests source-check the absence of
network/acquisition symbols. Open weights arrive whenever the
operator supplies them; the pipe is ready to mount, nothing
more.

Protocol surface: Flagstaff 6/6 receipt per inference run
(context count, horizon, abstentions, cos summary in integer
milli-units, weights state), dual-tag sha_tag126 close_256
of record + trit256 candidate, deterministic rerun exact,
tamper fails verify, no wall-clock in seals, no float in any
sealed body. Read-only status shape for MCP tiers; no write
tools. Runtime contract mirrors rope_ternary_embed128:
native candidates behind capability probe (safe FFI first,
absent = labelled skip, Python reference canonical until
parity exact). Stdlib only. Protocol goldend-osai-omega/1,
rate 0.05, loopback.
"""
from __future__ import annotations

import math
import random

from .core import PROTOCOL, RATE, BIND, FLAGS, flagstaff_votes, pack_i2s_hex
from .gamma_scale121 import gamma_of
from .jepa_gate121 import SEED_RECORDS, evaluate as gate_evaluate
from .overlay121 import declare_manifest, verify_mount
from .plane_interp127 import DIM
from .rope_ternary_embed128 import capability_probe
from .seqmodel121 import TritLinear
from . import sha_tag126
from . import trit256

GENESIS_256 = "0" * 64
LAMBDA_MILLI = 500
PRIOR_FORMATION = {
    "land_heldout_cos_milli": 815,   # 0.8145 prior measured
    "sea_heldout_cos_milli": 814,    # 0.8140 prior measured
    "planned_action": "dominant (prior measured, cited)",
    "sigreg_at_formation": "neutral (prior measured, cited)",
}
WEIGHTS_STATES = ("absent", "fixture", "mounted",
                  "mounted_unloaded", "rejected")

NAMES = {
    "module": "jepa_pipe128",
    "pipe": "context trit rows -> encoder -> latent predictor "
            "-> predicted target latent -> cos score / abstain",
    "lambda": "0.5 main configuration identity (jepa_gate121 "
              "NOMINAL 3/3); configuration, not a training run",
    "weights": "overlay121 mount contract; absent/fixture/"
               "mounted states; absent never faked",
    "close_256": "sha_tag126 chain identity, stored full 64-hex",
    "trit256": "candidate dual-tag, non-cryptographic, "
               "never default",
}

INVARIANTS = (
    "train=false hard; train attempt rejected fail-closed",
    "no acquisition path exists in this module (source-checked)",
    "weights absent reports absent; fixture labelled fixture",
    "lambda 0.5 is configuration identity; flip is operator call",
    "horizon abstention reported with reason, never forced",
    "no float in any sealed body; cos sealed as milli ints",
    "native capability probed via safe FFI before load; absent "
    "= labelled skip, canonical Python serves",
    "close_256 stored; alias16 display-only; no wall-clock",
    "deterministic rerun reproduces closes exactly; seed recorded",
)


def lambda_config():
    """Lambda 0.5 configuration identity + gate121 evidence."""
    verdicts = []
    for rec in SEED_RECORDS:
        ev = gate_evaluate(rec)
        verdicts.append({"seed_set": rec["seed_set"],
                         "verdict": ev["verdict"],
                         "route_score": ev["route_score"]})
    return {
        "lambda_milli": LAMBDA_MILLI,
        "role": "main_configuration_identity_not_a_training_run",
        "gate121_verdicts": verdicts,
        "nominal_count": sum(1 for v in verdicts
                             if v["verdict"] == "NOMINAL"),
        "default_flip": "operator_call_never_silent",
        "prior_formation": dict(PRIOR_FORMATION),
    }


def _validate_trit_row(row, what="row"):
    if not isinstance(row, (list, tuple)) or len(row) != DIM:
        raise ValueError(f"{what} must be a dim64 trit row")
    out = []
    for t in row:
        if isinstance(t, bool) or t not in (-1, 0, 1):
            raise ValueError(f"{what} non-trit rejected: {t!r}")
        out.append(int(t))
    return out


def _gate_score(a, b):
    return (11 * sum(x * y for x, y in zip(a, b))
            - 9 * sum(abs(x - y) for x, y in zip(a, b)))


def _cos_milli(a, b):
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return None
    return round(1000.0 * sum(x * y for x, y in zip(a, b))
                 / (na * nb))


# --- Weights state machine (overlay121 mount contract) -------------------

class WeightsMount:
    """absent -> fixture | mounted / mounted_unloaded / rejected.

    Mounting verifies every manifest entry's full sha256 under
    a local root (overlay121.verify_mount) and requires a
    host-supplied loader callable to become mounted; verified
    without a loader is mounted_unloaded and the pipe keeps
    reporting that state honestly. Nothing is acquired here.
    """

    def __init__(self, seed=128):
        self.seed = seed
        self.state = "absent"
        self.manifest = None
        self.checks = []
        self._head = None
        self._action_head = None

    # -- hard guards -------------------------------------------------
    def set_train(self, value):
        if value:
            raise ValueError(
                "train=true rejected fail-closed: train remains "
                "false; open weights mount, never train here")
        return False

    def configure(self, **kw):
        if kw.get("train"):
            raise ValueError(
                "train=true rejected fail-closed in configure()")
        return {"train": False, "accepted": sorted(kw)}

    # -- states ------------------------------------------------------
    def use_fixture(self):
        """Seeded fixture head, labelled fixture, pipe-check only."""
        rng = random.Random(self.seed)
        w = [[rng.uniform(-1, 1) for _ in range(DIM)]
             for _ in range(DIM)]
        wa = [[rng.uniform(-0.5, 0.5) for _ in range(DIM)]
              for _ in range(DIM)]
        self._head = TritLinear(w)
        self._action_head = TritLinear(wa)
        self.state = "fixture"
        return self.status()

    def mount(self, entries, root, loader=None):
        """Verify manifest under root; loader(root, entries)
        must return (head_weights, action_weights) row lists.
        Bad hash / missing file / missing weights entry ->
        rejected. No loader -> mounted_unloaded."""
        manifest = declare_manifest(entries)  # raises on bad form
        self.manifest = manifest
        kinds = [e["kind"] for e in manifest["entries"]]
        if "weights" not in kinds:
            self.state = "rejected"
            self.checks = [{"kind": "weights", "present": False,
                            "sha_ok": False,
                            "reason": "no weights entry declared"}]
            return self.status()
        result = verify_mount(manifest, root)
        self.checks = result["checks"]
        if not result["verified"]:
            self.state = ("rejected" if result["state"] == "rejected"
                          else "absent")
            if self.state == "absent":
                self.checks = result["checks"]
            return self.status()
        if loader is None:
            self.state = "mounted_unloaded"
            return self.status()
        head_w, action_w = loader(root, manifest["entries"])
        self._head = TritLinear(head_w)
        self._action_head = TritLinear(action_w)
        self.state = "mounted"
        return self.status()

    def status(self):
        return {
            "weights_state": self.state,
            "seed": self.seed,
            "manifest_entries": (len(self.manifest["entries"])
                                 if self.manifest else 0),
            "checks": list(self.checks),
            "train": False,
            "label": ("absent: no open weights supplied; pipe "
                      "ready to mount, nothing faked"
                      if self.state == "absent" else
                      "fixture: seeded, pipe verification only"
                      if self.state == "fixture" else
                      "mounted open weights, hash-verified"
                      if self.state == "mounted" else
                      "verified on disk, no loader supplied"
                      if self.state == "mounted_unloaded" else
                      "rejected: manifest/hash verification failed"),
        }


# --- Pipe ------------------------------------------------------------------

class JepaPipe:
    """Context encoder + latent predictor, lambda 0.5 config."""

    def __init__(self, mount=None, seed=128):
        self.mount = mount if mount is not None else WeightsMount(seed)
        self.seed = seed

    def _encode(self, context_rows):
        rows = [_validate_trit_row(r, "context row")
                for r in context_rows]
        if not rows:
            raise ValueError("context needs at least one row")
        latent = [sum(r[i] for r in rows) / len(rows)
                  for i in range(DIM)]
        mean_trits = [round(v) for v in latent]
        agreement = None
        if len(rows) >= 2:
            scores = [_gate_score(mean_trits, r) for r in rows]
            agreement = sum(scores) / len(scores)
        return rows, latent, mean_trits, agreement

    def predict(self, context_rows, action_row=None):
        """One latent prediction step. Abstains below horizon."""
        rows, latent, mean_trits, agreement = self._encode(context_rows)
        base = {"context_count": len(rows),
                "weights_state": self.mount.state,
                "lambda_milli": LAMBDA_MILLI,
                "agreement_milli": (None if agreement is None
                                    else round(agreement * 1000))}
        if self.mount.state not in ("fixture", "mounted"):
            return {**base, "abstained": True,
                    "reason": f"weights_{self.mount.state}",
                    "pred_latent": None, "pred_trits": None}
        if agreement is not None and agreement <= 0:
            return {**base, "abstained": True,
                    "reason": "context_below_horizon_gate",
                    "pred_latent": None, "pred_trits": None}
        pred = self.mount._head.forward(latent)
        if action_row is not None:
            act = _validate_trit_row(action_row, "action row")
            delta = self.mount._action_head.forward(
                [float(v) for v in act])
            pred = [p + d for p, d in zip(pred, delta)]
        # Horizon rule is the seqmodel121 context-agreement
        # gate above; prediction agreement is diagnostic only.
        g = gamma_of(pred)
        agree_pred = _gate_score(g["trits"], mean_trits)
        return {**base, "abstained": False, "reason": None,
                "pred_agreement": agree_pred,
                "pred_latent": pred, "pred_trits": g["trits"],
                "action_conditioned": action_row is not None}

    def run_sequence(self, context_rows, target_rows,
                     action_rows=None):
        """Predict each target from context + prior actuals
        (teacher-forced context, labelled). Scores cos vs
        actual latent and vs persistence baseline."""
        context = [_validate_trit_row(r, "context row")
                   for r in context_rows]
        targets = [_validate_trit_row(r, "target row")
                   for r in target_rows]
        if not targets:
            raise ValueError("run needs at least one target")
        steps = []
        window = list(context)
        for i, target in enumerate(targets):
            action = None
            if action_rows is not None and i < len(action_rows):
                action = action_rows[i]
            step = self.predict(window, action_row=action)
            actual_latent = [float(v) for v in target]
            persist_latent = [float(v) for v in window[-1]]
            cos_pred = (None if step["abstained"] else
                        _cos_milli(step["pred_latent"],
                                   actual_latent))
            cos_persist = _cos_milli(persist_latent, actual_latent)
            steps.append({
                "step": i,
                "abstained": step["abstained"],
                "reason": step["reason"],
                "cos_pred_milli": cos_pred,
                "cos_persistence_milli": cos_persist,
                "pred_i2s_hex": (None if step["abstained"] else
                                 pack_i2s_hex(step["pred_trits"],
                                              "gaia")),
                "action_conditioned": bool(action is not None),
            })
            window.append(target)
        scored = [s for s in steps if s["cos_pred_milli"] is not None]
        persist = [s["cos_persistence_milli"] for s in steps
                   if s["cos_persistence_milli"] is not None]
        summary = {
            "context_count": len(context),
            "horizon": len(targets),
            "abstentions": sum(1 for s in steps if s["abstained"]),
            "scored_steps": len(scored),
            "cos_pred_mean_milli": (
                round(sum(s["cos_pred_milli"] for s in scored)
                      / len(scored)) if scored else None),
            "cos_persistence_mean_milli": (
                round(sum(persist) / len(persist)) if persist
                else None),
        }
        if summary["cos_pred_mean_milli"] is not None and \
                summary["cos_persistence_mean_milli"] is not None:
            summary["cos_delta_vs_persistence_milli"] = (
                summary["cos_pred_mean_milli"]
                - summary["cos_persistence_mean_milli"])
        else:
            summary["cos_delta_vs_persistence_milli"] = None
        return {"steps": steps, "summary": summary,
                "weights_state": self.mount.state,
                "lambda_milli": LAMBDA_MILLI,
                "context_mode": "teacher_forced_prior_actuals"}


def fixture_sequence(seed=128, context_len=6, horizon=6,
                     shape="land"):
    """Deterministic synthetic probe sequence, labelled fixture.

    Land shape: slow drift. Sea shape: faster oscillation.
    Neither is measured Land/Sea data; both exist to verify
    the pipe end to end."""
    if shape not in ("land", "sea"):
        raise ValueError("shape must be land or sea")
    rng = random.Random(seed + (0 if shape == "land" else 1000))
    row = [rng.choice((-1, 0, 1)) for _ in range(DIM)]
    rows = []
    flips = 2 if shape == "land" else 6
    for _ in range(context_len + horizon):
        rows.append(list(row))
        for _ in range(flips):
            row[rng.randrange(DIM)] = rng.choice((-1, 0, 1))
    actions = [[rng.choice((-1, 0, 1)) for _ in range(DIM)]
               for _ in range(horizon)]
    return {"shape": shape, "synthetic": True,
            "context": rows[:context_len],
            "targets": rows[context_len:],
            "actions": actions}


# --- Seal --------------------------------------------------------------------

def run_pipe(context_rows, target_rows, action_rows=None,
             mount=None, seed=128, prev_256=GENESIS_256,
             trit_prev=None, prefer_native=None):
    """Full pipe: probe -> predict/score -> Flagstaff seal."""
    pipe = JepaPipe(mount=mount, seed=seed)
    probes = capability_probe()
    native_label = "NOT_REQUESTED"
    if prefer_native is not None:
        probe = capability_probe((prefer_native,))[0]
        native_label = (probe["label"] if not probe["present"]
                        else "SKIPPED_NO_NATIVE_BINDING")
    result = pipe.run_sequence(context_rows, target_rows,
                               action_rows=action_rows)
    summary = result["summary"]
    note = (f"jepa_pipe128 lambda_milli={LAMBDA_MILLI} "
            f"weights={result['weights_state']} "
            f"context={summary['context_count']} "
            f"horizon={summary['horizon']} "
            f"abstentions={summary['abstentions']}")
    pack = pack_i2s_hex(
        _validate_trit_row(context_rows[0], "context row"),
        "gaia").encode("utf-8")
    votes = flagstaff_votes(note, prev_256, pack)
    if not all(votes.values()):
        raise ValueError(f"Flagstaff denied jepa_pipe128: {votes}")
    body = {
        "kind": "jepa_pipe128_run",
        "protocol": PROTOCOL,
        "rate_milli": round(RATE * 1000),
        "bind": BIND,
        "flags": {k: bool(v) for k, v in FLAGS.items()},
        "lambda_milli": LAMBDA_MILLI,
        "lambda_role": "main_configuration_identity",
        "weights_state": result["weights_state"],
        "context_count": summary["context_count"],
        "horizon": summary["horizon"],
        "abstentions": summary["abstentions"],
        "scored_steps": summary["scored_steps"],
        "cos_pred_mean_milli": summary["cos_pred_mean_milli"],
        "cos_persistence_mean_milli":
            summary["cos_persistence_mean_milli"],
        "cos_delta_vs_persistence_milli":
            summary["cos_delta_vs_persistence_milli"],
        "context_mode": result["context_mode"],
        "steps": result["steps"],
        "probes": [{"candidate": p["candidate"],
                    "present": p["present"], "label": p["label"],
                    "method": p["method"]} for p in probes],
        "served_by": "python_reference",
        "native_label": native_label,
        "flagstaff_votes": votes,
        "seed": seed,
        "label": "fixture_or_mounted_open_weights_no_training",
        "train": False,
        "candidate_default": False,
    }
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
    return {"module": "jepa_pipe128", "run": result,
            "probes": probes, "seal_body": body,
            "receipt": receipt, "close": close[:16],
            "close_256": close, "trit256_close": trit["digest"]}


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
        # v5 checks pack bytes type only; votes are invariant
        # to pack content, recompute with the proof vector.
        votes = flagstaff_votes(receipt["note"], prev_256,
                                _proof_pack())
        if votes != receipt["votes"] or not all(votes.values()):
            return False
        if votes != body["flagstaff_votes"]:
            return False
        if body["abstentions"] != result["run"]["summary"]["abstentions"]:
            return False
        if body["weights_state"] != result["run"]["weights_state"]:
            return False
        if body["lambda_milli"] != LAMBDA_MILLI:
            return False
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


def _proof_pack():
    return pack_i2s_hex([0, 1, -1, 0] + [0] * (DIM - 4),
                        "gaia").encode("utf-8")


def mcp_tools():
    """Read-only MCP tier shape; no write tools, ever."""
    return [
        {"name": "jepa_pipe_status", "write": False,
         "desc": "lambda config + weights state + probes"},
        {"name": "jepa_pipe_verify", "write": False,
         "desc": "re-verify a sealed pipe run receipt"},
    ]


def jepa_pipe128_status(mount=None):
    from .ecosystem import MODULE_MAP
    m = mount if mount is not None else WeightsMount()
    return {
        "module": "jepa_pipe128",
        "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
        "flags": dict(FLAGS),
        "ecosystem_modules": len(MODULE_MAP),
        "stage": 128,
        "lambda": lambda_config(),
        "weights": m.status(),
        "probes": capability_probe(),
        "mcp_tools": mcp_tools(),
        "mcp_write_tools": [],
        "label": "JEPA inference pipe, lambda 0.5 config; "
                 "train=false; open weights mount when "
                 "supplied; candidate not a default",
        "watts_measured": False,
    }


def bench_fixture(seed=128):
    """Pipe verification on synthetic land/sea-shaped probes.

    Fixture weights, fixture sequences: predicted-vs-actual
    cos vs persistence, delta either sign, abstention rate.
    No trained-model claim."""
    out = {}
    for shape in ("land", "sea"):
        seq = fixture_sequence(seed=seed, shape=shape)
        mount = WeightsMount(seed=seed)
        mount.use_fixture()
        result = run_pipe(seq["context"], seq["targets"],
                          action_rows=seq["actions"],
                          mount=mount, seed=seed)
        s = result["run"]["summary"]
        out[shape] = {
            "synthetic": True, "weights_state": "fixture",
            "summary": s,
            "abstention_rate_milli": round(
                1000 * s["abstentions"] / s["horizon"]),
            "close": result["close"],
            "verified": verify_run(result),
        }
    return out


def inference(prev="0" * 16):
    """Deterministic fixture run as the module surface."""
    seq = fixture_sequence(seed=128, shape="land")
    mount = WeightsMount(seed=128)
    mount.use_fixture()
    result = run_pipe(seq["context"], seq["targets"],
                      action_rows=seq["actions"],
                      mount=mount, seed=128)
    status = jepa_pipe128_status(mount=mount)
    return {**status,
            "fixture_close": result["close"],
            "fixture_close_256": result["close_256"],
            "fixture_trit256_close": result["trit256_close"],
            "fixture_summary": result["run"]["summary"],
            "verified": verify_run(result),
            "close": result["close"]}
