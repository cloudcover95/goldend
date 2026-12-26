# SPDX-License-Identifier: MIT
"""Unit test suite for `goldend` protocol, packing, inference, swarm, and durable bus."""
from __future__ import annotations

import copy
import tempfile
import unittest
from pathlib import Path

from goldend.agent_swarm_bus import (
    BusStep,
    DurableTritBus,
    EqualSwarmRouter,
    GoldendAgentEnvelope,
    NonDeterministicReplayError,
    verify_t67_header_only_kinship,
)
from goldend.forward_infer import GoldendBPETokenizer, run_forward_inference_pipeline
from goldend.mcp_stdio import selftest as mcp_selftest
from goldend.protocol import ReceiptChain, assert_loopback_host
from goldend.trit_pack import batch_ternary_gemv, translate_i2s_rails, trit_delta_score_files, winsor_p95_absmean_pack


class TestGoldendSuite(unittest.TestCase):
    def test_loopback_and_flagstaff_tamper_detection(self) -> None:
        self.assertEqual(assert_loopback_host("127.0.0.1"), "127.0.0.1")
        with self.assertRaises(ValueError):
            assert_loopback_host("192.168.1.50")

        chain = ReceiptChain(domain="unit")
        chain.emit("step1", {"x": 1}, i2s_hex="24")
        chain.emit("step2", {"x": 2}, i2s_hex="24")
        self.assertTrue(chain.verify())
        bad = copy.deepcopy(chain)
        bad.entries[0]["payload"]["x"] = 999
        self.assertFalse(bad.verify())

    def test_i2s_rails_and_gemv_parity(self) -> None:
        pk = winsor_p95_absmean_pack([0.0, 1.0, -1.0, 0.0], mode="gaia", prefer_native=False)
        self.assertEqual(pk["i2s_hex"], "24")
        ms = translate_i2s_rails("24", n_trits=4, src="gaia", dst="ms")
        self.assertEqual(ms, "49")
        self.assertEqual(translate_i2s_rails(ms, n_trits=4, src="ms", dst="gaia"), "24")

        mat = [[1, 0, -1, 1] * 32, [-1, 1, 1, 0] * 32]
        q = [1, 1, -1, 0] * 32
        s0, _ = batch_ternary_gemv(mat, q, tier="T0")
        s1, _ = batch_ternary_gemv(mat, q, tier="T1")
        s2, _ = batch_ternary_gemv(mat, q, tier="auto")
        self.assertEqual(s0, s1)
        self.assertEqual(s1, s2)

    def test_bpe_lossless_and_ste_descent(self) -> None:
        samples = ["goldend protocol 127.0.0.1", "ternary i2s forward swarm"] * 3
        tok = GoldendBPETokenizer.train(samples, vocab_size=276)
        for s in samples:
            self.assertEqual(tok.decode(tok.encode(s)), s)
        inf = run_forward_inference_pipeline(max_new_tokens=6, ste_steps=4)
        self.assertTrue(inf["ste_improved"])
        self.assertEqual(inf["votes_passed"], 6)

    def test_t67_header_only_and_durable_bus_saga(self) -> None:
        ok_k = verify_t67_header_only_kinship("b" * 64, degree=16, removal=1)
        self.assertTrue(ok_k["ok"])
        bad_k = verify_t67_header_only_kinship("b" * 64, payload={"skill_body": "forbidden"})
        self.assertFalse(bad_k["ok"])

        env = GoldendAgentEnvelope("peer1", "land", "rover tick").seal()
        self.assertEqual(env["votes_passed"], 6)
        sw = EqualSwarmRouter().run_consensus_round("coordinate shoreline")
        self.assertTrue(sw["converged"])

        with tempfile.TemporaryDirectory() as td:
            bus = DurableTritBus(Path(td) / "t.sqlite3")
            try:
                undone: list[str] = []
                steps = [
                    BusStep("a", lambda _c: {"v": 1}, compensate_fn=lambda _c: (undone.append("a") or {})),
                    BusStep("b", lambda _c: {"v": 2}, compensate_fn=lambda _c: (undone.append("b") or {})),
                    BusStep("c_boom", lambda _c: (_ for _ in ()).throw(RuntimeError("fail"))),
                ]
                res = bus.execute_durable_pipeline("saga-1", steps)
                self.assertFalse(res["ok"])
                self.assertEqual(undone, ["b", "a"])

                ok_steps = [BusStep("x", lambda _c: {"v": 42})]
                bus.execute_durable_pipeline("rep-1", ok_steps)
                bus.conn.execute("UPDATE bus_events SET payload_json='{\"v\":99}' WHERE run_id='rep-1'")
                bus.conn.commit()
                with self.assertRaises(NonDeterministicReplayError):
                    bus.execute_durable_pipeline("rep-1", ok_steps)
            finally:
                bus.close()

    def test_delta_router_and_mcp_stdio(self) -> None:
        rep = trit_delta_score_files(
            {
                "src/goldend/forward_infer.py": b"bitnet b158 tq2 gguf rope rmsnorm swiglu ste forward token",
                "src/juniorsea/seacraft.py": b"sea craft buoyancy drag current poseidon stellation",
            }
        )
        self.assertEqual(len(rep["close"]), 16)
        mcp = mcp_selftest()
        self.assertEqual(mcp["selftest"], "PASS")


if __name__ == "__main__":
    unittest.main()
