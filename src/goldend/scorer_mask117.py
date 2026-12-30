# SPDX-License-Identifier: MIT
"""Stage117 (unpackaged): scorer mask hottest domain, delta keys.

Pack116 close 7c617788277c4253 guard v4 DRIVE_VERIFIED landed;
pack117 build only via pack-chain token, this lane stages only.
Exact rescore of pack116 snapshot (638 files) reproduces seal:
mask 111111 saturated, hottest kernel_engines -100, routes
kernel188 landsea124 ports113 web3 92 http87 brain34. Peaks
115->116: 5/6 frozen, only landsea -126->-104 (sea_crab116);
cumulative peak=max is monotone, mask carries 0 slice-signal bits.
Delta 115->116 (100 new/changed): hottest landsea_sim -104, keys
http-244 brain-262 ports-186 kernel-120 web3-257 landsea-104 --
but delta mask at gate-320 is ALSO 111111, so a delta mask bit is
falsified; delta keys/hottest discriminate, delta mask only at
test-only gate-160 (000101 vs cumulative 001101). Candidate
(additive, not wired): seal carries delta_domain_keys +
delta_hottest_domain; gate-320 held, no threshold retune, no
silent default. Bench bench/scorer_mask117_bench.py close
4c0afd6101b43a97 rc0. Goldend rate0.05 loopback flags false,
GOPS wall base-243, JEPA SIGReg trit-only no SVD, watts=false.
NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "pack116_close": "7c617788277c4253", "pack116_files": 638,
    "mask": "111111", "mask_saturated": True,
    "hottest_domain": "kernel_engines",
    "domain_keys": {"http_ui": -197, "brain_4b": -202,
                    "ports_workflows": -135, "kernel_engines": -100,
                    "web3node": -202, "landsea_sim": -104},
    "routes": {"kernel_engines": 188, "landsea_sim": 124,
               "ports_workflows": 113, "web3node": 92,
               "http_ui": 87, "brain_4b": 34},
    "peaks_frozen_115_to_116_of_6": 5,
    "peak_movement_115_to_116": {"landsea_sim": [-126, -104]},
    "delta_files": 100, "delta_hottest_domain": "landsea_sim",
    "delta_domain_keys": {"http_ui": -244, "brain_4b": -262,
                          "ports_workflows": -186,
                          "kernel_engines": -120, "web3node": -257,
                          "landsea_sim": -104},
    "delta_mask_gate320": "111111",
    "delta_mask_gate160_test_only": "000101",
    "cumulative_mask_gate160_test_only": "001101",
    "reproduction_exact": True,
    "close": "4c0afd6101b43a97",
    "close_256": "4c0afd6101b43a97b307c86a598a49b2e2223d99492da4b61"
                 "df6aee50a3ccc47",
}


def verdict():
    return {"cumulative_mask_saturated": True,
            "cumulative_mask_slice_signal_bits": 0,
            "delta_mask_candidate_falsified_gate320": True,
            "delta_keys_discriminate": True,
            "candidate": "seal delta_domain_keys+delta_hottest_domain "
                         "additive, gate-320 held",
            "silent_default_change": False, "gate_320_held": True}


def scorer_mask117_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "stage": 117,
            "pack117": "stage_unpackaged",
            "domain": "scorer mask hottest kernel_engines -100 "
                      "saturated 111111 delta landsea -104 "
                      "delta-mask falsified delta-keys candidate",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"],
            "close_256": MEASURED["close_256"],
            "label": "local recomputed x86; pack build pack-chain token",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = scorer_mask117_status()
    note = "scorer_mask117 mask111111 kernel-100 delta-landsea-104"
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
