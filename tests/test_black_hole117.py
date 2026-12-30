# SPDX-License-Identifier: MIT
import math, unittest
from goldend.ecosystem import MODULE_MAP
from goldend.black_hole117 import (
    schwarzschild_radius, photon_sphere, isco, escape_velocity,
    gravitational_redshift, hawking_temperature, evaporation_rate,
    accretion_inflow, rocket_delta_v, rocket_meteor,
    black_hole_classify, black_hole_inference, black_hole117_status,
    verdict, MEASURED)

class TestBlackHole117(unittest.TestCase):
    def test_status_ecosystem91(self):
        s = black_hole117_status()
        self.assertEqual(s["ecosystem_modules"], 96)
        self.assertEqual(len(MODULE_MAP), 139)
        self.assertFalse(s["flags"]["ue5_launch"])
        v = verdict(); self.assertFalse(v.pop("silent_default_change"))
        self.assertFalse(v.pop("directive_wiring")); self.assertTrue(all(v.values()))
    def test_geometry(self):
        self.assertEqual(schwarzschild_radius(1.0), 2.0)
        self.assertEqual(photon_sphere(1.0), 3.0)
        self.assertEqual(isco(1.0), 6.0)
        self.assertAlmostEqual(escape_velocity(2.0, 1.0), 1.0)
    def test_redshift_abstains_at_horizon(self):
        self.assertIsNone(gravitational_redshift(2.0, 1.0))
        self.assertIsNone(gravitational_redshift(1.0, 1.0))
        self.assertGreater(gravitational_redshift(3.0, 1.0), 0.0)
    def test_hawking_evaporation_bounded(self):
        self.assertAlmostEqual(hawking_temperature(1.0), 1 / (8 * math.pi))
        self.assertEqual(evaporation_rate(0.1), -1.0)
        self.assertGreater(evaporation_rate(10.0), -1.0)
    def test_rocket(self):
        self.assertAlmostEqual(rocket_delta_v(2.0, 2.0, 1.0), 2 * math.log(2))
        with self.assertRaises(ValueError):
            rocket_delta_v(2.0, 1.0, 2.0)
        r = rocket_meteor()
        self.assertIn(r["class"], ("captured", "escaped", "orbit"))
    def test_classify_conservation_classes(self):
        cases = [black_hole_classify(5.0, 0.5, 1.0),
                 black_hole_classify(2.5, 0.5, 1.5),
                 black_hole_classify(1.0, 0.5, 2.5),
                 black_hole_classify(0.5, 0.5, 5.0),
                 black_hole_classify(0.1, 0.5, 10.0),
                 black_hole_classify(float("nan"), 0.5, 1.0)]
        self.assertEqual([c["class"] for c in cases],
                         ["singularity_abstain", "inside_horizon",
                          "photon_sphere", "accretion", "escaped",
                          "singularity_abstain"])
        self.assertEqual(cases[1]["signal"], 1)
        self.assertEqual(cases[2]["signal"], 0)
    def test_inference_paper(self):
        prices = [100 + i * 0.7 + (i % 5) for i in range(40)]
        out = black_hole_inference(prices, [1000 + i * 10 for i in range(40)])
        self.assertTrue(out["paper"])
        self.assertIn(out["black_hole"]["class"],
                      ("singularity_abstain", "inside_horizon",
                       "photon_sphere", "accretion", "escaped"))
    def test_accretion(self):
        self.assertEqual(accretion_inflow(2.0, 1.0), 1.0)
        with self.assertRaises(ValueError):
            accretion_inflow(1.0, -1.0)
    def test_measured(self):
        self.assertEqual(MEASURED["rows"], 1935)
        self.assertEqual(MEASURED["q_ge_085"], 0)
if __name__ == "__main__":
    unittest.main()
