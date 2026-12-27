# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
import unittest

from goldend.blackbox_mce_web3 import (
    DIHEDRAL_ARC_DEG,
    EXECUTION_LAYER,
    VIEWPORT_KEYS,
    compute_web3node_5viewports,
    evaluate_mce_envelope,
    log_phi_spectral_windows,
    omega_tensor_fold_to_32,
    padic_distance,
    verify_blackbox_bus,
    verify_blackbox_inference,
)


class TestBlackBoxMceWeb3(unittest.TestCase):
    def test_blackbox_inference_and_bus_determinism_and_tamper_veto(self) -> None:
        inf = verify_blackbox_inference(steps=1)
        self.assertTrue(inf["ok"])
        self.assertTrue(inf["deterministic"])
        self.assertTrue(inf["tamper_rejected"])
        self.assertTrue(inf["flagstaff_all_pass"])
        self.assertEqual(inf["execution_layer"], EXECUTION_LAYER)

        bus = verify_blackbox_bus()
        self.assertTrue(bus["ok"])
        self.assertTrue(bus["deterministic"])
        self.assertTrue(bus["tamper_rejected"])

    def test_web3node_5viewports_and_ultrametric_math(self) -> None:
        # p=3 ultrametric triangle inequality: d(a,c) <= max(d(a,b), d(b,c))
        self.assertEqual(padic_distance(9, 9, p=3), 0.0)
        self.assertAlmostEqual(padic_distance(0, 9, p=3), 1.0 / 9.0, places=6)
        self.assertLessEqual(padic_distance(1, 10, p=3), max(padic_distance(1, 4, p=3), padic_distance(4, 10, p=3)))

        folded = omega_tensor_fold_to_32([[1.0, -0.5, 0.25], [0.75, 0.1, -0.9]])
        self.assertEqual(len(folded), 32)
        bands = log_phi_spectral_windows(folded)
        self.assertEqual(set(bands.keys()), {"low_band", "mid_band", "high_band"})

        vp1 = compute_web3node_5viewports(folded)
        vp2 = compute_web3node_5viewports(folded)
        self.assertEqual(vp1["close"], vp2["close"])
        self.assertEqual(tuple(vp1["viewports"].keys()), VIEWPORT_KEYS)
        self.assertTrue(vp1["svd_removed"])
        self.assertTrue(vp1["paper_only"])
        self.assertFalse(vp1["mint"])
        self.assertAlmostEqual(vp1["dihedral_arc_deg"], DIHEDRAL_ARC_DEG, places=4)

    def test_mce_envelope_passes_nominal_and_rejects_bad_bind_or_mint(self) -> None:
        nom = evaluate_mce_envelope()
        self.assertTrue(nom["ok"])
        self.assertTrue(nom["mesh"]["ok"])
        self.assertTrue(nom["compute"]["ok"])
        self.assertTrue(nom["envelope"]["ok"])

        bad_bind = evaluate_mce_envelope(bind_host="0.0.0.0")
        self.assertFalse(bad_bind["ok"])
        self.assertFalse(bad_bind["envelope"]["loopback_ok"])

        bad_mint = evaluate_mce_envelope(invariants={"mint": True})
        self.assertFalse(bad_mint["ok"])
        self.assertFalse(bad_mint["envelope"]["ok"])


if __name__ == "__main__":
    unittest.main()
