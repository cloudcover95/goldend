# SPDX-License-Identifier: MIT
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend import deferred as d

class TestDeferred19(unittest.TestCase):
    def test_inventory_19(self):
        self.assertEqual(sum(len(v) for v in d.DEFERRED19.values()), 19)
        self.assertEqual([len(v) for v in d.DEFERRED19.values()], [3, 5, 4, 7])
    def test_palace_delta_predict(self):
        p = d.MemoryPalace()
        p.store("os", "k", "a", "alpha"); p.store("os", "k", "b", "beta")
        p.store("os", "k", "a", "alpha2")
        self.assertEqual(p.transition_counts["os/k/a"]["os/k/b"], 1)
        self.assertEqual(p.delta_etch("os", "k", "b", "beta")["status"], "skipped_unchanged")
        self.assertEqual(p.delta_etch("os", "k", "b", "beta2")["status"], "delta_etched")
        pred = p.predict_future_patterns("os/k/a")
        self.assertTrue(pred["predictions"])
        top = pred["predictions"][0]
        self.assertAlmostEqual(top["score"],
            round(0.65 * top["transition_prob"] +
                  0.35 * max(0.0, 1 - top["bit_drift_distance"] / 128.0), 6), places=5)
    def test_mce_and_header(self):
        ev = d.evaluate_land_vs_sea()
        self.assertTrue(ev["flagstaff_and_pass"]); self.assertEqual(ev["margin_ticks"], 77)
        self.assertFalse(d.evaluate_land_vs_sea(temp_c=90)["flagstaff_and_pass"])
        self.assertFalse(d.evaluate_land_vs_sea(et_hhmm="08:00")["flagstaff_and_pass"])
        self.assertTrue(d.t67_kinship_header_filter()["ok"])
        self.assertFalse(d.t67_kinship_header_filter(hdr="zz")["ok"])
        self.assertFalse(d.t67_kinship_header_filter(degree=8)["ok"])
        self.assertFalse(d.t67_kinship_header_filter(payload={"body": "x"})["ok"])
        self.assertFalse(d._mod("os.system")["ok"]); self.assertTrue(d._mod("goldend.deferred")["ok"])
        self.assertTrue(d.goldend_bus_selftest()["ok"])
        self.assertTrue(d.run_tripack_land_vs_sea()["ok"])
    def test_pieces_temporal(self):
        for fn in d.PIECES["piece:goldend-bus"].values():
            self.assertTrue(fn({})["ok"])
        steps = d.build_mce_land_vs_sea_goldend_steps()
        self.assertEqual([s["name"] for s in steps],
            ["t67_kinship_hdr_filter", "thermal_temp_duty_filter", "land_goldend_hephaestus",
             "sea_poseidon_stellations", "mce_land_vs_sea_arbitration", "goldend_osai_close_seal"])
        r1, r2 = d.run_temporal_steps(), d.run_temporal_steps()
        self.assertTrue(r1["ok"]); self.assertEqual(r1["tip"], r2["tip"])
        self.assertFalse(d.run_temporal_steps(temp_c_override=90)["ok"])
    def test_inference_generator_gate(self):
        out = d.inference()
        self.assertEqual(out["deferred_total"], 19); self.assertTrue(out["bus_ok"])
        self.assertTrue(out["temporal_ok"]); self.assertTrue(all(out["pieces_ok"].values()))
        self.assertFalse(d.inference(generator=lambda c: [1, 1, 1, 1])["accepted"])

if __name__ == "__main__":
    unittest.main()
