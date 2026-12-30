import copy, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend.constellation import (PINNED, validate_pin_mce,
    run_climbs_freight, assert_clean_path, assert_loopback)
from goldend.context_culler import cull_context, cull_response, chunk_semantic
from goldend.ecosystem import audit

CAT = {"HOLD-SLOPER-24": {"name": "urethane sloper holds 24 pack",
                           "stock_count": 10, "unit_price": 89.0},
       "CHALK-BULK": {"name": "bulk chalk bag refill",
                      "stock_count": 5, "unit_price": 19.0},
       "SHOE-RENTAL-42": {"name": "rental climbing shoes size 42",
                          "stock_count": 3, "unit_price": 59.0}}
FREIGHT = {"bol_file": "vault/bol/pallet1.pdf", "pallet_volume_m3": 1.2,
           "warehouse_bin_capacity_m3": 4.0,
           "lines": [{"vendor_id": "acme", "sku_text": "HOLD-SLOPER-24 urethane sloper holds 24 pack",
                      "qty": 4, "unit_cost": 70.0},
                     {"vendor_id": "acme", "sku_text": "CHALK-BULK bulk chalk bag refill",
                      "qty": 10, "unit_cost": 12.0}]}

class Constellation(unittest.TestCase):
    def test_registry28_slots(self):
        self.assertEqual(len(PINNED), 28)
        self.assertEqual(PINNED["JuniorClimbs"][0], 9)
        self.assertEqual(PINNED["JuniorDrive"][0], 17)
        self.assertEqual(PINNED["JuniorSea"][0], 27)
        mce = validate_pin_mce()
        self.assertEqual(mce["registry"]["slots"], 28)
        self.assertFalse(mce["daemon_contacted"])
    def test_dry_run_rollback(self):
        cat, ven = copy.deepcopy(CAT), {}
        r = run_climbs_freight(FREIGHT, cat, ven)
        self.assertTrue(r["flagstaff_pass"], r["votes"])
        self.assertFalse(r["committed"]); self.assertTrue(r["rolled_back"])
        self.assertEqual(cat, CAT); self.assertEqual(ven, {})
        self.assertEqual(len(r["close_256"]), 64)
        self.assertEqual(len(r["hops"]), 9)
    def test_apply_commits(self):
        cat, ven = copy.deepcopy(CAT), {}
        r = run_climbs_freight(FREIGHT, cat, ven, apply=True)
        self.assertTrue(r["committed"])
        self.assertEqual(cat["HOLD-SLOPER-24"]["stock_count"], 14)
        self.assertIn("acme", ven)
    def test_quarantine_rollback(self):
        bad = copy.deepcopy(FREIGHT)
        bad["expected_lines"] = [{"sku_text": "x", "qty": 100}]
        cat = copy.deepcopy(CAT)
        r = run_climbs_freight(bad, cat, {}, apply=True)
        self.assertEqual(r["verdict"], "CAVITY_QUARANTINE")
        self.assertFalse(r["committed"]); self.assertEqual(cat, CAT)
    def test_thermal_shed_and_guards(self):
        mce = validate_pin_mce(temp_c=90)
        self.assertEqual(mce["thermal_state"], "SURVIVAL_TRACK_C")
        omega = [s for s in mce["stars"] if s["star_id"] == "omega_pallet_fit"][0]
        self.assertTrue(omega["skipped"])
        with self.assertRaises(ValueError): assert_clean_path("01_Legal/x")
        with self.assertRaises(ValueError): assert_loopback("http://0.0.0.0:8000")
    def test_ecosystem_mapped(self):
        a = audit(); self.assertTrue(a["aligned"], a)

class Culler(unittest.TestCase):
    def test_cull_vault_recall(self):
        chunks = ["trit packing base243 bitcos layout router energy prune",
                  "unrelated cooking recipe pasta tomato basil garlic oil",
                  "goldend flagstaff receipt close256 loopback rate protocol",
                  "another unrelated travel itinerary flight hotel beach"]
        r = cull_context("trit packing goldend flagstaff", chunks,
                         budget_tokens=60)
        self.assertTrue(r["prefix_stable"])
        self.assertTrue(r["verbatim_recall_exact"])
        self.assertLessEqual(r["tokens_est_kept"], 60)
        self.assertFalse(r["daemon_contacted"])
    def test_response_loop(self):
        b = ["the trit key equals eleven dot minus nine ham exactly",
             "the trit key equals eleven dot minus nine ham exactly",
             "final answer pack the layout by zero density"]
        r = cull_response(b)
        self.assertEqual(r["signal"], "STOP_REDUNDANT_LOOP")
        self.assertTrue(r["verbatim_recall_exact"])
    def test_chunk_semantic(self):
        self.assertEqual(len(chunk_semantic("a\n\n```py\nx=1\n```\n\nb")), 3)

if __name__ == "__main__":
    unittest.main()
