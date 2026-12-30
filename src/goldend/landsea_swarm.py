# SPDX-License-Identifier: MIT
# Protocol: goldend-osai-omega/1
"""Land vs Sea protocol agent and equal-swarm workflow.

Uses EqualSwarmRouter. Land and Sea are Python domain peers.
The C trit kernel stays in goldend. No broker. No HID on equity.
"""
from __future__ import annotations

import hashlib
from typing import Any

from .agent_swarm_bus import EqualSwarmRouter, GoldendAgentEnvelope
from .protocol import FLAGS, PROTOCOL_ID, RATE

LAND_SEA_PEERS = (
    "land_hephaestus",
    "sea_poseidon",
    "shoreline_bridge",
    "trit_infer",
    "chronus_critic",
)


def run_landsea(task: str = "shoreline handoff") -> dict[str, Any]:
    router = EqualSwarmRouter(LAND_SEA_PEERS)
    round_ = router.run_consensus_round(task)
    land = GoldendAgentEnvelope("land_hephaestus", "land", task).seal()
    sea = GoldendAgentEnvelope("sea_poseidon", "sea", task, prev_close=land["close"]).seal()
    note = f"landsea_swarm land={land['close']} sea={sea['close']} rate={RATE}"
    close = hashlib.sha256(f"{PROTOCOL_ID}|{note}".encode()).hexdigest()[:16]
    return {
        "ok": True,
        "protocol": PROTOCOL_ID,
        "rate": RATE,
        "flags": dict(FLAGS),
        "peers": list(LAND_SEA_PEERS),
        "land_close": land["close"],
        "sea_close": sea["close"],
        "consensus_i2s": round_["consensus_i2s_hex"],
        "mean_ham_pq": round_["mean_peer_ham_pq"],
        "c_kernel_here": True,
        "land_is_c_kernel": False,
        "sea_is_c_kernel": False,
        "hid_on_equity": False,
        "model_pull": False,
        "note": note,
        "close": close,
    }


def selftest() -> dict[str, Any]:
    row = run_landsea()
    assert row["c_kernel_here"] is True
    assert row["land_is_c_kernel"] is False
    assert row["sea_is_c_kernel"] is False
    assert row["hid_on_equity"] is False
    assert row["flags"]["model_pull"] is False
    assert len(row["close"]) == 16
    return {"ok": True, "selftest": "PASS", "close": row["close"]}


if __name__ == "__main__":
    import json
    print(json.dumps(selftest(), indent=2))
