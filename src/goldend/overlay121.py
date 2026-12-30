# SPDX-License-Identifier: MIT
"""overlay121 - JuniorLLM companion overlay: manifest, mount
verification, and control surface (Cloud direction
2026-12-30).

Placement (locked by the architecture, not by preference):
  - goldend carries the SPEC and the control logic (this
    module): manifest format, mount verification, portal
    registration, MCP read tools, admin status payload.
  - JuniorHome is the runtime that MOUNTS the overlay
    (its .trit/mcp.toml declares companion_overlay
    "JuniorLLM"; its desktop server serves the admin
    endpoints).
  - The overlay ARTIFACT (weights, prompts, tokenizer
    files) lives in the private JuniorLLM repo and on the
    operator's machines. It is ABSENT here and is never
    invented, never packed, never pulled
    (model_pull=false).

States: absent (no manifest) -> declared (manifest
present, files unverified) -> mounted (every entry
present, sha256 verified) / rejected (any mismatch).
Portal Track A registration happens ONLY in state
mounted AND only with a host-supplied loader callable;
mounted without a loader is mounted_unloaded and the
portal stays on its deterministic fallback. No silent
cross-fallback, same rule as portal_harness120.

MCP surface is READ-ONLY (overlay_status, overlay_verify)
- mount/unmount are local admin actions (Flagstaff
6-vote AND at the dashboard), never MCP writes; JuniorMCE
stays read-only by construction (purity_gate120).
Receipts close-chained. Flags stay false: mint / socket /
fetch / model_pull / ue5_launch / ml_kem / train.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

PROTOCOL = "goldend-osai-omega/1"
_PREV = "bcca06152086b418"  # pack120 close (display alias)
ENTRY_KINDS = ("weights", "tokenizer", "prompts", "config")
MOUNT_VOTES = ("manifest_complete", "hashes_verified",
               "plane_private", "no_pull_required",
               "portal_registerable", "operator_present")


def _close(prev_close: str, payload: dict) -> str:
    note = json.dumps(payload, sort_keys=True)
    return core.canonical_close(prev_close, b"", note)


def empty_manifest() -> dict:
    return {"overlay": "JuniorLLM", "slot": None,
            "entries": [], "state": "absent"}


def _path_violation(path) -> str | None:
    """Confinement shape for a manifest entry path (stage128).

    Entry paths are relative names under the mount root only:
    absolute paths, drive letters, parent traversal, backslash
    separators and NUL are refused before any file is touched,
    so a manifest can never turn verify_mount into a presence /
    hash oracle for files outside the root."""
    p = str(path)
    if not p or "\x00" in p:
        return "empty_or_nul_path"
    if "\\" in p:
        return "backslash_separator"
    if p.startswith("/") or (len(p) > 1 and p[1] == ":"
                              and p[0].isalpha()):
        return "absolute_path"
    if ".." in p.split("/"):
        return "parent_traversal"
    return None


def declare_manifest(entries: list) -> dict:
    """entries: [{kind, path, sha256, bytes}]. sha256 must
    be full 64-hex when given; entries without a hash keep
    the overlay in declared state (never mountable). Entry
    paths must be confined relative names (stage128)."""
    seen = set()
    for e in entries:
        if e["kind"] not in ENTRY_KINDS:
            raise ValueError("bad entry kind %r" % e["kind"])
        if e["kind"] in seen:
            raise ValueError("duplicate entry kind %r"
                             % e["kind"])
        seen.add(e["kind"])
        violation = _path_violation(e.get("path", ""))
        if violation:
            raise ValueError("entry path not confined: %s %r"
                             % (violation, e.get("path")))
        h = e.get("sha256")
        if h is not None and (len(h) != 64 or
                              any(c not in "0123456789abcdef"
                                  for c in h)):
            raise ValueError("sha256 must be full 64-hex")
    state = ("declared" if entries and
             all(e.get("sha256") for e in entries)
             else "absent" if not entries else "declared")
    return {"overlay": "JuniorLLM", "slot": None,
            "entries": list(entries), "state": state,
            "mountable": bool(entries) and all(
                e.get("sha256") for e in entries)}


def verify_mount(manifest: dict, root) -> dict:
    """Check every manifest entry against files under
    root. Pure verification: reads files, changes
    nothing, pulls nothing."""
    root = Path(root)
    root_resolved = root.resolve()
    checks = []
    ok = bool(manifest["entries"]) and manifest["mountable"]
    for e in manifest["entries"]:
        # Defense in depth (stage128): a manifest dict built
        # without declare_manifest gets the same confinement,
        # and the resolved candidate must stay under the
        # resolved root, so a symlink planted inside the root
        # cannot escape it either. Nothing outside is read.
        violation = _path_violation(e.get("path", ""))
        p = root / str(e.get("path", ""))
        if violation is None:
            try:
                p.resolve().relative_to(root_resolved)
            except ValueError:
                violation = "symlink_escape"
        if violation is not None:
            checks.append({"kind": e["kind"], "path": e["path"],
                           "present": False, "sha_ok": False,
                           "confined": False,
                           "violation": violation})
            ok = False
            continue
        if not p.is_file():
            checks.append({"kind": e["kind"], "path": e["path"],
                           "present": False, "sha_ok": False,
                           "confined": True})
            ok = False
            continue
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        sha_ok = digest == e["sha256"]
        checks.append({"kind": e["kind"], "path": e["path"],
                       "present": True, "sha_ok": sha_ok,
                       "confined": True})
        ok = ok and sha_ok
    state = ("mounted" if ok else
             "rejected" if any(c["present"] or not c["confined"]
                               for c in checks)
             else "declared")
    return {"overlay": "JuniorLLM", "state": state,
            "checks": checks, "verified": ok}


def mount_vote(votes: dict) -> bool:
    """Flagstaff 6-vote AND for the admin mount action."""
    return all(votes.get(v) is True for v in MOUNT_VOTES)


class OverlayControl:
    """Admin control surface: holds the manifest + last
    verification, emits close-chained receipts, and is
    the only path to portal Track A registration."""

    def __init__(self, manifest: dict | None = None):
        self.manifest = manifest or empty_manifest()
        self.verified: dict | None = None
        self.close = _PREV
        self.receipts: list = []

    def _receipt(self, kind: str, payload: dict) -> dict:
        self.close = _close(self.close,
                            {"kind": kind, **payload})
        r = {"kind": kind, **payload, "close": self.close}
        self.receipts.append(r)
        return r

    def declare(self, entries: list) -> dict:
        self.manifest = declare_manifest(entries)
        self.verified = None
        return self._receipt("overlay_declare",
                             {"entries": len(entries),
                              "state": self.manifest["state"]})

    def verify(self, root) -> dict:
        self.verified = verify_mount(self.manifest, root)
        return self._receipt(
            "overlay_verify",
            {"state": self.verified["state"],
             "verified": self.verified["verified"]})

    def mount(self, votes: dict, root=None) -> dict:
        """Admin action: requires the 6-vote AND and a
        fresh successful verification."""
        if root is not None or self.verified is None:
            self.verify(root)
        ok = (mount_vote(votes) and self.verified and
              self.verified["verified"])
        state = "mounted" if ok else "mount_refused"
        return self._receipt("overlay_mount",
                             {"state": state,
                              "votes_ok": mount_vote(votes)})

    def register_with_portal(self, harness, loader=None):
        """Track A registration iff mounted AND the host
        supplies a loader. Returns a status string; never
        fakes a backend."""
        mounted = (self.verified and
                   self.verified["verified"])
        if not mounted:
            return "absent"
        if loader is None:
            return "mounted_unloaded"
        harness.register_backend("gemma", loader)
        self._receipt("overlay_portal_register",
                      {"track": "A"})
        return "track_a_registered"

    def admin_status(self) -> dict:
        """Payload for the JuniorHome admin dashboard /
        modern UI Local Models overlay panel."""
        return {
            "overlay": "JuniorLLM", "slot": None,
            "state": (self.verified["state"] if self.verified
                      else self.manifest["state"]),
            "entries": [{"kind": e["kind"], "path": e["path"],
                         "has_sha256": bool(e.get("sha256"))}
                        for e in self.manifest["entries"]],
            "mount_votes_required": list(MOUNT_VOTES),
            "mcp_tools": [t["name"] for t in mcp_tools()],
            "mount_via": "local_admin_only_not_mcp",
            "flags": {"model_pull": False, "fetch": False,
                      "socket": False, "train": False},
            "ecosystem_modules": 133,
            "prev_pack_close": _PREV}


def mcp_tools() -> list:
    """JuniorMCE MCP surface for the overlay: READ-ONLY.
    Mount/unmount are deliberately absent (admin-only)."""
    return [
        {"name": "overlay_status", "write": False,
         "desc": "overlay manifest + mount state"},
        {"name": "overlay_verify", "write": False,
         "desc": "re-verify entry hashes under a root"},
    ]


def status() -> dict:
    return {"module": "overlay121",
            "protocol": PROTOCOL,
            "overlay": "JuniorLLM", "slot": None,
            "placement": {"spec": "goldend",
                          "runtime_mount": "JuniorHome",
                          "artifact": "private JuniorLLM repo"
                          " + operator machines (absent)"},
            "states": ["absent", "declared", "mounted",
                       "rejected", "mounted_unloaded"],
            "mcp_write_tools": [],
            "flags_false": ["mint", "socket", "fetch",
                            "model_pull", "ue5_launch",
                            "ml_kem", "train"],
            "ecosystem_modules": 133,
            "prev_pack_close": _PREV}
