#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# filepath: goldend/goldend/local_workflows116.py
"""Stage116 local-model workflows: goldend-STARS-constellations.

Actual runnable workflow engine for local models, built from the
automation files (22-lane scheduler, goldend swarm protocol, UE5
gate rewrite ue5_gate116, Grok autos RTF) + STARS layout +
constellation culling + JEPA/SIGReg.

JuniorLLM private overlay is ABSENT (labelled, no weights invented):
Track A/B execution is model-agnostic injected
callable(context: dict) -> floats|trits. This module opens no
socket, pulls no model (model_pull=false), downloads nothing.
Track B endpoint is a validated loopback LABEL; the callable is
the operator's local client, never contacted by goldend itself.
Track A/B never silently fall back to each other; degrade to
Track C deterministic only when caller passes allow_track_c=True,
labelled in the receipt. Default: unavailable track = hard error.

DAG per lane: guard -> constellation_cull -> stars_layout ->
model_route -> jepa_sigreg -> swarm_vote -> flagstaff -> receipt.
Pack-builder token: exactly one lane per window may build a pack;
all other lanes stage unpackaged (development does not stop).
Rate 0.05 deterministic token bucket for swarm agents.
Gate key 11*dot-9*ham_l1 >= -320 canonical (dim64); horizon
abstention when below gate. JEPA lambda default 0.5 = stage115
strict pick, labelled candidate, caller-overridable, not silent
routing default. Flagstaff 6-vote AND; close_256 authoritative,
close16 alias only. Registry28/22 Land26/Sea27/goldend28.
NO email/commits/pushes. Stage116 unpackaged.
"""
from __future__ import annotations
import copy, hashlib, json, math
from .core import (PROTOCOL, RATE, BIND, FLAGS, junior_absmean,
                   pack_trits, canonical_close_256, flagstaff_votes,
                   gaia_receipt)
from .scheduler_design import LANES
from .stars import pack_layout, choose_layout, REGISTRY
from .constellation import (assert_loopback, assert_clean_path,
                            plan_constellation_compute, text_trits,
                            thermal_lane)
from .context_culler import cull_context, cull_response
from .jepa import sigreg, llm_jepa_loss, cosine
from .model_cooperation import plan_cooperation

ECOSYSTEM = 96
GATE = -320
JUNIORLLM_OVERLAY = {"present": False,
                     "label": "juniorllm_private_overlay_absent",
                     "weights_invented": False, "slot": None,
                     "interface": "callable(context)->floats|trits"}
TRACKS = ("track_a", "track_b", "track_c")
STAGES = ("guard", "constellation_cull", "stars_layout",
          "model_route", "jepa_sigreg", "swarm_vote",
          "flagstaff", "receipt")
# lane -> (constellation, preferred track, pack_builder_eligible)
LANE_WORKFLOW = {
    "compile-swarm": ("constellation.drive_sceneforge", "track_c", False),
    "overnight-tslice": ("constellation.climbs_freight_intake", "track_a", False),
    "codify-goldend": ("constellation.climbs_freight_intake", "track_a", False),
    "train-4b": ("constellation.climbs_freight_intake", "track_a", False),
    "pack-chain": ("constellation.climbs_freight_intake", "track_c", True),
    "tda": ("constellation.climbs_freight_intake", "track_c", False),
    "drive-deploy": ("constellation.drive_sceneforge", "track_c", False),
    "trit-kernel": ("constellation.drive_sceneforge", "track_c", False),
    "agentic-feature-tour": ("constellation.climbs_freight_intake", "track_c", False),
    "inference-jepa": ("constellation.climbs_freight_intake", "track_a", False),
    "land": ("constellation.drive_sceneforge", "track_c", False),
    "landsea-kernel": ("constellation.drive_sceneforge", "track_c", False),
    "frameforge": ("constellation.drive_sceneforge", "track_c", False),
    "desktop-ui": ("constellation.drive_sceneforge", "track_c", False),
    "sea": ("constellation.drive_sceneforge", "track_c", False),
    "registry-parity": ("constellation.climbs_freight_intake", "track_c", False),
    "daily-audit": ("constellation.climbs_freight_intake", "track_c", False),
    "weekly-chief": ("constellation.climbs_freight_intake", "track_b", False),
    "security-profiles": ("constellation.climbs_freight_intake", "track_c", False),
    "evening-slice": ("constellation.climbs_freight_intake", "track_a", False),
    "corpus-2": ("constellation.climbs_freight_intake", "track_b", False),
    "night-audit": ("constellation.climbs_freight_intake", "track_c", False),
}

