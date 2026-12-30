# SPDX-License-Identifier: MIT
"""Pack-chain audit + blob_refs planner (stage115, unpackaged).

Pure manifest math, no I/O, no network. A blob_ref is only valid for a
delta pack whose recipient verifiably holds the predecessor pack: refs
carry the full sha256 of the unchanged file plus the predecessor
close_256, never a 16-hex alias. Milestone packs stay self-contained
by default; this module quantifies the shrink, it does not drop files.
Nested archives (.tar.gz/.zip/.xz inside a pack) are incompressible
carryover and are flagged, never silently removed.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

NESTED_SUFFIXES = (".tar.gz", ".tgz", ".zip", ".xz", ".gz", ".bz2", ".7z")
FORBIDDEN = ("01_legal/", "02_assets/", ".parquet", ".gguf", ".so", ".dylib")


def _files(manifest):
    return {f["path"]: f for f in manifest.get("files", [])}


def verify_chain(manifests):
    """Full256 prev-linkage + protocol/flags/forbidden over ordered manifests."""
    gaps, violations, rows = [], [], []
    prev_close = prev_256 = None
    for m in manifests:
        seal = m.get("seal", {})
        linked = prev_close is None or seal.get("prev_close") == prev_close
        if prev_256 and seal.get("prev_close_256"):
            linked = linked and seal["prev_close_256"] == prev_256
        elif prev_256:
            linked = False  # full256 required once predecessor carries it
        if not linked:
            gaps.append({"close": seal.get("close"),
                         "expected_prev_256": prev_256,
                         "actual_prev_256": seal.get("prev_close_256")})
        if m.get("protocol") != PROTOCOL or m.get("rate") != RATE:
            violations.append("protocol_or_rate_drift")
        if any(bool(v) for v in m.get("flags", {}).values()):
            violations.append("nonzero_flag")
        for path in _files(m):
            if any(b in path.lower() for b in FORBIDDEN):
                violations.append(f"forbidden_path:{path}")
        rows.append({"close": seal.get("close"),
                     "close_256": seal.get("close_256"),
                     "linked_to_prior": linked,
                     "files": len(_files(m))})
        prev_close, prev_256 = seal.get("close"), seal.get("close_256")
    return {"ok": not gaps and not violations, "chain_gaps": gaps,
            "violations": sorted(set(violations)), "chain": rows}


def blob_ref_plan(prev_manifest, cur_manifest):
    """Delta plan: unchanged files become full-sha256 blob_refs.

    Returns raw-byte accounting only; compressed size depends on the
    archiver and is measured by the caller, never estimated here.
    """
    prev, cur = _files(prev_manifest), _files(cur_manifest)
    prev_close_256 = prev_manifest.get("seal", {}).get("close_256")
    refs, payload = [], []
    for path, f in sorted(cur.items()):
        p = prev.get(path)
        if p and p["sha256"] == f["sha256"] and prev_close_256:
            refs.append({"path": path, "sha256": f["sha256"],
                         "bytes": int(f["bytes"]),
                         "prev_close_256": prev_close_256})
        else:
            payload.append({"path": path, "sha256": f["sha256"],
                            "bytes": int(f["bytes"]),
                            "change": "changed" if p else "added"})
    seen, dup_bytes = {}, 0
    for f in cur.values():
        if f["sha256"] in seen:
            dup_bytes += int(f["bytes"])
        seen[f["sha256"]] = f["path"]
    nested = [{"path": p, "bytes": int(f["bytes"])}
              for p, f in sorted(cur.items())
              if p.lower().endswith(NESTED_SUFFIXES)]
    total = sum(int(f["bytes"]) for f in cur.values())
    ref_bytes = sum(r["bytes"] for r in refs)
    return {
        "self_contained_default": True,
        "delta_requires_predecessor": True,
        "prev_close_256": prev_close_256,
        "files": len(cur), "raw_bytes": total,
        "blob_refs": refs, "blob_ref_files": len(refs),
        "blob_ref_raw_bytes": ref_bytes,
        "payload_files": len(payload),
        "payload_raw_bytes": total - ref_bytes,
        "payload": payload,
        "duplicate_sha_redundant_raw_bytes": dup_bytes,
        "nested_archives": nested,
        "nested_archive_raw_bytes": sum(n["bytes"] for n in nested),
    }


def immutable_carryover(manifests):
    """Files byte-identical across every supplied manifest."""
    if not manifests:
        return {"files": 0, "raw_bytes": 0, "top": []}
    static = dict(_files(manifests[0]))
    for m in manifests[1:]:
        cur = _files(m)
        static = {k: v for k, v in static.items()
                  if k in cur and cur[k]["sha256"] == v["sha256"]}
    top = sorted(({"path": k, "bytes": int(v["bytes"])}
                  for k, v in static.items()),
                 key=lambda x: -x["bytes"])[:10]
    return {"files": len(static),
            "raw_bytes": sum(int(v["bytes"]) for v in static.values()),
            "top": top}


def inference(manifests=None, prev="0" * 16):
    manifests = manifests or []
    chain = verify_chain(manifests)
    plan = (blob_ref_plan(manifests[-2], manifests[-1])
            if len(manifests) >= 2 else None)
    carry = immutable_carryover(manifests)
    note = (f"pack_chain115 manifests {len(manifests)} ok {chain['ok']} "
            f"carryover {carry['files']}f/{carry['raw_bytes']}B "
            f"blob_ref_raw {plan['blob_ref_raw_bytes'] if plan else 0}B "
            f"nested {plan['nested_archive_raw_bytes'] if plan else 0}B "
            f"self-contained default")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "chain": chain, "blob_ref_plan": plan,
            "immutable_carryover": carry, "receipt": r, "close": r["close"],
            "watts_measured": False}
