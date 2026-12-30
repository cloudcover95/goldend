# SPDX-License-Identifier: MIT
"""Stage116 dual-parity116: RTF JH_dualpairtym4testdatav000 reconciled.
CORRECTION m4_dual_receipt116: "unrun/no new M4" label below WRONG --
Suite B was M4-measured arm64 (22.75us, 69.29x in-process Python L0);
see goldend/m4_dual_receipt116.py. x86 quality verdict here stands.

RTF contains NO new M4 measurements: two proposal scripts
(bench_distance_opt, memsys_fetch_sandbox) + duplicate M4 bench v2
tail (raw17.4us 78x, dict90%+, sustained21.2-21.5GOPS, gate-320
flood1027, all codified m4_bench_v2_116). Phoenix x86 bench on local
real corpus5445x64 z0.3231 E20-58 (bench dual_parity116 close
58017a3f28a65b31):
 key=20dot-9U exact; sparse disjoint Eq=Er=15 key=-270 passes -320
 (FP class real, 0 occurrences in dense real corpus queries);
 J=dot/U disjoint=0, J(-q,-r)=+J, J(q,-r)=-J, |J|=1 iff r=+-q (U>0),
 zero-FN energy window exact but scans 5445/5445 at tau1/4+7/20,
 5443.7 at 1/2, 3643.4 at 17/20 (dense corpus, bucket ~no skip).
 Noisy-target64: drop.14 legacy/tan/sym R1=1.0 cos0.9531;
 drop.30 legacy0.9062>tan/cos0.8906>sym0.8594;
 drop.45 legacy/tan0.6094>cos0.5156>sym0.4688.
 Same-domain P@8 sym0.5346>legacy0.5154>tan0.5115>cos0.5096.
 Hits25q legacy-320 2029 (local queries; M4 1027 different query set,
 not comparable), tan1/4 996.44, tan7/20 422.2, cos1/4 1690.28.
 C dual_parity_dim64 scalar parity exact x86, flip row-id exact,
 NEON 4-row vpadd byte-sim exact1000 (M4 wall unmeasured).
 Fetch cull real pointers: land2048 kept9/vault15, sea768 kept5/19.
Verdict: tanimoto NOT quality replacement; parallel dual-parity lane
(flip-id, disjoint-zero, scale-invariance) in engine v1.3.0;
legacy key/gate-320 canonical held, no silent flip. Registry28/22
Land26 Sea27 goldend28, rate0.05 loopback flags false, trit-only
no SVD, watts_measured=false. NO email/commits/pushes.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

MEASURED = {
 "label": "phoenix_x86_real_corpus_not_m4; rtf_no_new_m4_numbers",
 "rows": 5445, "dim": 64, "z": 0.3231, "energy": [20, 58, 43.32],
 "sparse_disjoint_key": -270, "disjoint_hits_m320_avg25q": 0.0,
 "hits_avg25q": {"legacy_m320": 2029.0, "legacy_m160": 581.52,
                 "tan_025": 996.44, "tan_035": 422.2, "cos_025": 1690.28},
 "window_scanned": {"1/4": 5445, "7/20": 5445, "1/2": 5443.7,
                    "17/20": 3643.4},
 "noisy_r1": {"drop14": {"legacy": 1.0, "tanimoto": 1.0, "cosine": 0.9531},
              "drop30": {"legacy": 0.9062, "tanimoto": 0.8906},
              "drop45": {"legacy": 0.6094, "tanimoto": 0.6094}},
 "same_domain_p8": {"sym": 0.5346, "legacy": 0.5154,
                    "tanimoto": 0.5115, "cosine": 0.5096},
 "c_parity_exact": True, "neon_byte_sim_exact": True,
 "m4_wall_measured": False, "gate_adopted": -320,
 "close": "58017a3f28a65b31",
 "close_256": "58017a3f28a65b31f7d3e9a5432c824f00f71d7842101bafb0f477269b59cd04"}

def verdict():
    return {"rtf_no_new_m4_numbers": True,
            "tanimoto_parallel_candidate_not_replacement": True,
            "legacy_quality_held": True, "gate_320_kept": True,
            "energy_bucket_skip_negligible_dense": True,
            "silent_default_change": False}

def dual_parity116_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 83,
            "stage": 116, "pack116": "stage_unpackaged",
            "domain": "dual-parity tanimoto J=dot/U flip-id disjoint-zero "
                      "energy-window engine1.3 parallel lane gate-320 held",
            "registry": {"slots": 28, "pin_live": 22, "land": 26,
                         "sea": 27, "goldend": 28},
            "measured": dict(MEASURED), "verdict": verdict(),
            "close": MEASURED["close"], "close_256": MEASURED["close_256"],
            "label": "phoenix x86 real corpus; M4 v2 held; trit only; no SVD",
            "watts_measured": False}

def inference(prev="0" * 16):
    s = dual_parity116_status()
    note = "dual_parity116 J=dot/U flip-id disjoint0 legacy-held gate-320"
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "receipt": r, "close": r["close"]}
