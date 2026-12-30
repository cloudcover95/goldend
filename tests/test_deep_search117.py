# SPDX-License-Identifier: MIT
import math,unittest
from goldend.ecosystem import MODULE_MAP
from goldend.deep_search117 import *
class TestDeepSearch117(unittest.TestCase):
    def test_status96(self):
        s=deep_search117_status();self.assertEqual(s["ecosystem_modules"],96)
        self.assertEqual(len(MODULE_MAP), 147);self.assertEqual(s["recovered_py_unique"],173)
    def test_entropy_mesh(self):
        self.assertEqual(shannon_entropy([1]*20),0.0)
        self.assertGreater(shannon_entropy(list(range(100))),2)
        p=[100+i*0.3+math.sin(i/5)*2 for i in range(260)]
        out=advanced_mesh(p);self.assertIn("PAPER",out["status"])
        self.assertTrue(0<=out["fairness"]<=100)
        self.assertEqual(advanced_mesh(p),out)  # deterministic
    def test_entropy_router(self):
        out=entropy_router([3,1,0,-1,-2],target_entropy=1.0)
        self.assertAlmostEqual(out["entropy"],1.0,places=3)
    def test_bit_linear_axis(self):
        self.assertIsInstance(bit_linear([1,-1,0.1],[2,3,4]),float)
        with self.assertRaises(ValueError): bit_linear([1,2],[1])
    def test_manifold_registry(self):
        r=ManifoldRegistry();r.register("freeman",lambda logits:abs(logits[0]))
        out=r.surprise([2,1]);self.assertEqual(out["total_surprise"],2.0)
    def test_adf_metals(self):
        import random;random.seed(1)
        stationary=[random.gauss(0,1) for _ in range(200)]
        self.assertTrue(adf_lite(stationary)["stationary_lite"])
        row=metals_ledger_row("GOLD",[100+i*0.1 for i in range(80)])
        self.assertEqual(row["asset"],"GOLD");self.assertTrue(row["paper"])
if __name__=="__main__":unittest.main()
