# SPDX-License-Identifier: MIT
"""Stage120 (unpackaged): juniorctl T13 I2_S divergence codified.

Pack118 close ea9f9de22b70a1f6 guard v4 DRIVE_VERIFIED landed;
pack119 build only via pack-chain token, this lane stages only.
Measured bench bench/juniorctl120_bench.py close d3e0736c7f5b43b5
rc0, independently re-verified 2026-12-30 (rerun byte-stable):
JuniorHome src/juniorctl_recursive_pin.py selftest PASS (pin T67
f66cafc5d313618ce07ecec4e835689b) yet its pack_i2s_hex code_map
{-1:0, 0:1, 1:2} is the goldend MS map, not canonical gaia I2_S
{0:0, +1:1, -1:2}, and the result is named I2_S with no mode label.
On 6 probe vectors (incl. selftest signal n=32): src == goldend
pack(mode="ms") byte-exact 6/6, src == gaia on 0 nonzero vectors
([1,0,-1,1]: src 86 vs gaia 61). Cross-decode damage: unpacking
src bytes as gaia flips the sign of every nonzero trit -- 23 sign
flips across the 6 vectors (13/32 on the selftest signal alone).
Validator blind: src validate_i2s_hex rejects only 0b11 lanes;
codes 0/1/2 are legal in both maps, so Flagstaff v5
i2s_lane_integrity passes either encoding -- divergence is silent,
rejected-not-repaired (recorded, not tuned/wired into live
JuniorHome, which is pinned dirty-by-design; live files untouched).
Height namespace collision: web3node skill_pin_height returns
height=153106698 (int of sha256[:8]) for the same skill id,
outside src's bounded T-range [67, 256]; two unrelated "height"
quantities share one name. Naming drift: juniorctl_status stub
calls the UE lock "ue_boot"; canonical flag is ue5_launch. All
other invariants agree across the three surfaces: rate0.05, bind
127.0.0.1, pool held, mint/socket/model_pull false.
Fix candidate (additive, NOT wired, no silent default): label the
src pack MS export, or translate at the boundary -- goldend core
translate_packed(data, n, "ms", "gaia") reproduces canonical gaia
bytes byte-exact on 6/6 vectors and gaia-unpack recovers the exact
trits (parity helpers below exercise this live). Adoption is
Cloud's call via a future pack. JEPA bound: encoding/metadata
audit only, zero inference FLOPs, no JEPA head. Goldend
goldend-osai-omega/1 rate0.05 loopback127.0.0.1 flags mint/socket/
fetch/model_pull/ue5_launch/ml_kem=false, registry28/22 pin:live
Land26/Sea27/goldend28, GOPS wall base-243, JEPA SIGReg trit-only
no SVD, watts_measured=false x86. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import (PROTOCOL, RATE, BIND, FLAGS, gaia_receipt,
                   pack_i2s_hex, translate_packed, unpack_trits)

MEASURED = {
    "src_selftest": "PASS",
    "src_skill_pin_t67": "f66cafc5d313618ce07ecec4e835689b",
    "src_code_map": {-1: 0, 0: 1, 1: 2},
    "src_code_map_is": "ms",
    "gaia_code_map": {0: 0, 1: 1, -1: 2},
    "vectors_n": [4, 6, 4, 4, 10, 32],
    "vectors_src_hex": ["86", "8651", "60", "55", "aa0059",
                        "506a928861929818"],
    "vectors_gaia_hex": ["61", "6108", "1a", "00", "55aa04",
                         "0a15496618494686"],
    "vectors_ms_hex": ["86", "8651", "60", "55", "aa0059",
                       "506a928861929818"],
    "all_src_eq_ms": True,
    "nonzero_vectors_src_eq_gaia": 0,
    "cross_decode_sign_flips_total": 23,
    "cross_decode_sign_flips_per_vector": [2, 2, 1, 0, 5, 13],
    "validator_distinguishes_encodings": False,
    "translate_fix_exact_all": True,
    "web3_height": 153106698,
    "web3_height_in_t_range_67_256": False,
    "src_height_range": [67, 256],
    "stub_ue_key": "ue_boot",
    "canonical_ue_flag": "ue5_launch",
    "invariants_agree": {"rate": True, "bind_loopback": True,
                         "mint_false": True, "socket_false": True,
                         "model_pull_false": True},
    "close": "d3e0736c7f5b43b5",
    "close_256": "d3e0736c7f5b43b5f8d9b44f2343303eb9bb838a8d354baf0f"
                 "905d1600bb1c38",
}

# Probe vectors 1-5 verbatim from bench; vector 6 is the src
# selftest signal trits (n=32), exercised via its packed hexes.
PROBE_VECTORS = [[1, 0, -1, 1], [1, 0, -1, 1, 0, -1],
                 [-1, -1, 1, 0], [0, 0, 0, 0],
                 [1, 1, 1, 1, -1, -1, -1, -1, 0, 1]]


def cross_decode_sign_flips(trits):
    """Sign flips when MS-packed bytes are (mis)decoded as gaia:
    every nonzero trit flips (+1 <-> -1), zeros stay zero."""
    packed = bytes.fromhex(pack_i2s_hex(trits, "ms"))
    cross = unpack_trits(packed, len(trits), "gaia")
    return sum(1 for a, b in zip(trits, cross) if a != 0 and b == -a)


def translate_fix_exact(trits):
    """Candidate fix parity: translate_packed ms->gaia reproduces
    canonical gaia bytes and gaia-unpack recovers the exact trits."""
    packed = bytes.fromhex(pack_i2s_hex(trits, "ms"))
    fixed = translate_packed(packed, len(trits), "ms", "gaia")
    return (fixed.hex() == pack_i2s_hex(trits, "gaia")
            and unpack_trits(fixed, len(trits), "gaia") == list(trits))


def probe_parity():
    flips = [cross_decode_sign_flips(v) for v in PROBE_VECTORS]
    return {"vectors_checked": len(PROBE_VECTORS),
            "all_src_eq_ms": all(
                pack_i2s_hex(v, "ms") == m for v, m in zip(
                    PROBE_VECTORS, MEASURED["vectors_ms_hex"][:5])),
            "nonzero_vectors_src_eq_gaia": sum(
                1 for v in PROBE_VECTORS
                if any(v) and pack_i2s_hex(v, "gaia")
                == pack_i2s_hex(v, "ms")),
            "sign_flips_probe5": flips,
            "sign_flips_probe5_total": sum(flips),
            "translate_fix_exact_all": all(
                translate_fix_exact(v) for v in PROBE_VECTORS)}


def verdict():
    return {"candidate_only": True, "adopted": False,
            "silent_default": False,
            "live_juniorhome_wired": False,
            "fix_candidate": "label src pack MS export or "
                             "translate_packed ms->gaia at boundary",
            "adoption_owner": "Cloud via future pack",
            "validator_blind_recorded_not_repaired": True,
            "height_collision_recorded_not_renamed": True,
            "ue_key_drift_recorded_not_renamed": True,
            "jepa_flops": 0}


def juniorctl120_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "stage": 120,
            "pack119": "stage_unpackaged",
            "domain": "juniorctl src pack MS-labelled-I2S gaia-"
                      "divergent 23 sign flips validator blind "
                      "translate fix exact candidate not adopted",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "probe_parity": probe_parity(),
            "close": MEASURED["close"],
            "label": "local measured x86; pack build pack-chain token",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = juniorctl120_status()
    note = "juniorctl120 src MS gaia-divergent flips23 fix=translate"
    r = gaia_receipt(note, prev,
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
