# SPDX-License-Identifier: MIT
import unittest
from goldend.parity_weight126 import (
    BUNDLE, MEASURED, SERIES, UNITS, bundle_vector, inference,
    loo_abstention, pack, parity_weight126_status, stability,
    unit_states, variance, verdict)
from goldend.ecosystem import MODULE_MAP, audit


def _snap(deploy_live=None, deploy_local=None, catalog_live=25):
    side = {"pin_slots": 28, "pin_live": 22,
            "pin_runtimes": {"os": 11, "vault": 4, "notes": 4,
                             "media": 3, "cad": 3, "stock": 3},
            "pin_image": {"lean": 6, "full": 20, "meta": 1,
                          "archive": 1},
            "catalog_repos": 28,
            "slot26_28_binding": {"26": "kernel/ui/envelope_parity.py",
                                  "27": "kernel/ui/envelope_parity.py",
                                  "28": "kernel/ui/envelope_parity.py"}}
    live = dict(side, catalog_repos=catalog_live,
                slot26_28_binding={"26": "bench/landsea/land_terrain.py",
                                   "27": "bench/landsea/sim.py",
                                   "28": "ports/goldend_compute_bus.py"},
                image={"lean": {"modules": 6},
                       "full": {"modules": 23},
                       "suite": {"modules": 23}},
                deployment_identity=deploy_live)
    local = dict(side, deployment_identity=deploy_local)
    return {"live": live, "local": local,
            "local_image": {"lean": {"modules": 6},
                            "full": {"modules": 26},
                            "suite": {"modules": 26}}}


class TestParityWeight126(unittest.TestCase):
    def test_unit_states_encoding(self):
        v = unit_states(_snap(deploy_live="JuniorGOOS"))
        self.assertEqual(len(v), 20)
        self.assertEqual(v, SERIES[116])
        self.assertEqual(unit_states(_snap()), SERIES[125])
        # absent on a side encodes 0, never a fabricated sign
        snap = _snap()
        del snap["live"]["pin_slots"]
        self.assertEqual(unit_states(snap)[0], 0)

    def test_series_and_stability(self):
        self.assertEqual(SERIES[116], SERIES[119])
        stab = stability()
        self.assertEqual(sum(1 for s in stab.values() if s == 1.0), 13)
        self.assertEqual(sum(1 for s in stab.values() if s == 0.0), 6)
        self.assertAlmostEqual(
            stab["deployment_identity:presence_parity"], 1 / 3)
        p = pack([stab[u] for u in UNITS])
        self.assertEqual(p["energy"], 13)
        self.assertEqual(p["trits"][:12], [1] * 12)
        self.assertEqual(p["trits"][12], 0)   # catalog:repos
        self.assertEqual(p["trits"][13], 1)   # image:lean_modules
        self.assertEqual(p["trits"][14:], [0] * 6)

    def test_bundle_constant(self):
        v = bundle_vector()
        self.assertEqual(len(v), 459)
        self.assertEqual(variance(v[:453]), 0.0)
        p = pack(v)
        self.assertEqual((p["energy"], p["active"], p["n"]),
                         (453, 453, 459))
        self.assertEqual(BUNDLE["drifted"], 0)

    def test_loo_abstention_degenerates(self):
        loo = loo_abstention()
        self.assertEqual(loo["coverage_pass"], "1/3")
        self.assertAlmostEqual(loo["116"]["weighted_agreement"],
                               13 / 13.5, places=6)
        self.assertTrue(loo["116"]["abstain"])
        self.assertTrue(loo["119"]["abstain"])
        self.assertTrue(loo["125"]["pass"])
        # persistently divergent units get weight exactly 0
        for stage in ("116", "119", "125"):
            self.assertIn("catalog:repos",
                          loo[stage]["zero_weight_units"])

    def test_measured_and_verdict(self):
        self.assertEqual(MEASURED["registry_variance"]["125"], 0.84)
        self.assertEqual(MEASURED["bundle_compared_variance"], 0.0)
        self.assertEqual(MEASURED["ham_pq_116_119"], 0)
        self.assertEqual(MEASURED["image_byte_delta_116_119"], 1865)
        self.assertEqual(
            MEASURED["image_byte_delta_119stored_125fresh"], 1638)
        self.assertFalse(MEASURED["scorer_mapping_exists"])
        self.assertEqual(MEASURED["close"], "b7b72ca9a212b909")
        self.assertTrue(MEASURED["close_256"].startswith(
            MEASURED["close"]))
        v = verdict()
        self.assertFalse(v["parity_usable_as_graded_weight_today"])
        self.assertTrue(v["parity_usable_as_binary_health_gate"])
        self.assertFalse(v["silent_default_change"])

    def test_status_invariants(self):
        s = parity_weight126_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertEqual(s["registry"], {"slots": 28, "pin_live": 22,
                                         "land": 26, "sea": 27,
                                         "goldend": 28})
        self.assertEqual(s["ecosystem_modules"], 149)
        self.assertFalse(s["watts_measured"])
        self.assertIn("parity_weight126", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 149)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 149)
        self.assertEqual(len(inference()["close"]), 16)


if __name__ == "__main__":
    unittest.main()
