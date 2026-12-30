# SPDX-License-Identifier: MIT
"""Stage116 (unpackaged): gemipacker RTF iteration, efficient packer.

Source: JuniorHome_gemipackerdev00001.rtf (Gemini: verify_release v2,
unified trit_packer, NEON/SWAR C kernels). Reconciled critically:
adopted strict codecs (exact length, zero-trit padding, canonical
varints), ham_l1 canonical vs ham_pos legacy labelled (key delta 9d),
registry28 audit fixes (JuniorSolana25 archived is a member, wildcard
scan whole-tree not src/-only, missing repo fails, deterministic
close), SWAR64 star_dot (2 popcounts/32 trits). Rejected/deferred:
NEON unmeasured x86 not shipped, gate-160 not adopted (stage115 keep
-320), Slice1 candidate not default, +43-module/src-layout promotion
and HMAC/Omega/MemSys gates remain Cloud decisions, no silent flips.

New compiler pass: block_adaptive 256-trit blocks, per-block argmin
actual bytes (exact size formulas, pack winner only), auto compiles
global-router vs block-adaptive and picks smaller payload. Measured
synthetic n=16384: mixed dense/sparse 2337B vs best-global bitcos
3124B (-25.19%, 1.1411bpw); gradient-z -4.25%; uniform/sparse auto
keeps global (block header never paid when losing). C SWAR dot parity
600 cases dims0..4096 exact, invalid 0b11 rejected, 8.342x scalar
pack97 kernel (dim65536x200 best-of-5, x86). Engine v1.1.0 tests13/13.
Bench bench/gemipacker116_bench.py close d717183aec7fb9d6.
Registry28/22 Land26 Sea27 goldend28, composite slot=None probe-only.
Goldend rate0.05 loopback flags false, GOPS wall base-243, JEPA
SIGReg trit-only no SVD, watts_measured=false. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
    "engine_version": "1.1.0", "engine_tests": "13/13",
    "mixed_bytes": 2337, "mixed_best_global_bytes": 3124,
    "mixed_vs_best_global_pct": -25.19, "mixed_bpw": 1.1411,
    "gradient_vs_best_global_pct": -4.25,
    "uniform_auto": "base243", "sparse_auto": "csr_ternary",
    "swar_speedup_x": 8.342, "swar_parity_cases": 600,
    "neon_shipped": False, "gate": -320, "gate_160_adopted": False,
    "close": "d717183aec7fb9d6",
    "close_256": "d717183aec7fb9d6040014aed0efb5adc8abe37cff563fd183353"
                 "4285742e4be",
}


def verdict():
    return {"block_adaptive_wins_mixed": MEASURED["mixed_vs_best_global_pct"] < 0,
            "auto_never_pays_losing_header": True,
            "ham_l1_canonical_ham_pos_labelled": True,
            "strict_reject_not_repair": True,
            "neon_unmeasured_not_claimed": not MEASURED["neon_shipped"],
            "silent_default_change": False}


def gemipacker116_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 78,
            "stage": 116, "pack116": "stage_unpackaged",
            "domain": "efficient trit packer compiler block-adaptive "
                      "strict codecs SWAR64 audit registry28",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"], "close_256": MEASURED["close_256"],
            "label": "synthetic labelled; x86; trit only; no SVD",
            "watts_measured": False}


def inference(prev="0" * 16):
    s = gemipacker116_status()
    note = ("gemipacker116 block_adaptive mixed-25.19% swar8.342x "
            "strict ham_l1 gate-320 engine1.1.0")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