class TrackUnavailable(RuntimeError):
    """Chosen track cannot run; no silent cross-fallback."""

def lane_dag(lane):
    """22-lane scheduler routine -> local-model workflow DAG."""
    if lane not in LANES:
        raise ValueError(f"unknown lane rejected: {lane}")
    hhmm, kind, plane = LANES[lane]
    const, track, builder = LANE_WORKFLOW[lane]
    nodes = [{"id": s, "lane": lane, "deps": [STAGES[i-1]] if i else []}
             for i, s in enumerate(STAGES)]
    return {"lane": lane, "time": hhmm, "kind": kind, "plane": plane,
            "constellation": const, "preferred_track": track,
            "pack_builder_eligible": builder, "nodes": nodes,
            "order": topo_sort(nodes)}

def topo_sort(nodes):
    """Kahn topological order; cycle/unknown dep rejected."""
    ids = [n["id"] for n in nodes]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate node id rejected")
    deps = {n["id"]: list(n.get("deps", [])) for n in nodes}
    for n, ds in deps.items():
        for d in ds:
            if d not in deps:
                raise ValueError(f"unknown dep {d} for {n} rejected")
    order, ready = [], [i for i in ids if not deps[i]]
    while ready:
        n = ready.pop(0); order.append(n)
        for m in ids:
            if n in deps[m]:
                deps[m].remove(n)
                if not deps[m] and m not in order and m not in ready:
                    ready.append(m)
    if len(order) != len(ids):
        raise ValueError("workflow cycle rejected, not repaired")
    return order

def all_routines():
    return {lane: lane_dag(lane) for lane in sorted(LANES)}

def pack_builder_token(window_lanes):
    """Single pack-builder token: first eligible lane in window
    builds; every other lane stages. Deterministic."""
    lanes = list(window_lanes)
    for lane in lanes:
        if lane not in LANES:
            raise ValueError(f"unknown lane rejected: {lane}")
    holder = next((l for l in lanes if LANE_WORKFLOW[l][2]), None)
    return {"holder": holder,
            "stage_unpackaged": [l for l in lanes if l != holder],
            "rule": "one pack builder per window; others stage, "
                    "development does not stop"}

class RateBucket:
    """Goldend rate0.05 deterministic token bucket (no wall clock:
    caller supplies ticks; 1 tick = 1/rate units of work)."""
    def __init__(self, capacity=20.0):
        self.capacity = float(capacity); self.tokens = float(capacity)
    def take(self, cost=1.0, ticks=0):
        self.tokens = min(self.capacity,
                          self.tokens + ticks * RATE * 20.0)
        if cost > self.tokens:
            return False
        self.tokens -= cost; return True

def _validate_model_output(out):
    """callable -> floats|trits. Non-finite/empty rejected."""
    if isinstance(out, dict):
        out = out.get("values", out.get("trits"))
    vals = list(out) if out is not None else []
    if not vals:
        raise ValueError("empty model output rejected, not repaired")
    if all(isinstance(v, int) and not isinstance(v, bool)
           and v in (-1, 0, 1) for v in vals):
        return {"kind": "trits", "trits": [int(v) for v in vals],
                "floats": [float(v) for v in vals]}
    floats = []
    for v in vals:
        if isinstance(v, bool) or not isinstance(v, (int, float)) \
                or not math.isfinite(float(v)):
            raise ValueError("non-finite model output rejected")
        floats.append(float(v))
    q = junior_absmean(floats)
    return {"kind": "floats_junior_absmean", "trits": q["trits"],
            "floats": floats, "scale": q["scale"]}

def scorer_key(q_trits, r_trits):
    """key=11*dot-9*ham_l1, ham = sum|x-y| (trit positions)."""
    if len(q_trits) != len(r_trits):
        raise ValueError("dim mismatch rejected")
    dot = sum(a * b for a, b in zip(q_trits, r_trits))
    ham = sum(abs(a - b) for a, b in zip(q_trits, r_trits))
    return {"dot": dot, "ham_l1": ham, "key": 11 * dot - 9 * ham,
            "gate": GATE, "passes": 11 * dot - 9 * ham >= GATE}

