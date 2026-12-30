# SPDX-License-Identifier: MIT
import unittest
from goldend.ecosystem import MODULE_MAP
from goldend.omni_legacy117 import *
class TestOmniLegacy117(unittest.TestCase):
    def test_status96(self):
        s=omni_legacy117_status(); self.assertEqual(s["ecosystem_modules"],96)
        self.assertEqual(len(MODULE_MAP), 139); self.assertFalse(s["flags"]["mint"])
    def test_robust_z(self):
        self.assertEqual(robust_z([1,1,1,1]),0.0)
        self.assertLess(robust_z([10,11,10,11,10,5]),0)
    def test_kinematics_forecast_bounded(self):
        p=[100+i*0.5+(i%3) for i in range(40)]
        k=kinematics(p); self.assertGreater(k["fold_coeff"],0)
        f=ar2_forecast(p,7); self.assertTrue(0.8*p[-1]<=f<=1.2*p[-1])
    def test_macro_trit_no_svd(self):
        out=macro_trit_energy([[0.01,-0.02,0.03],[-0.01,0.02,-0.03],[0.02,0.01,0.0]])
        self.assertFalse(out["svd"]); self.assertEqual(len(out["drifts"]),3)
    def test_oracle_gates_paper(self):
        self.assertEqual(oracle_call(-2.5,0.95,0.1)["tax_call"],"MINT_GATE_PAPER")
        self.assertEqual(oracle_call(1.6,0.1,0,True)["tax_call"],"OPTIMIZED_SELL_PAPER")
        self.assertEqual(oracle_call(0,0.1)["tax_call"],"WATCHING")
        self.assertFalse(oracle_call(-2.5,0.95,0.1)["mint"])
    def test_ghost_desync_hunter(self):
        self.assertTrue(ghosting(0.03)); self.assertFalse(ghosting(0.01))
        self.assertTrue(desync(100,94)); self.assertFalse(desync(100,99))
        ranked=hunter_rank([{"ticker":"B","robust_z":1,"q_mark":0.5},{"ticker":"A","robust_z":-2,"q_mark":0.5}])
        self.assertEqual(ranked[0]["ticker"],"A")
    def test_irm_defi(self):
        rates=irm_simulate([0.05,0.03],[0.99,0.70])
        self.assertGreater(rates[0],0.05); self.assertLess(rates[1],0.03)
        self.assertTrue(all(0<=r<=3 for r in rates))
        self.assertFalse(defi_disconnect([0.01,0.05,0.09],[0.7,0.9,0.99])["svd"])
    def test_inference(self):
        p=[100+i*0.4+(i%4) for i in range(40)]
        out=omni_inference(p,[1000+i*20 for i in range(40)])
        self.assertTrue(out["paper"]); self.assertEqual(set(out["horizons"]),{"96","672","2880"})
        self.assertTrue(0<out["gravity_well"]<=1)
if __name__=="__main__": unittest.main()
class TestProfitOracle(unittest.TestCase):
    def test_exact_logic(self):
        ms={"velocity":1,"acceleration":1,"projections":{"7d":{"velocity":1},"30d":{"velocity":1}}}
        out=profit_oracle(90,0,0,-2.5,ms)
        self.assertIn("ACCUMULATE",out["tax_strategy_call"])
        self.assertEqual(out["short_term_inference"],"Aggressive Bullish")
        self.assertEqual(profit_oracle(1,0,0,0,{})["tax_strategy_call"],"ENGINE_OFFLINE")
        ms2={"velocity":-1,"acceleration":-1,"projections":{}}
        self.assertIn("HARVEST",profit_oracle(90,100,10,0,ms2)["tax_strategy_call"])
        self.assertIn("TAKE PROFITS",profit_oracle(110,100,10,2,ms2)["tax_strategy_call"])
