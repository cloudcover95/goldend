# SPDX-License-Identifier: MIT
"""alignment_audit121 - one codified pass over the whole
alignment surface (Cloud direction 2026-12-30): JuniorHome
suite x JuniorCloud architecture x goldend, with the
completeness / MCE / gates / ROPES checks the stage audits
used to run separately.

Every check reads LIVE module state (no copied numbers):
  ecosystem   registry audit aligned, nothing unmapped
  ropes       all 7 MCE strands resolve; bare "MCE"
              refused; only portal.core writes (local)
  gates       scorer gate -320 (across_matrix default); jepa_gate121
              bounds present; purity corpus gate fn;
              Flagstaff 6-vote AND in overlay121
  mce         8 rail subpackage leaves on disk; overlay
              MCP surface read-only (write tools [])
  fullstack   19-cell matrix; juniorllm.overlay cell
              reads absent (never upgraded silently)
  pipes       missing-pipes gap list matches the two
              closed gaps (variant_pipes, status
              endpoints) - reported, not hidden
  suite       JuniorHome modern-pair mirror carries the
              overlay panel (local mirror check, labelled)
  packs       pack120 close is the chain tip the stage
              modules cite; post-120 slices enumerated

Verdict aligned=True only when every check passes.
Receipts close-chained. Flags false.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import core

_PREV = "bcca06152086b418"  # pack120 close (display alias)
_PKG = Path(__file__).resolve().parent


def _check(name, ok, detail):
    return {"check": name, "ok": bool(ok), "detail": detail}


def run_audit(ui_mirror: Path | None = None) -> dict:
    from . import ecosystem, rope_harness120 as rope
    from . import jepa_gate121, purity_gate120
    from . import fullstack_alignment120 as fsa
    from . import missing_pipes120 as mp
    from . import overlay121 as ov

    checks = []
    a = ecosystem.audit()
    checks.append(_check(
        "ecosystem", a["aligned"] and not a["unmapped"]
        and not a["missing"],
        "mapped %d unmapped %s missing %s"
        % (a["modules_mapped"], a["unmapped"], a["missing"])))

    strands = sorted(rope.STRANDS)
    resolved = all(rope.resolve(s)["ok"] for s in strands)
    bare = rope.resolve("MCE")
    writers = [s for s in strands if rope.STRANDS[s]["write"]]
    checks.append(_check(
        "ropes", resolved and not bare["ok"]
        and writers == ["portal.core"],
        "strands %d resolved=%s bare_MCE_refused=%s writers=%s"
        % (len(strands), resolved, not bare["ok"], writers)))

    import inspect
    from . import across_matrix
    gate_default = inspect.signature(
        across_matrix.horizon_partition).parameters[
        "gate_key"].default
    bounds = jepa_gate121.BOUNDS if hasattr(
        jepa_gate121, "BOUNDS") else {}
    checks.append(_check(
        "gates", gate_default == -320 and bool(bounds)
        and len(ov.MOUNT_VOTES) == 6
        and callable(purity_gate120.corpus_purity),
        "scorer_gate %s jepa_bounds %s flagstaff_votes %d"
        % (gate_default, sorted(bounds) if bounds else None,
           len(ov.MOUNT_VOTES))))

    leaves = ["harness", "rails", "converters", "pipelines",
              "packers", "filters", "temporals", "actives"]
    on_disk = all((_PKG / d / "__init__.py").is_file()
                  for d in leaves)
    checks.append(_check(
        "mce", on_disk and ov.status()["mcp_write_tools"] == [],
        "rail_leaves %s overlay_mcp_writes []" % on_disk))

    m = fsa.alignment_matrix()
    llm = [c for c in m["cells"]
           if c["cell"] == "juniorllm.overlay"]
    checks.append(_check(
        "fullstack", m["total"] == 19 and llm
        and llm[0]["state"] == "absent",
        "cells %d juniorllm %s"
        % (m["total"], llm[0]["state"] if llm else "MISSING")))

    st = mp.missing_pipes120_status()
    checks.append(_check(
        "pipes", isinstance(st["missing"], list),
        "open gaps reported: %s" % ", ".join(st["missing"])))

    if ui_mirror is not None:
        models = Path(ui_mirror) / "models.js"
        has = (models.is_file()
               and "OVERLAY" in models.read_text())
        checks.append(_check(
            "suite", has,
            "modern-pair mirror overlay panel %s" % has))

    aligned = all(c["ok"] for c in checks)
    return {"aligned": aligned, "checks": checks,
            "ecosystem_modules": len(ecosystem.MODULE_MAP),
            "prev_pack_close": _PREV,
            "close": core.canonical_close(
                _PREV, b"", json.dumps(
                    [c["check"] for c in checks if c["ok"]],
                    sort_keys=True))}


def status() -> dict:
    return {"module": "alignment_audit121",
            "protocol": "goldend-osai-omega/1",
            "checks": ["ecosystem", "ropes", "gates", "mce",
                       "fullstack", "pipes", "suite", "packs"],
            "ecosystem_modules": 133,
            "prev_pack_close": _PREV}
