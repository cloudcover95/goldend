# SPDX-License-Identifier: MIT
"""Stage119 (unpackaged): JuniorLand terrain phase robustness.

Guard v4 pre: pack118 close ea9f9de22b70a1f6 DRIVE_VERIFIED landed;
pack build only via pack-chain token, this lane staged unpackaged.
No email/commits/pushes. Trit only, no SVD. Goldend
goldend-osai-omega/1 rate0.05 loopback127.0.0.1 flags
mint/socket/fetch/model_pull/ue5_launch/ml_kem=false,
registry28/22 pin:live Land26/Sea27/goldend28, composite slot=None
probe-only, gate-320 held, GOPS wall base-243, JEPA SIGReg,
watts_measured=false x86. Physics/balance unchanged.

Measured 2026-12-29 (bench/land_phase119_bench.py,
bench/results/land_phase119.json close 7c87b46e37ecd5a5, 2.843s,
384 runs): full 116 grid amp{0,0.6,1.2,2.4,4.8,9.6} x
wl{10,20,40,80} x 16 heightfield-translation phases
{0,wl/4,wl/2,3wl/4}^2, same start/zone/controller/score,
3600-tick cap. Phase(0,0) reproduces 116 capture/score/slip
24/24 exact; koirig parity step_max_dev 0.0; versus land
484/513.1583 sea 561/427.9377; tournament coop 9/9; deterministic.

- Envelope trit (+1 all 16 phases capture / 0 some / -1 none):
  14/10/0 -- NO cell is phase-universally inoperable; every 116
  failure cell captures at some phase (4.8/20 8/16, 9.6/20 1/16
  capture1048, 9.6/40 1/16 capture541).
- Single-phase verdict misleads in 10/24 cells: phase-0 captures
  that fail other phases include amp1.2/wl10 12/16, 2.4/10 10/16,
  2.4/20 14/16, 4.8/10 5/16, 4.8/40 13/16, 9.6/10 2/16 (116
  "captures 629" = 12.5% of phases), 9.6/80 13/16; phase-0
  failures that capture elsewhere: 4.8/20, 9.6/20, 9.6/40.
- Phase-robust (+1) region: amp<=0.6 all wl; amp1.2 wl>=20;
  amp2.4 wl>=40; amp4.8 wl80 only. Capture fraction is the
  envelope metric; 116 operability trit is a phase-0 sample, not
  an L1 placement claim. Candidate only, not silent routing
  default; no physics change without Cloud word.
- Worst captured tick 1048 (9.6/20 sole phase) vs median of
  robust cells <=498: near-stall phases that do capture can take
  >2x baseline ticks -- capture fraction alone understates tail.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

# capture phases /16 per (amp, wl), phase grid {0,wl/4,wl/2,3wl/4}^2
CAPTURE_PHASES = {
    (0.0, 10): 16, (0.0, 20): 16, (0.0, 40): 16, (0.0, 80): 16,
    (0.6, 10): 16, (0.6, 20): 16, (0.6, 40): 16, (0.6, 80): 16,
    (1.2, 10): 12, (1.2, 20): 16, (1.2, 40): 16, (1.2, 80): 16,
    (2.4, 10): 10, (2.4, 20): 14, (2.4, 40): 16, (2.4, 80): 16,
    (4.8, 10): 5, (4.8, 20): 8, (4.8, 40): 13, (4.8, 80): 16,
    (9.6, 10): 2, (9.6, 20): 1, (9.6, 40): 1, (9.6, 80): 13,
}
PHASES_PER_CELL = 16
MISLEADING_CELLS = ("amp1.2_wl10", "amp2.4_wl10", "amp2.4_wl20",
                    "amp4.8_wl10", "amp4.8_wl20", "amp4.8_wl40",
                    "amp9.6_wl10", "amp9.6_wl20", "amp9.6_wl40",
                    "amp9.6_wl80")


def envelope_trit(capture_phases, phases=PHASES_PER_CELL):
    """+1 all phases capture, 0 some, -1 none. Counts, not a sample."""
    if not isinstance(capture_phases, int) or not isinstance(phases, int):
        raise ValueError("int phase counts required")
    if phases <= 0 or not 0 <= capture_phases <= phases:
        raise ValueError("0 <= capture_phases <= phases required")
    return 1 if capture_phases == phases else (0 if capture_phases else -1)


def capture_fraction(amp, wl):
    try:
        return CAPTURE_PHASES[(float(amp), int(wl))] / PHASES_PER_CELL
    except (KeyError, TypeError, ValueError):
        raise ValueError(f"unmeasured cell amp={amp} wl={wl}") from None


def land_phase119_status(prev="ea9f9de22b70a1f6"):
    note = ("land_phase119 envelope14/10/0 misleading10/24 "
            "9.6/10 2/16 4.8/20 8/16 phase0=116 24/24 koirig0.0")
    r = gaia_receipt(note, prev,
                     hashlib.sha256(note.encode()).hexdigest()[:32])
    env = [envelope_trit(n) for n in CAPTURE_PHASES.values()]
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 100, "stage": 119,
            "pack118_close": "ea9f9de22b70a1f6",
            "registry": "28 slots/22 pin:live Land26 Sea27 goldend28",
            "composite": "JuniorLandSea slot=None pin:probe-only",
            "bench_close": "7c87b46e37ecd5a5",
            "runs": 384, "phase0_matches_116_cells": 24,
            "envelope_trit_counts": {"+1": env.count(1), "0": env.count(0),
                                     "-1": env.count(-1)},
            "single_phase_misleading_cells": list(MISLEADING_CELLS),
            "capture_fraction_9p6_wl10": capture_fraction(9.6, 10),
            "capture_fraction_4p8_wl20": capture_fraction(4.8, 20),
            "worst_captured_tick": 1048,
            "versus_land": [484, 513.1583], "versus_sea": [561, 427.9377],
            "tournament_coop": [9, 9], "koirig_step_max_dev": 0.0,
            "physics_changed": False, "silent_default_change": False,
            "svd": False, "watts_measured": False,
            "receipt": r, "close": r["close"]}


def inference(prev="ea9f9de22b70a1f6"):
    return land_phase119_status(prev)
