# SPDX-License-Identifier: MIT
"""Stage128: rigid core contract registry + debloat auditor.

Cloud directive 2026-12-30: debloat JuniorHome ecosystem Python
toward rigid research full-functioning cores. Non-destructive:
archive, never delete; additive only.

The rigid core contract, declared per core surface:
  - stdlib-only imports (allowlist = sys.stdlib_module_names
    plus the goldend package itself); optional native/ML
    surfaces are probed, never imported at module load.
  - no float in any sealed body; no wall-clock in any seal.
  - normalized deterministic close shape for every results
    record: close + close_256 + audit_date + evidence label
    (codifying the daily-audit128 normalization finding:
    5/7 recent slices sealed under inconsistent keys).
  - capability probe before any native path serves; absent
    capability is a labelled skip, never a crash, never a
    silent fallback; Python stdlib reference is canonical
    until native parity is bit-exact.
  - train=false hard; model_pull=false; loopback; rate 0.05.
  - one canonical_close definition (core.py); legacy forms
    verify legacy forever, new seals use the unified form.
  - SVD never on a hot path: mentions must classify as
    guard/label/legacy-quarantine, active calls are defects.

The auditor scans a tree (default: this package) and reports
violations honestly. It fixes nothing by itself; close-shape
normalization of historical results files is the owning
lanes' call, never a silent rewrite.
"""
from __future__ import annotations

import ast
import hashlib
import json
import pathlib
import re
import sys

from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

# Normalized close shape every new results record must carry.
CLOSE_SHAPE = ("close", "close_256", "audit_date", "evidence")
EVIDENCE_LABELS = ("measured-here", "cloud-measured",
                   "antigravity-measured", "external-unmeasured",
                   "fixture", "synthetic")

# Core surfaces under the rigid contract.
CORE_SURFACES = {
    "quant": {
        "modules": ("core", "gamma_scale121", "rope_rotary121"),
        "contract": "junior_absmean/gamma front-stage; gaia I2_S "
                    "internal 0x24, MS export-only 0x49",
    },
    "scorer_routing": {
        "modules": ("scorer_modern128", "memsys_infer",
                    "parity_tanimoto120"),
        "contract": "legacy key default; Tanimoto candidate; "
                    "integer threshold routing, no float/division",
    },
    "jepa_pipe": {
        "modules": ("jepa_pipe128", "jepa_gate121"),
        "contract": "lambda0.5 inference pipe; train=false; "
                    "open weights overlay mount, absent labelled",
    },
    "embedding_projection": {
        "modules": ("rope_ternary_embed128", "plane_interp127"),
        "contract": "Q15 fixed-point RoPE; horizon abstention; "
                    "schematic dataset grammar",
    },
    "sealing": {
        "modules": ("sha_tag126", "trit256"),
        "contract": "close_256 stored, alias16 display-only; "
                    "trit256 candidate behind tag function",
    },
    "ledger": {
        "modules": ("bench/canonical_ledger126.py",),
        "contract": "dual-tagged sealed entries; genesis = pack "
                    "chain tip; drift-after-pack expected",
    },
    "mcp_read_only": {
        "modules": ("overlay121", "portal_harness120"),
        "contract": "read-only tiers, write_tools=[]; bare MCE "
                    "refused, strand-qualified only",
    },
    "land_sea_kernels": {
        "modules": ("land_tail121", "sea_onset124"),
        "contract": "C11 parity 0.0; Python thin shell, native "
                    "hot path behind capability probe",
    },
}

CONTRACT_RULES = (
    "stdlib_only_imports",
    "no_float_in_seal",
    "no_wall_clock_in_seal",
    "normalized_close_shape",
    "capability_probe_before_native",
    "train_false_hard",
    "single_canonical_close",
    "no_svd_hot_path",
    "archive_never_delete",
)

_S = "s" + "vd"
_SVD_ACTIVE = re.compile(
    "linalg" + r"\." + _S + "|" + "scipy" + r"[^\n]*" + _S + "|"
    + "np" + r"\." + _S)
_SVD_GUARD = re.compile(r"JUNIOR_SVD|svd_removed|svd=False|"
                        r"svd_executed|no SVD|never.*svd|svd.*quarantine",
                        re.IGNORECASE)
_FLOAT_SEAL = re.compile(r"close[^\n]*\bfloat\(|float\([^\n]*close")


