# SPDX-License-Identifier: MIT
"""Stage128: JuniorLLM inference architecture dependency graph.

Cloud directive 2026-12-30: build and codify the dependency
architecture for JuniorHome / JuniorLLM inference.

This module is the rigid research contract, not a runtime that
loads weights.  It declares every inference surface, its typed
dependencies, whether it is a default or a candidate, the state
of its weights, and the evidence label carried by its claims.
The graph is validated acyclic and topologically ordered before
any surface is treated as callable.

Standing invariants:
  - train=false hard everywhere; model_pull=false.
  - Python stdlib reference is canonical until a C11 kernel is
    licensed by capability probe plus bit-exact parity.
  - Candidates never become silent defaults.  The legacy scorer
    remains DEFAULT_POLICY; modern routing is a candidate.
  - Open weights mount only through the overlay contract.
    Absent weights abstain; fixture weights stay labelled.
  - Seals use normalized close shape (close + close_256 +
    audit_date + evidence), with no float and no wall-clock.
  - Inference run records are JSONL, integer-scaled where a
    measurement would otherwise be fractional, and always carry
    audit_date plus an evidence label.
"""
from __future__ import annotations

import hashlib
import json
import re

from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from .core_rigidity128 import CLOSE_SHAPE, EVIDENCE_LABELS, seal_record

EDGE_KINDS = ("feeds", "gates", "seals", "probes")
NODE_STATUSES = ("default", "candidate", "contract", "rung")
WEIGHTS_STATES = ("absent", "fixture", "mounted",
                  "mounted_unloaded", "rejected", "not_applicable")
WALL_CLOCK_KEYS = frozenset(
    ("wall_s", "timestamp", "ts", "time_s", "wall_clock",
     "created_at", "recorded_at", "epoch_s"))

# Per-node contract.  ``weights_state`` is the state the surface
# is in today, not an aspiration: absent stays absent and
# fixture stays fixture until an operator mounts open weights.
NODES = {
    "capability_probe": {
        "module": "capability_probe",
        "status": "contract",
        "weights_state": "not_applicable",
        "evidence": "measured-here",
        "contract": "safe-FFI probe before native load; absent "
                    "capability is a labelled skip, never a "
                    "crash or silent fallback",
    },
    "overlay_mount": {
        "module": "overlay121",
        "status": "contract",
        "weights_state": "absent",
        "evidence": "measured-here",
        "contract": "open weights mount by manifest + full "
                    "sha256 + host loader; confined paths; "
                    "absent abstains, fixture labelled",
    },
    "gamma_quant": {
        "module": "core",
        "status": "default",
        "weights_state": "not_applicable",
        "evidence": "measured-here",
        "contract": "junior_absmean winsor-p95 gamma front-stage; "
                    "gaia I2_S internal, MS export-only; gamma "
                    "merges only via (capped_sum, n)",
    },
    "plane_interp127": {
        "module": "plane_interp127",
        "status": "candidate",
        "weights_state": "not_applicable",
        "evidence": "measured-here",
        "contract": "dataset schematic registry, Q15 RoPE plane "
                    "interpolation, horizon abstention",
    },
    "rope_ternary_embed128": {
        "module": "rope_ternary_embed128",
        "status": "candidate",
        "weights_state": "fixture",
        "evidence": "measured-here",
        "contract": "ternary embedding projection; honest "
                    "negative vs blind retrieval, not default",
    },
    "model_stack_block": {
        "module": "model_stack120/model_block121",
        "status": "candidate",
        "weights_state": "fixture",
        "evidence": "fixture",
        "contract": "fixture weights labelled not learned; "
                    "pre-quantized rows are the compile form",
    },
    "kv_cache121": {
        "module": "kv_cache121",
        "status": "candidate",
        "weights_state": "fixture",
        "evidence": "fixture",
        "contract": "trit-gated KV admission; gate calibration "
                    "waits for trained keys, no silent retune",
    },
    "jepa_pipe128": {
        "module": "jepa_pipe128",
        "status": "candidate",
        "weights_state": "absent",
        "evidence": "measured-here",
        "contract": "lambda0.5 inference-pipe configuration; "
                    "planned-action predictor; absent weights "
                    "abstain; train=false hard",
    },
    "scorer_modern128": {
        "module": "scorer_modern128",
        "status": "candidate",
        "weights_state": "not_applicable",
        "evidence": "measured-here",
        "contract": "dual-parity Tanimoto exact candidate and "
                    "energy-window routing; legacy key remains "
                    "DEFAULT_POLICY until operator adoption",
    },
    "sha_tag_trit256_sealing": {
        "module": "sha_tag126/trit256",
        "status": "default",
        "weights_state": "not_applicable",
        "evidence": "measured-here",
        "contract": "sha256 close_256 is the record; trit256 "
                    "is a non-cryptographic dual-tag candidate; "
                    "alias16 display-only",
    },
    "flagstaff_receipt": {
        "module": "core",
        "status": "default",
        "weights_state": "not_applicable",
        "evidence": "measured-here",
        "contract": "Flagstaff 6-vote AND across six planes, "
                    "fail-closed, lowercase vote keys canonical",
    },
    "mcp_read_only": {
        "module": "portal_harness120",
        "status": "contract",
        "weights_state": "not_applicable",
        "evidence": "measured-here",
        "contract": "read-only MCP tools, write_tools=[]; bare "
                    "MCE refused, strand-qualified only",
    },
    "c11_kernel_rungs": {
        "module": "kernel_rungs",
        "status": "rung",
        "weights_state": "not_applicable",
        "evidence": "measured-here",
        "contract": "trit256 digest, scorer popcount, gate "
                    "raw-buffer, prequant bank, MCP/MCE "
                    "hardening, watts gate; each licensed by "
                    "probe plus bit-exact parity",
    },
    "inference_run_record": {
        "module": "inference_arch128",
        "status": "contract",
        "weights_state": "not_applicable",
        "evidence": "measured-here",
        "contract": "single JSONL run-record schema ingested "
                    "via ledger pool; integer-scaled measures; "
                    "audit_date and evidence on every row",
    },
}