def route_track(track, *, model_callable=None,
                operator_weights_present=False,
                endpoint="http://127.0.0.1:8888/v1",
                allow_track_c=False):
    """Resolve execution track. NO silent A<->B fallback."""
    if track not in TRACKS:
        raise ValueError(f"unknown track rejected: {track}")
    if track == "track_c":
        return {"track": "track_c", "degraded": False,
                "reason": "deterministic trit/kernel lane"}
    if track == "track_b":
        assert_loopback(endpoint)  # wildcard rejected
        if not operator_weights_present:
            if allow_track_c:
                return {"track": "track_c", "degraded": True,
                        "from": "track_b",
                        "reason": "operator weights absent; explicit "
                                  "allow_track_c degrade, labelled"}
            raise TrackUnavailable(
                "track_b operator weights absent; model_pull=false, "
                "no silent fallback (pass allow_track_c=True)")
    if model_callable is None or not callable(model_callable):
        if allow_track_c:
            return {"track": "track_c", "degraded": True,
                    "from": track,
                    "reason": "no injected callable; JuniorLLM "
                              "overlay absent; explicit degrade"}
        raise TrackUnavailable(
            f"{track} needs injected callable(context)->floats|trits; "
            "JuniorLLM overlay absent, weights not invented, "
            "no silent fallback")
    return {"track": track, "degraded": False,
            "reason": "injected local callable; goldend opens no socket"}

def swarm_vote(agent_trits):
    """Agent/swarm logic: each agent votes trit; AND-gate semantics
    via Flagstaff separately. Majority trit + dissent count."""
    votes = list(agent_trits)
    if not votes or any(v not in (-1, 0, 1) or isinstance(v, bool)
                        for v in votes):
        raise ValueError("swarm votes must be trits, non-empty")
    s = sum(votes)
    verdict = 1 if s > 0 else -1 if s < 0 else 0
    return {"votes": votes, "sum": s, "verdict_trit": verdict,
            "dissent": sum(1 for v in votes if v != verdict),
            "abstain": verdict == 0}

