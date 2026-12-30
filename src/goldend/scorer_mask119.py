# SPDX-License-Identifier: MIT
"""Stage119 (unpackaged): scorer mask hottest domain, delta-size rule.

Pack118 close ea9f9de22b70a1f6 guard v4 DRIVE_VERIFIED landed;
pack119 build only via pack-chain token, this lane stages only.
Exact rescore of pack118 snapshot (702 files) reproduces seal:
mask 111111 saturated, hottest kernel_engines -100, routes
kernel214 landsea138 ports124 web3 102 http90 brain34. Peaks
frozen 6/6 across packs116->117->118 (kernel-100 landsea-104
ports-135 http-197 brain/web3-202): cumulative peak=max monotone,
mask carries 0 slice-signal bits for three packs running.
Delta117->118 re-derived: 12 files, mask100100 gate-320, hottest
http_ui -237 (tda119 claim exact). Stage119 extras delta vs
pack118 (107 new/changed, self-excluded): hottest landsea_sim
-108, keys ports-166 kernel-184 web3-266 http-275 brain-306,
routes ports38 kernel24 landsea19 web3 18 http6 brain2, mask
111111 saturated again. Saturation vs delta size (20 seeded
orderings of the 107): saturation n min12 median45 max80; at
n=12 only 1/20 orderings saturated -- delta-size rule quantified:
delta mask readable only with its n, expect saturation by ~45.
Projected cumulative (pack118 + extras overlay, 765 files, repo
new/patches excluded): zero peak movement, hottest kernel -100;
pack119 seal keys predicted unchanged on extras evidence.
JEPA slice not triggered: hottest kernel cumulative / landsea
delta, brain_4b coldest (routes 2/107). Candidate additive not
wired: seal delta_domain_keys+delta_hottest_domain+delta_n;
gate-320 held, gate-160 test-only, no threshold retune, no
silent default. Bench bench/scorer_mask119_bench.py close
447a9631b57d4c87 rc0. Goldend rate0.05 loopback flags false,
registry28/22 Land26/Sea27/goldend28, GOPS wall base-243, JEPA
SIGReg trit-only no SVD, watts=false x86. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "pack118_close": "ea9f9de22b70a1f6", "pack118_files": 702,
    "mask": "111111", "mask_saturated": True,
    "hottest_domain": "kernel_engines",
    "domain_keys": {"http_ui": -197, "brain_4b": -202,
                    "ports_workflows": -135, "kernel_engines": -100,
                    "web3node": -202, "landsea_sim": -104},
    "routes": {"kernel_engines": 214, "landsea_sim": 138,
               "ports_workflows": 124, "web3node": 102,
               "http_ui": 90, "brain_4b": 34},
    "peaks_frozen_116_117_118_of_6": 6,
    "delta_117_118_files": 12, "delta_117_118_mask_gate320": "100100",
    "delta_117_118_hottest": "http_ui",
    "delta_files": 107, "delta_hottest_domain": "landsea_sim",
    "delta_domain_keys": {"http_ui": -275, "brain_4b": -306,
                          "ports_workflows": -166,
                          "kernel_engines": -184, "web3node": -266,
                          "landsea_sim": -108},
    "delta_routes": {"ports_workflows": 38, "kernel_engines": 24,
                     "landsea_sim": 19, "web3node": 18,
                     "http_ui": 6, "brain_4b": 2},
    "delta_mask_gate320": "111111",
    "saturation_n_min": 12, "saturation_n_median": 45.0,
    "saturation_n_max": 80, "saturation_trials": 20,
    "mask_at_n12_saturated_trials": 1,
    "projected_files": 765, "projected_peak_movement": {},
    "reproduction_exact": True,
    "close": "447a9631b57d4c87",
    "close_256": "447a9631b57d4c87767acde86753cca0fd17c78593d162fa"
                 "82c951d24b7bb2bb",
}


def verdict():
    return {"cumulative_mask_saturated": True,
            "cumulative_mask_slice_signal_bits": 0,
            "peaks_frozen_three_packs": True,
            "delta_size_rule_quantified": True,
            "delta_keys_discriminate": True,
            "jepa_slice_triggered": False,
            "candidate": "seal delta_domain_keys+delta_hottest_domain"
                         "+delta_n additive, gate-320 held",
            "silent_default_change": False, "gate_320_held": True}


def scorer_mask119_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "stage": 119,
            "pack119": "stage_unpackaged",
            "domain": "scorer mask hottest kernel_engines -100 "
                      "saturated 111111 peaks frozen 6/6 three packs "
                      "delta107 landsea -108 saturation median n45",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "ecosystem_modules": 108,
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"],
            "close_256": MEASURED["close_256"],
            "label": "local recomputed x86; pack build pack-chain token",
            "watts_measured": False}


def inference(prev="ea9f9de22b70a1f6"):
    s = scorer_mask119_status()
    note = "scorer_mask119 mask111111 kernel-100 delta107 landsea-108 sat45"
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