# Typed edges: (source, kind, target).  Source must precede
# target in any valid execution / dependency order.
EDGES = (
    ("capability_probe", "probes", "c11_kernel_rungs"),
    ("capability_probe", "probes", "jepa_pipe128"),
    ("capability_probe", "probes", "rope_ternary_embed128"),
    ("overlay_mount", "gates", "jepa_pipe128"),
    ("overlay_mount", "gates", "model_stack_block"),
    ("gamma_quant", "feeds", "plane_interp127"),
    ("gamma_quant", "feeds", "rope_ternary_embed128"),
    ("gamma_quant", "feeds", "model_stack_block"),
    ("gamma_quant", "feeds", "scorer_modern128"),
    ("plane_interp127", "feeds", "jepa_pipe128"),
    ("rope_ternary_embed128", "feeds", "scorer_modern128"),
    ("model_stack_block", "feeds", "kv_cache121"),
    ("kv_cache121", "gates", "jepa_pipe128"),
    ("jepa_pipe128", "feeds", "scorer_modern128"),
    ("scorer_modern128", "feeds", "inference_run_record"),
    ("jepa_pipe128", "feeds", "inference_run_record"),
    ("sha_tag_trit256_sealing", "seals", "flagstaff_receipt"),
    ("flagstaff_receipt", "seals", "inference_run_record"),
    ("sha_tag_trit256_sealing", "seals", "inference_run_record"),
    ("inference_run_record", "feeds", "mcp_read_only"),
    ("c11_kernel_rungs", "feeds", "scorer_modern128"),
    ("c11_kernel_rungs", "feeds", "sha_tag_trit256_sealing"),
)

for _spec in NODES.values():
    _spec["train"] = False
    _spec["model_pull"] = False


def validate_graph(nodes=None, edges=None):
    """Validate node contracts, edge kinds, acyclicity.

    Returns ok plus a deterministic topological order (Kahn's
    algorithm, lexicographic tie-break) or the cycle residue.
    """
    nodes = NODES if nodes is None else nodes
    edges = EDGES if edges is None else edges
    errors = []
    for name, spec in nodes.items():
        if spec.get("train") is not False:
            errors.append(f"{name}:train_not_false")
        if spec.get("status") not in NODE_STATUSES:
            errors.append(f"{name}:bad_status")
        if spec.get("weights_state") not in WEIGHTS_STATES:
            errors.append(f"{name}:bad_weights_state")
        if spec.get("evidence") not in EVIDENCE_LABELS:
            errors.append(f"{name}:bad_evidence")
    indegree = {name: 0 for name in nodes}
    outgoing = {name: [] for name in nodes}
    for edge in edges:
        if len(edge) != 3:
            errors.append(f"bad_edge:{edge!r}")
            continue
        src, kind, dst = edge
        if kind not in EDGE_KINDS:
            errors.append(f"{src}->{dst}:bad_kind:{kind}")
        if src not in nodes or dst not in nodes:
            errors.append(f"{src}->{dst}:unknown_node")
            continue
        outgoing[src].append(dst)
        indegree[dst] += 1
    ready = sorted(n for n, d in indegree.items() if d == 0)
    order = []
    while ready:
        node = ready.pop(0)
        order.append(node)
        for dst in sorted(outgoing[node]):
            indegree[dst] -= 1
            if indegree[dst] == 0:
                ready.append(dst)
        ready.sort()
    cycle = sorted(n for n, d in indegree.items() if d > 0)
    if cycle:
        errors.append("cycle:" + ",".join(cycle))
    return {"ok": not errors, "errors": errors,
            "topological_order": order, "cycle": cycle,
            "nodes": len(nodes), "edges": len(edges)}