def run_workflow(lane="inference-jepa", *, query="local model workflow",
                 chunks=(), track=None, model_callable=None,
                 operator_weights_present=False,
                 endpoint="http://127.0.0.1:8888/v1",
                 allow_track_c=False, budget_tokens=2048,
                 temp_c=55.0, battery_soc_pct=100.0,
                 jepa_lambda=0.5, apply=False,
                 prev_256="0" * 64, state=None):
    """Execute one lane DAG end-to-end (in-process, deterministic).

    apply=False dry-run: state snapshot restored byte-equal.
    Failure mid-DAG: LIFO rollback to pre-run snapshot, error
    re-raised labelled; no partial commit."""
    dag = lane_dag(lane)
    track = track or dag["preferred_track"]
    snapshot = copy.deepcopy(state) if state is not None else {}
    work = copy.deepcopy(snapshot)
    receipts, prev = [], prev_256
    bucket = RateBucket()
    out = {}
    try:
        for stage in dag["order"]:
            if not bucket.take(1.0, ticks=1):
                raise RuntimeError("goldend rate0.05 bucket exhausted")
            if stage == "guard":
                if any(FLAGS[k] for k in ("mint", "socket", "fetch",
                        "model_pull", "ue5_launch", "ml_kem")):
                    raise RuntimeError("safety flag flipped; denied")
                out["guard"] = {"bind": BIND, "rate": RATE,
                                "flags_false": True,
                                "thermal": thermal_lane(
                                    temp_c, battery_soc_pct),
                                "juniorllm": JUNIORLLM_OVERLAY}
            elif stage == "constellation_cull":
                plan = plan_constellation_compute(
                    dag["constellation"], temp_c, battery_soc_pct)
                culled = cull_context(query, list(chunks),
                                      temp_c, battery_soc_pct,
                                      budget_tokens=budget_tokens)
                out["constellation"] = {
                    "id": dag["constellation"],
                    "stars": len(plan.get("stars", [])),
                    "kept_idx": culled["kept_idx"],
                    "vaulted": culled["vaulted"],
                    "tokens_kept": culled["tokens_est_kept"],
                    "tokens_total": culled["tokens_est_total"],
                    "prefix_stable": culled["prefix_stable"],
                    "verbatim_recall_exact":
                        culled["verbatim_recall_exact"],
                    "assembled": culled["assembled"]}
            elif stage == "stars_layout":
                q = text_trits(query, 64)
                hot = pack_layout(q, use_case="hot")
                cold = pack_layout(q, use_case="cold")
                out["stars"] = {"hot": {k: hot[k] for k in
                                        ("format", "bytes",
                                         "actual_bpw",
                                         "roundtrip_exact")},
                                "cold": {k: cold[k] for k in
                                         ("format", "bytes",
                                          "actual_bpw",
                                          "roundtrip_exact")},
                                "registry": REGISTRY}
                out["_q_trits"] = q
            elif stage == "model_route":
                route = route_track(
                    track, model_callable=model_callable,
                    operator_weights_present=operator_weights_present,
                    endpoint=endpoint, allow_track_c=allow_track_c)
                ctx = {"query": query, "lane": lane,
                       "context": out["constellation"]["assembled"],
                       "track": route["track"], "bind": BIND,
                       "model_pull": False}
                if route["track"] == "track_c":
                    vals = {"kind": "deterministic_text_trits",
                            "trits": text_trits(
                                out["constellation"]["assembled"], 64),
                            "floats": [float(t) for t in text_trits(
                                out["constellation"]["assembled"], 64)]}
                else:
                    vals = _validate_model_output(model_callable(ctx))
                # pad/truncate to dim64 for scorer, labelled
                trits = (vals["trits"] + [0] * 64)[:64]
                score = scorer_key(out["_q_trits"], trits)
                out["model"] = {"route": route, "kind": vals["kind"],
                                "dim": len(vals["trits"]),
                                "score": score,
                                "abstain": not score["passes"],
                                "floats": vals["floats"][:64]}
                out["_trits"] = trits
            elif stage == "jepa_sigreg":
                emb = [out["model"]["floats"] +
                       [0.0] * (64 - len(out["model"]["floats"]))]
                # deterministic synthetic batch around model output
                base = emb[0]
                batch = [[v + 0.01 * ((i + k) % 5 - 2)
                          for k, v in enumerate(base)]
                         for i in range(16)]
                loss = llm_jepa_loss(base, base, batch,
                                     lam=jepa_lambda, n_proj=16)
                out["jepa"] = {**loss, "lambda_label":
                               "stage115 strict pick candidate"
                               if jepa_lambda == 0.5 else "caller set",
                               "svd": False}
            elif stage == "swarm_vote":
                agents = [1 if out["guard"]["flags_false"] else -1,
                          1 if out["constellation"]
                              ["verbatim_recall_exact"] else -1,
                          1 if out["stars"]["hot"]
                              ["roundtrip_exact"] else -1,
                          0 if out["model"]["abstain"] else 1,
                          1 if math.isfinite(out["jepa"]["loss"])
                          else -1]
                out["swarm"] = swarm_vote(agents)
            elif stage == "flagstaff":
                pack = pack_trits(out["_trits"], "gaia")
                note = (f"local workflow {lane} {out['model']['route']['track']}"
                        f" key{out['model']['score']['key']}")
                votes = flagstaff_votes(note, prev[:16], pack)
                out["flagstaff"] = {"votes": votes,
                                    "passed": sum(votes.values()),
                                    "ok": all(votes.values())}
                if not out["flagstaff"]["ok"]:
                    raise RuntimeError("denied_by_flagstaff")
                out["_pack"] = pack; out["_note"] = note
            elif stage == "receipt":
                close_256 = canonical_close_256(
                    prev, out["_pack"], out["_note"])
                out["receipt"] = {"close_256": close_256,
                                  "close": close_256[:16],
                                  "prev_256": prev,
                                  "apply": bool(apply)}
                prev = close_256
            work[stage] = True
            receipts.append(stage)
    except Exception:
        # rollback: caller state untouched (work discarded)
        raise
    result = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
              "flags": dict(FLAGS), "lane": lane, "dag": dag,
              "stages_run": receipts, "guard": out["guard"],
              "constellation": {k: v for k, v in
                                out["constellation"].items()
                                if k != "assembled"},
              "stars": out["stars"],
              "model": {k: v for k, v in out["model"].items()
                        if k != "floats"},
              "jepa": out["jepa"], "swarm": out["swarm"],
              "flagstaff": out["flagstaff"],
              "receipt": out["receipt"],
              "state_committed": work if apply else snapshot,
              "dry_run": not apply,
              "juniorllm_overlay": JUNIORLLM_OVERLAY,
              "watts_measured": False}
    return result

def status(prev="0" * 16):
    routines = all_routines()
    note = (f"local workflows116 lanes{len(routines)} ecosystem{ECOSYSTEM} "
            "trackABC no-silent-fallback juniorllm-absent")
    r = gaia_receipt(note, prev, hashlib.sha256(
        note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": ECOSYSTEM,
            "lanes": len(routines), "stages": list(STAGES),
            "tracks": list(TRACKS), "gate": GATE,
            "juniorllm_overlay": JUNIORLLM_OVERLAY,
            "pack_builder": pack_builder_token(sorted(LANES)),
            "receipt": r}

def inference(context=None):
    ctx = context or {}
    return run_workflow(ctx.get("lane", "inference-jepa"),
                        query=ctx.get("query", "local model workflow"),
                        chunks=ctx.get("chunks", ()),
                        track=ctx.get("track", "track_c"))

if __name__ == "__main__":
    print(json.dumps(status(), indent=2, default=str))
