# SPDX-License-Identifier: MIT
"""Goldend / JuniorMCE security profiles (pack94, Gemini key-parity review).

Doctrine: routing/parity math (I2_S, base243, route_key, energy bounds)
is similarity machinery, never cryptography. 16-hex ``close`` values are
display/index aliases (64-bit, ~2^32 birthday bound); chains and any
cross-boundary authentication use the full 256-bit digest, constant-time
comparison, and HMAC-SHA256 (symmetric) or Ed25519 / ML-DSA-65
(asymmetric, gated, not wired) -- never parity oracles on secret material
(nonce parity leakage -> Hidden Number Problem key recovery).

Profiles diversify JuniorMCE (Mesh x Compute x Envelope) by boundary:
  local_loopback  peers=0, 127.0.0.1; close16 alias ok for tamper display,
                  close_256 stored; no auth primitive claimed.
  fleet_bundle    VM/USB/fleet bundle crossing; full256 required, HMAC
                  required for untrusted acceptance, alias display-only.
  network_sync    socket=false today (gated); full256 + signature required
                  before any peer sync is ever enabled.
  secret_material keys/nonces/MAC tags: no ternary quantization, no parity
                  or energy branch, constant-time compare only.
No key material is stored, generated, or logged here; callers supply keys
from their own custody. ml_kem stays False (KEM != signature; ML-DSA-65
is a separate gated decision, not enabled by this module).
"""
from __future__ import annotations
import hashlib, hmac, math, stat
from .core import PROTOCOL, RATE, BIND, FLAGS, canonical_close_256

PROFILES = {
    "local_loopback": {
        "boundary": "none: 127.0.0.1 peers=0 socket=false",
        "close_bits_required": 256, "close16_role": "display_alias_only",
        "auth": "none_claimed", "parity_on_secret": False,
        "ternary_as_key": False, "constant_time_compare": True},
    "fleet_bundle": {
        "boundary": "VM/USB/fleet artifact crossing",
        "close_bits_required": 256, "close16_role": "display_alias_only",
        "auth": "hmac_sha256_required_for_untrusted_acceptance",
        "parity_on_secret": False, "ternary_as_key": False,
        "constant_time_compare": True},
    "network_sync": {
        "boundary": "peer/network (gated off: socket=false)",
        "close_bits_required": 256, "close16_role": "display_alias_only",
        "auth": "ed25519_or_ml_dsa_65_required_before_enable",
        "parity_on_secret": False, "ternary_as_key": False,
        "constant_time_compare": True},
    "secret_material": {
        "boundary": "keys/nonces/MAC tags",
        "close_bits_required": 256, "close16_role": "forbidden_for_auth",
        "auth": "constant_time_only_no_parity_oracle",
        "parity_on_secret": False, "ternary_as_key": False,
        "constant_time_compare": True},
}
_FORBIDDEN_KEY_SOURCES = {"i2s", "i2_s", "base243", "bitcos", "route_key",
                          "ternary", "trit", "junior_absmean", "energy"}


def truncation_risk(bits):
    """Birthday bound for a truncated hash close. Pure arithmetic."""
    bits = int(bits)
    if bits <= 0:
        raise ValueError("bits must be positive")
    hashes_50 = 1.1774100225154747 * (2.0 ** (bits / 2.0))
    verdict = ("local_tamper_display_only" if bits <= 64 else
               "non_adversarial_id_only" if bits <= 128 else
               "full_strength" if bits >= 256 else "below_full_strength")
    return {"bits": bits, "birthday_bound_log2": bits / 2.0,
            "hashes_for_50pct_collision": hashes_50,
            "hashes_for_50pct_log10": math.log10(hashes_50),
            "verdict": verdict}


def _check_key(key, key_source="operator_custody"):
    if str(key_source).lower() in _FORBIDDEN_KEY_SOURCES:
        raise ValueError(f"ternary/parity material forbidden as key: {key_source}")
    if not isinstance(key, (bytes, bytearray)) or len(key) < 32:
        raise ValueError("HMAC key must be >=32 bytes from operator custody")
    if len(set(bytes(key))) < 8:
        raise ValueError("HMAC key entropy too low (near-constant bytes)")
    return bytes(key)


def hmac_sign(payload, key, context="fleet_bundle", key_source="operator_custody"):
    """HMAC-SHA256 over domain-separated payload. Key never returned/logged."""
    k = _check_key(key, key_source)
    msg = b"goldend-hmac-v1\x00" + str(context).encode() + b"\x00" + bytes(payload)
    return {"alg": "HMAC-SHA256", "context": str(context),
            "tag": hmac.new(k, msg, hashlib.sha256).hexdigest(),
            "payload_sha256": hashlib.sha256(bytes(payload)).hexdigest()}


def hmac_verify(payload, key, tag, context="fleet_bundle",
                key_source="operator_custody"):
    """Constant-time verify; malformed tag/key -> False, never repaired."""
    try:
        expected = hmac_sign(payload, key, context, key_source)["tag"]
    except (ValueError, TypeError):
        return False
    return isinstance(tag, str) and hmac.compare_digest(expected, tag.lower())