def validate_order(order, edges=None):
    """Check a proposed order respects every typed edge."""
    edges = EDGES if edges is None else edges
    pos = {name: i for i, name in enumerate(order)}
    violations = []
    for src, kind, dst in edges:
        if src not in pos or dst not in pos:
            violations.append(f"{src}->{dst}:missing_from_order")
        elif pos[src] >= pos[dst]:
            violations.append(f"{src}->{dst}:{kind}:out_of_order")
    return {"ok": not violations, "violations": violations}


# Inference run-record schema (roadmap inference-gathering).
# Fractional measures are integer-scaled: cosine in milli-units,
# latency in microseconds.  No float ever enters a sealed row.
RUN_RECORD_FIELDS = (
    "schema", "node", "query_shape", "policy_id", "survivors",
    "abstention", "cos_vs_persistence_milli", "weights_state",
    "hardware_label", "latency_baseline", "audit_date",
    "evidence", "train",
)
RUN_RECORD_SCHEMA = "juniorllm-inference-run/1"
_AUDIT_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _scan_seal_unsafe(obj, path, errors):
    if isinstance(obj, float):
        errors.append(f"float_in_seal:{path}")
    elif isinstance(obj, dict):
        for key, value in obj.items():
            if key in WALL_CLOCK_KEYS:
                errors.append(f"wall_clock:{path}.{key}")
            _scan_seal_unsafe(value, f"{path}.{key}", errors)
    elif isinstance(obj, (list, tuple)):
        for i, value in enumerate(obj):
            _scan_seal_unsafe(value, f"{path}[{i}]", errors)


def validate_run_record(record):
    """Validate one inference run record against the schema."""
    errors = []
    if not isinstance(record, dict):
        return {"ok": False, "errors": ["record_not_dict"]}
    for field in RUN_RECORD_FIELDS:
        if field not in record:
            errors.append(f"missing:{field}")
    if errors:
        return {"ok": False, "errors": errors}
    if record["schema"] != RUN_RECORD_SCHEMA:
        errors.append("bad_schema")
    if record["node"] not in NODES:
        errors.append("unknown_node")
    if not isinstance(record["query_shape"], dict) or \
            not record["query_shape"]:
        errors.append("bad_query_shape")
    if not isinstance(record["policy_id"], str) or \
            not record["policy_id"]:
        errors.append("bad_policy_id")
    survivors = record["survivors"]
    if isinstance(survivors, dict):
        if not survivors or not all(
                isinstance(v, int) and not isinstance(v, bool)
                and v >= 0 for v in survivors.values()):
            errors.append("bad_survivors")
    elif not (isinstance(survivors, int)
              and not isinstance(survivors, bool)
              and survivors >= 0):
        errors.append("bad_survivors")
    abstention = record["abstention"]
    if not isinstance(abstention, dict) or \
            not isinstance(abstention.get("abstained"), bool) or \
            (abstention.get("abstained")
             and not abstention.get("reason")):
        errors.append("bad_abstention")
    cos = record["cos_vs_persistence_milli"]
    if cos is not None and not (
            isinstance(cos, int) and not isinstance(cos, bool)
            and -2000 <= cos <= 2000):
        errors.append("bad_cos_vs_persistence_milli")
    if record["weights_state"] not in WEIGHTS_STATES:
        errors.append("bad_weights_state")
    if not isinstance(record["hardware_label"], str) or \
            not record["hardware_label"]:
        errors.append("bad_hardware_label")
    latency = record["latency_baseline"]
    if not isinstance(latency, dict) or \
            not latency.get("baseline_label") or \
            not isinstance(latency.get("latency_us"), int) or \
            isinstance(latency.get("latency_us"), bool) or \
            not isinstance(latency.get("baseline_us"), int) or \
            isinstance(latency.get("baseline_us"), bool):
        errors.append("bad_latency_baseline")
    if not _AUDIT_DATE.match(str(record["audit_date"])):
        errors.append("bad_audit_date")
    if record["evidence"] not in EVIDENCE_LABELS:
        errors.append("missing_or_bad_evidence")
    if record["train"] is not False:
        errors.append("train_not_false")
    _scan_seal_unsafe(record, "record", errors)
    return {"ok": not errors, "errors": errors}


