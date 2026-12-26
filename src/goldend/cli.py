# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Command-Line Interface & End-to-End Self-Test for `goldend`."""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from .agent_swarm_bus import BusStep, DurableTritBus, EqualSwarmRouter
from .forward_infer import BitNetB158ForwardModel, ForwardConfig, inspect_gguf_header, run_forward_inference_pipeline, write_tq2_gguf
from .protocol import PROTOCOL_ID, RATE, ReceiptChain, canonical_close
from .trit_pack import batch_ternary_gemv, text_to_field_vector, translate_i2s_rails, unpack_i2s_hex, winsor_p95_absmean_pack


def selftest() -> Dict[str, Any]:
    # 1. Packing & rail parity
    vec = [0.0, 1.0, -1.0, 0.0, 0.9, -0.8, 0.01, 0.85]
    pk = winsor_p95_absmean_pack(vec, mode="gaia")
    assert pk["i2s_hex"].startswith("24"), pk
    ms_hx = translate_i2s_rails(pk["i2s_hex"], n_trits=8, src="gaia", dst="ms")
    assert ms_hx.startswith("49"), ms_hx
    assert translate_i2s_rails(ms_hx, n_trits=8, src="ms", dst="gaia") == pk["i2s_hex"]
    assert unpack_i2s_hex(pk["i2s_hex"], 4, mode="gaia") == [0, 1, -1, 0]

    # 2. T0 vs T1 vs T2 ternary GEMV exact parity
    mat = [[1, -1, 0, 1] * 16, [-1, -1, 1, 0] * 16, [0, 1, 1, -1] * 16]
    q = [1, 0, -1, 1] * 16
    s_t0, _ = batch_ternary_gemv(mat, q, tier="T0")
    s_t1, _ = batch_ternary_gemv(mat, q, tier="T1")
    s_auto, auto_tier = batch_ternary_gemv(mat, q, tier="auto")
    assert s_t0 == s_t1 == s_auto, (s_t0, s_t1, s_auto)

    # 3. Capable local forward inference + GGUF v3 TQ2_0 header inspection
    inf = run_forward_inference_pipeline(max_new_tokens=8, ste_steps=4)
    assert inf["ok"] and inf["ste_improved"] and inf["votes_passed"] == 6
    with tempfile.TemporaryDirectory() as td:
        gp = Path(td) / "micro.gguf"
        m = BitNetB158ForwardModel(ForwardConfig(vocab_size=264, dim=16, n_layers=1, n_heads=2, n_kv_heads=1, ffn_dim=32))
        write_tq2_gguf(gp, m)
        hdr = inspect_gguf_header(gp)
        assert hdr["magic"] == "GGUF" and hdr["version"] == 3 and hdr["model_pull"] is False

        # 4. Equal-swarm consensus + SQLite WAL durable bus zero-drift replay
        sw = EqualSwarmRouter().run_consensus_round("goldend cli selftest", prev_close=inf["close"])
        assert sw["ok"] and sw["converged"]
        bus = DurableTritBus(Path(td) / "bus.sqlite3")
        try:
            bus.submit_ring_frame("land_nav", "rover waypoint 1", domain="land")
            bus.submit_ring_frame("sea_pilot", "seacraft current 0.3", domain="sea")
            flushed = bus.flush_ring_to_wal("ring-01")
            assert flushed["flushed"] == 2 and flushed["parquet"] is False
            calls = {"n": 0}
            steps = [BusStep("handoff", lambda _c: (calls.__setitem__("n", calls["n"] + 1) or {"ok": True}))]
            p1 = bus.execute_durable_pipeline("wf-01", steps)
            p2 = bus.execute_durable_pipeline("wf-01", steps)
            assert p1["ok"] and p2["replay_ham_pq_drift"] == 0 and calls["n"] == 1
        finally:
            bus.close()

    chain = ReceiptChain(domain="goldend_cli")
    rec = chain.emit("selftest", {"gemv_tier": auto_tier, "infer_close": inf["close"], "swarm_close": sw["close"]}, i2s_hex=pk["i2s_hex"])
    assert chain.verify() is True
    note = f"receipt: goldend_cli selftest | tier={auto_tier} | infer={inf['close']} | swarm={sw['close']} | rate={RATE}"
    return {
        "protocol": PROTOCOL_ID,
        "selftest": "PASS",
        "gemv_tier": auto_tier,
        "forward_infer_close": inf["close"],
        "equal_swarm_close": sw["close"],
        "durable_bus_close": p1["tip_close"],
        "receipt_close": rec["close"],
        "close": canonical_close(rec["close"], pk["i2s_hex"], note),
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="goldend — Local-First Agent x Swarm x AGI Forward Trit Protocol")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--pack", type=str, default=None, help="Pack text to canonical 2-bit I2_S hex")
    ap.add_argument("--infer", type=str, default=None, help="Run local BitNet b1.58 forward inference on prompt")
    ap.add_argument("--swarm", type=str, default=None, help="Run 5-peer equal-swarm consensus on task")
    args = ap.parse_args(argv)
    if args.pack is not None:
        out: Dict[str, Any] = winsor_p95_absmean_pack(text_to_field_vector(args.pack, 32))
    elif args.infer is not None:
        out = run_forward_inference_pipeline(prompt=args.infer)
    elif args.swarm is not None:
        out = EqualSwarmRouter().run_consensus_round(args.swarm)
    else:
        out = selftest()
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
