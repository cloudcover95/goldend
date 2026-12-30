# SPDX-License-Identifier: MIT
import importlib.util, math, os, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend.stock import (CAP_C, MAX_NOTIONAL, STOCK_PROTOCOL, evaluate,
                           inference, returns_to_trits, stock_adapter)
from goldend.core import verify_row

RET = [0.02, -0.01, 0.03, 0.005, -0.02, 0.04, 0.01, -0.005]
HOME = Path.home() / "workspace/juniorcloud/repos"

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m

class Stock(unittest.TestCase):
    def test_adapter_math(self):
        r = stock_adapter(RET)
        self.assertEqual(r["trits"], [1, -1, 1, 0, -1, 1, 1, 0])
        self.assertEqual(r["score"], 0.25); self.assertEqual(r["side"], "buy")
        self.assertEqual(r["notional_c"], 6250); self.assertLessEqual(r["notional_c"], CAP_C)
        self.assertTrue(r["paper_only"]); self.assertFalse(r["broker"])
        self.assertTrue(r["gate"]["pass"])
        self.assertFalse(r["kill_switch_test"]["pass"])
        self.assertEqual(r["kill_switch_test"]["reason"], "kill_switch_engaged")

    def test_parity_juniorllm_adapter(self):
        p = HOME / "JuniorHome/ports/osai/juniorllm/engine.py"
        if not p.exists(): self.skipTest("JuniorHome absent")
        sys.path.insert(0, str(HOME / "JuniorHome"))  # web3node_adapter import
        ref = load("engine_ref", p).stock_adapter(RET)
        r = stock_adapter(RET)
        for k in ("trits", "score", "side", "notional_c", "cap_c",
                  "paper_only", "broker"):
            self.assertEqual(r[k], ref[k], k)
        self.assertEqual(r["gate"], ref["gate"])
        self.assertEqual(r["kill_switch_test"], ref["kill_switch_test"])
        self.assertEqual(r["i2s_hex"], ref["adapter"]["gaia_hex"])
        self.assertEqual(r["i2s_hex_ms"], ref["adapter"]["ms_hex"])

    def test_parity_local_paper_gate(self):
        p = HOME / "JuniorStock/src/juniorstock/gate/local_paper.py"
        if not p.exists(): self.skipTest("JuniorStock absent")
        ref = load("local_paper_ref", p)
        cases = [("TEST", "buy", 0.625, 100.0, {}),
                 ("TEST", "sell", 300.0, 100.0, {}),
                 ("TEST", "buy", float("nan"), 100.0, {}),
                 ("TEST", "buy", 1.0, float("inf"), {}),
                 ("TEST", "hold", 1.0, 100.0, {}),
                 ("TEST", "long", 1.0, 100.0, {"kill_switch": True})]
        for t, s, q, pr, kw in cases:
            self.assertEqual(evaluate(t, s, q, pr, **kw),
                             ref.evaluate(t, s, q, pr, **kw), (s, q, pr, kw))
        self.assertEqual(MAX_NOTIONAL, ref.MAX_NOTIONAL)

    def test_kill_env_and_quant_lock(self):
        os.environ["JUNIORSTOCK_KILL_SWITCH"] = "1"
        try: self.assertEqual(evaluate("T", "buy", 1, 1)["reason"],
                              "kill_switch_engaged")
        finally: del os.environ["JUNIORSTOCK_KILL_SWITCH"]
        r = stock_adapter(RET, hhmm="07:30")
        self.assertTrue(r["quant_locked"]); self.assertEqual(r["gate"]["reason"], "quant_lock")
        self.assertFalse(stock_adapter(RET, hhmm="09:05")["quant_locked"])
        with self.assertRaises(ValueError): stock_adapter(RET, hhmm="7:30")

    def test_hold_and_nonfinite(self):
        r = stock_adapter([0.001, -0.001])
        self.assertEqual(r["side"], "hold"); self.assertIsNone(r["gate"])
        with self.assertRaises(ValueError): returns_to_trits([0.01, math.nan])

    def test_inference_receipt(self):
        r = inference(RET)
        self.assertEqual(r["protocol"], "goldend-osai-omega/1")
        self.assertEqual(r["rate"], 0.05); self.assertEqual(r["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in r["flags"].items() if k != "svd_removed"))
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertTrue(verify_row(r["receipt"]))
        self.assertEqual(STOCK_PROTOCOL["cap_c"], 25000)
        self.assertEqual(STOCK_PROTOCOL["max_notional"], 25000.0)

if __name__ == "__main__":
    unittest.main()