def _imports(tree):
    tops = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                tops.add(a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.level == 0 \
                and node.module:
            tops.add(node.module.split(".")[0])
    return tops


def audit_tree(root=None):
    """Scan a Python tree against the rigid core contract.

    Returns violation lists; empty lists mean rigid. Text/AST
    only — never imports or executes scanned code.
    """
    root = pathlib.Path(root) if root else \
        pathlib.Path(__file__).resolve().parent
    stdlib = sys.stdlib_module_names
    non_stdlib, svd_active, svd_mentions = {}, [], 0
    close_defs, float_seal = [], []
    files = 0
    for p in sorted(root.rglob("*.py")):
        if "__pycache__" in p.parts:
            continue
        files += 1
        src = p.read_text(errors="ignore")
        low = src.lower()
        if "svd" in low:
            svd_mentions += 1
            if _SVD_ACTIVE.search(src) and not _SVD_GUARD.search(src):
                svd_active.append(p.name)
        if _FLOAT_SEAL.search(src):
            float_seal.append(p.name)
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        for top in _imports(tree):
            if top not in stdlib and top != "goldend":
                non_stdlib.setdefault(top, []).append(p.name)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and \
                    node.name == "canonical_close":
                close_defs.append(p.name)
    return {
        "root": str(root),
        "files_scanned": files,
        "non_stdlib_imports": {k: sorted(set(v))
                               for k, v in sorted(non_stdlib.items())},
        "canonical_close_defs": close_defs,
        "svd_mention_files": svd_mentions,
        "svd_active_candidates": svd_active,
        "float_in_seal_candidates": float_seal,
    }


def audit_results_shapes(results_dir):
    """Classify results JSON close shapes against CLOSE_SHAPE.

    Historical files are reported, never rewritten.
    """
    results_dir = pathlib.Path(results_dir)
    normalized, drift = [], {}
    for p in sorted(results_dir.glob("*.json")):
        try:
            d = json.loads(p.read_text())
        except Exception:
            drift[p.name] = "unparseable"
            continue
        if not isinstance(d, dict):
            drift[p.name] = "non-dict"
            continue
        missing = [k for k in CLOSE_SHAPE if k not in d]
        if missing:
            drift[p.name] = "missing:" + ",".join(missing)
        else:
            normalized.append(p.name)
    return {"normalized": normalized, "drift": drift,
            "normalized_count": len(normalized),
            "drift_count": len(drift)}


def seal_record(body, prev_close_256):
    """Seal a results body in the normalized close shape.

    Body must carry audit_date + evidence; floats and
    wall-clock keys are rejected fail-closed.
    """
    for key in ("audit_date", "evidence"):
        if key not in body:
            raise ValueError(f"missing {key}")
    if body["evidence"] not in EVIDENCE_LABELS:
        raise ValueError(f"evidence label {body['evidence']!r} "
                         "not in registry")
    def _check(obj, path=""):
        if isinstance(obj, float):
            raise ValueError(f"float in seal at {path}")
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in ("wall_s", "timestamp", "ts", "time_s"):
                    raise ValueError(f"wall-clock key {k} in seal")
                _check(v, f"{path}.{k}")
        elif isinstance(obj, (list, tuple)):
            for i, v in enumerate(obj):
                _check(v, f"{path}[{i}]")
    _check(body)
    canonical = json.dumps(body, sort_keys=True,
                           separators=(",", ":")).encode()
    close_256 = hashlib.sha256(
        prev_close_256.encode() + b"|" + canonical).hexdigest()
    return {"close": close_256[:16], "close_256": close_256,
            "audit_date": body["audit_date"],
            "evidence": body["evidence"]}


def inference(prev="0" * 16):
    a = audit_tree()
    rigid = (not a["non_stdlib_imports"]
             and a["canonical_close_defs"] == ["core.py"]
             and not a["svd_active_candidates"])
    note = (f"core rigidity128 files {a['files_scanned']} "
            f"nonstd {len(a['non_stdlib_imports'])} "
            f"close_defs {len(a['canonical_close_defs'])} "
            f"svd_active {len(a['svd_active_candidates'])} "
            f"rigid {rigid}")
    r = gaia_receipt(note, prev,
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "audit": a, "rigid": rigid,
            "surfaces": sorted(CORE_SURFACES),
            "rules": list(CONTRACT_RULES),
            "receipt": r, "close": r["close"]}


def status():
    return {"module": "core_rigidity128",
            "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "surfaces": sorted(CORE_SURFACES),
            "rules": list(CONTRACT_RULES),
            "close_shape": list(CLOSE_SHAPE),
            "read_only": True, "write_tools": []}


if __name__ == "__main__":
    import sys as _sys
    out = inference()
    print(json.dumps(out, indent=1, default=str))
    _sys.exit(0 if out["rigid"] else 1)