def verify_close_256(prev, pack, note, close_256):
    """Constant-time full-digest receipt verification (never the 16 alias)."""
    if not isinstance(close_256, str) or len(close_256) != 64:
        return False
    return hmac.compare_digest(canonical_close_256(prev, pack, note),
                               close_256.lower())


def classify_surface(*, crosses_boundary=False, peers=0, bind=BIND,
                     auth_close_bits=256, parity_on_secret=False,
                     ternary_as_key=False, auth_method="none"):
    """Assign a security profile + violations for a surface description."""
    violations = []
    if parity_on_secret:
        violations.append("parity_oracle_on_secret_material: nonce/key "
                          "parity leakage enables lattice key recovery")
    if ternary_as_key:
        violations.append("ternary_similarity_material_as_key_or_address: "
                          "I2_S/base243/route_key have no avalanche/entropy")
    if bind != BIND:
        violations.append(f"non_loopback_bind:{bind}")
    if crosses_boundary or peers:
        profile = "network_sync" if peers else "fleet_bundle"
        if auth_close_bits < 256:
            violations.append(
                f"truncated_close_{auth_close_bits}bit_used_for_"
                "cross_boundary_auth: forgeable at birthday bound")
        if auth_method in ("none", "parity", "unkeyed_hash"):
            violations.append(f"cross_boundary_auth_method_{auth_method}_"
                              "insufficient: require HMAC-SHA256 or signature")
    else:
        profile = "local_loopback"
        if auth_close_bits < 256:
            violations.append("truncated_close_auth_local_only: alias is "
                              "display/tamper-evidence, not authentication")
    return {"profile": profile, "ok": not violations,
            "violations": violations, "spec": dict(PROFILES[profile])}


_LINK_KINDS = {"symlink", "hardlink", "link", "lnk", "sym"}
_SPECIAL_KINDS = {"device", "char", "block", "fifo", "chr", "blk"}


def archive_member_violations(members):
    """Extraction-safety audit for fleet_bundle archives (stage119).

    Pure metadata check, never extracts: a bundle crossing a boundary
    must not be able to write outside its target tree or plant links /
    special files / privilege bits on the receiving side. ``members``
    is an iterable of names or dicts {name, kind, mode, linkname}.
    Returns every violation found (category:name); ok only if none.
    """
    violations, seen, seen_folded, checked = [], set(), {}, 0
    for m in members:
        if isinstance(m, str):
            m = {"name": m}
        name = str(m.get("name", ""))
        kind = str(m.get("kind", m.get("type", "file"))).lower()
        mode = m.get("mode")
        checked += 1
        if not name or "\x00" in name:
            violations.append(f"empty_or_nul_name:{name!r}"); continue
        if name in seen:
            violations.append(f"duplicate_name:{name}")
        elif name.casefold() in seen_folded:
            # Stage128: APFS/NTFS extraction would collide
            # A.py with a.py; exact-duplicate check alone
            # misses the overwrite on the receiving side.
            violations.append(f"casefold_duplicate_name:{name}")
        seen.add(name); seen_folded.setdefault(name.casefold(), name)
        if name.startswith(("/", "\\")) or (len(name) > 1
                                            and name[1] == ":"
                                            and name[0].isalpha()):
            violations.append(f"absolute_path:{name}")
        parts = name.replace("\\", "/").split("/")
        if ".." in parts:
            violations.append(f"parent_traversal:{name}")
        if "\\" in name:
            violations.append(f"backslash_separator:{name}")
        if kind in _LINK_KINDS or m.get("linkname"):
            violations.append(f"link_member:{name}")
        if kind in _SPECIAL_KINDS:
            violations.append(f"special_file:{name}")
        if isinstance(mode, int):
            # Stage128: zip external_attr carries the unix
            # file type in mode; a symlink (0o120755) or fifo
            # (0o010644) with kind omitted passed clean before.
            if stat.S_ISLNK(mode):
                violations.append(f"link_member_mode:{name}")
            elif stat.S_ISCHR(mode) or stat.S_ISBLK(mode) \
                    or stat.S_ISFIFO(mode) or stat.S_ISSOCK(mode):
                violations.append(f"special_file_mode:{name}")
            if mode & 0o6000:
                violations.append(f"setuid_setgid_mode:{name}")
            if mode & 0o002:
                violations.append(f"world_writable_mode:{name}")
    return {"ok": not violations, "checked": checked,
            "violations": violations,
            "rule": "fleet_bundle archives: relative names only, no "
                    "traversal/links (kind or mode type)/special files/"
                    "setuid/world-writable/casefold duplicates"}


def security_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "profiles": {k: dict(v) for k, v in PROFILES.items()},
            "close16": truncation_risk(64), "close_256": truncation_risk(256),
            "chain_rule": "chain_and_authenticate_on_close_256; close16_display_alias",
            "hmac": "HMAC-SHA256 constant-time, operator-custody key >=32B, no key stored",
            "signatures": "Ed25519/ML-DSA-65 gated_not_wired; ml_kem=false",
            "parity_rule": "never parity/ternary/energy branch on secret material",
            "watts_measured": False}


__all__ = ["PROFILES", "truncation_risk", "hmac_sign", "hmac_verify",
           "verify_close_256", "classify_surface",
           "archive_member_violations", "security_status"]