def run_record_from_receipt(node, receipt, *, query_shape,
                            policy_id, survivors,
                            hardware_label, latency_us,
                            baseline_label, baseline_us,
                            audit_date="2026-12-30",
                            evidence="measured-here"):
    """Adapt a pipe receipt into a validated run record.

    Abstention, weights state, and cosine are read from the
    receipt when present; cosine is integer milli-units in the
    receipt contract, never a float.
    """
    abstained = bool(receipt.get("abstained",
                                 receipt.get("abstention", False)))
    record = {
        "schema": RUN_RECORD_SCHEMA,
        "node": node,
        "query_shape": dict(query_shape),
        "policy_id": policy_id,
        "survivors": survivors,
        "abstention": {
            "abstained": abstained,
            "reason": receipt.get("abstention_reason")
                      or receipt.get("reason") if abstained
                      else None,
        },
        "cos_vs_persistence_milli":
            receipt.get("cos_vs_persistence_milli"),
        "weights_state": receipt.get(
            "weights_state",
            NODES[node]["weights_state"] if node in NODES
            else "absent"),
        "hardware_label": hardware_label,
        "latency_baseline": {
            "latency_us": latency_us,
            "baseline_label": baseline_label,
            "baseline_us": baseline_us,
        },
        "audit_date": audit_date,
        "evidence": evidence,
        "train": False,
    }
    check = validate_run_record(record)
    if not check["ok"]:
        raise ValueError("invalid run record: "
                         + ",".join(check["errors"]))
    return record


def emit_run_record_jsonl(record):
    """Canonical one-line JSONL shape for ledger-pool ingest."""
    check = validate_run_record(record)
    if not check["ok"]:
        raise ValueError("invalid run record: "
                         + ",".join(check["errors"]))
    return json.dumps(record, sort_keys=True,
                      separators=(",", ":")) + "\n"


def seal_architecture(prev_close_256, audit_date="2026-12-30",
                      evidence="measured-here"):
    """Seal graph state in normalized deterministic close shape."""
    graph = validate_graph()
    body = {
        "audit_date": audit_date,
        "evidence": evidence,
        "module": "inference_arch128",
        "protocol": PROTOCOL,
        "ecosystem_modules": 150,
        "nodes": graph["nodes"],
        "edges": graph["edges"],
        "acyclic": graph["ok"],
        "topological_order": graph["topological_order"],
        "run_record_schema": RUN_RECORD_SCHEMA,
        "train": False,
    }
    return seal_record(body, prev_close_256), body


def bench():
    """Architecture bench: graph, schema accepts/rejects."""
    graph = validate_graph()
    order_check = validate_order(graph["topological_order"])
    sample = run_record_from_receipt(
        "jepa_pipe128",
        {"abstained": True, "abstention_reason": "weights_absent",
         "weights_state": "absent",
         "cos_vs_persistence_milli": -119},
        query_shape={"dim": 64, "context_rows": 8},
        policy_id="legacy_gate320_default",
        survivors={"gate": 1323, "ranked": 5},
        hardware_label="x86_python_reference",
        latency_us=6257, baseline_label="hashlib_sha256_rounded_us",
        baseline_us=1)
    line = emit_run_record_jsonl(sample)
    rejects = {}
    bad = dict(sample, timestamp=0)
    rejects["wall_clock"] = validate_run_record(bad)["ok"]
    bad = dict(sample, cos_vs_persistence_milli=-0.119)
    rejects["float_in_seal"] = validate_run_record(bad)["ok"]
    bad = {k: v for k, v in sample.items() if k != "evidence"}
    rejects["missing_evidence"] = validate_run_record(bad)["ok"]
    cyclic = validate_graph(
        {"a": dict(NODES["gamma_quant"]),
         "b": dict(NODES["gamma_quant"])},
        (("a", "feeds", "b"), ("b", "feeds", "a")))
    return {"graph_ok": graph["ok"],
            "order_ok": order_check["ok"],
            "nodes": graph["nodes"], "edges": graph["edges"],
            "topological_order": graph["topological_order"],
            "sample_record_ok": validate_run_record(sample)["ok"],
            "jsonl_bytes": len(line.encode()),
            "rejects_all": not any(rejects.values()),
            "cycle_detected": not cyclic["ok"]
                              and bool(cyclic["cycle"])}


def inference(prev="0" * 16):
    b = bench()
    note = (f"inference arch128 nodes {b['nodes']} edges "
            f"{b['edges']} acyclic {b['graph_ok']} "
            f"record {b['sample_record_ok']} "
            f"rejects {b['rejects_all']}")
    r = gaia_receipt(note, prev,
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 150,
            "bench": b, "receipt": r, "close": r["close"]}


def status():
    graph = validate_graph()
    return {"module": "inference_arch128",
            "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "ecosystem_modules": 150,
            "nodes": sorted(NODES),
            "edge_kinds": list(EDGE_KINDS),
            "topological_order": graph["topological_order"],
            "run_record_schema": RUN_RECORD_SCHEMA,
            "run_record_fields": list(RUN_RECORD_FIELDS),
            "close_shape": list(CLOSE_SHAPE),
            "train": False,
            "read_only": True, "write_tools": []}
