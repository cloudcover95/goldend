# SPDX-License-Identifier: MIT
import math, unittest
from goldend.ecosystem import MODULE_MAP
from goldend.rain_mesh117 import (droplet_from_series, mesh_score, rain,
    QuartzVault, bounded_projection, rain_mesh117_status, verdict, MEASURED)

class TestRainMesh117(unittest.TestCase):
    def test_status_ecosystem90(self):
        s = rain_mesh117_status()
        self.assertEqual(s["ecosystem_modules"], 96)
        self.assertEqual(len(MODULE_MAP), 138)
        self.assertFalse(s["flags"]["ue5_launch"]); self.assertFalse(s["watts_measured"])
        v = verdict(); self.assertFalse(v.pop("silent_default_change"))
        self.assertTrue(all(v.values()))
    def test_conservation_and_classes(self):
        nodes = {"a": [1]*64, "b": [-1]*64}
        drops = [{"trits": [1]*64, "label": "a"},
                 {"trits": [0]*64, "label": "a"},
                 {"trits": [1]*32 + [-1]*32, "label": "b"}]
        r = rain(drops, nodes)
        self.assertTrue(r["conservation_exact"])
        self.assertEqual(sum(r["counts"].values()), 3)
        self.assertEqual(r["counts"]["etched"], 1)
    def test_axis_contract(self):
        with self.assertRaises(ValueError):
            mesh_score([1]*7, {"a": [1]*64})
        with self.assertRaises(ValueError):
            mesh_score([2]*64, {"a": [1]*64})
    def test_droplet_sign_separate_from_q(self):
        up = droplet_from_series([100 + i*0.5 for i in range(40)])
        down = droplet_from_series([120 - i*0.5 for i in range(40)])
        self.assertIn(up["sign_channel"], (-1, 0, 1))
        self.assertTrue(0.0 <= up["magnitude_channel"] <= 1.0)
        self.assertEqual(len(up["trits"]), 7)
    def test_quartz_wrap_no_loss(self):
        v = QuartzVault(capacity=5)
        for i in range(7):
            self.assertTrue(v.etch(i, i, 1.0, 0.9, 0.0))
        rows = v.read()
        self.assertEqual([r["node"] for r in rows], [2, 3, 4, 5, 6])
        self.assertEqual(v.filled, 5); self.assertEqual(v.generation, 1)
        with self.assertRaises(ValueError):
            v.etch(9, 9, 1.0, float("inf"), 0.0)
        self.assertFalse(v.etch(9, 9, 1.0, 0.4, 0.0))
    def test_bounded_projection(self):
        self.assertLessEqual(bounded_projection(100, 0.1, 1.0, 0.0, 365),
                             100 * math.e + 1e-9)
        with self.assertRaises(ValueError):
            bounded_projection(100, 0.1, 1.0, -1.0, 365)
    def test_measured(self):
        self.assertEqual(MEASURED["etched"] + MEASURED["photon"]
                         + MEASURED["passed"], MEASURED["droplets"])
if __name__ == "__main__":
    unittest.main()
