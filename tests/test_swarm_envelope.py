# SPDX-License-Identifier: MIT
# Protocol: goldend-osai-omega/1
"""Tests for the additive swarm compute-envelope wiring."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from goldend import compute_envelope, swarm_envelope, trit_native
from goldend.landsea_swarm import LAND_SEA_PEERS


class SwarmEnvelopeTest(unittest.TestCase):
    def test_peer_set_matches_landsea_swarm(self):
        self.assertEqual(tuple(swarm_envelope.PEER_DOMAIN), tuple(LAND_SEA_PEERS))

    def test_trit_native_probe_matches_library(self):
        self.assertEqual(compute_envelope.probe()["L3"], trit_native.available())

    def test_real_placement_uses_optional_layers_with_parity(self):
        row = swarm_envelope.run_swarm(repeats=1)
        by = {p["peer"]: p for p in row["peers"]}
        present = row["present"]
        for peer in ("land_hephaestus", "sea_poseidon"):
            self.assertEqual(by[peer]["layer_used"], "L1" if present["L1"] else "L0")
            self.assertFalse(by[peer]["c_kernel"])
            self.assertTrue(by[peer]["cpu_bound"])
        self.assertEqual(by["trit_infer"]["layer_used"], "L3" if present["L3"] else "L0")
        self.assertEqual(by["shoreline_bridge"]["layer_used"], "L0")
        self.assertEqual(by["chronus_critic"]["layer_used"], "L0")
        for p in row["peers"]:
            self.assertTrue(p["parity_vs_l0"], p["peer"])
            self.assertIn("placed_layer", p)
            self.assertIn("fallback_reason", p)
        self.assertFalse(row["land_is_c_kernel"])
        self.assertFalse(row["sea_is_c_kernel"])

    def test_forced_l0_falls_back(self):
        row = swarm_envelope.run_swarm(force_l0=True, repeats=1)
        for p in row["peers"]:
            self.assertEqual(p["layer_used"], "L0", p["peer"])
            self.assertTrue(p["parity_vs_l0"], p["peer"])
        by = {p["peer"]: p for p in row["peers"]}
        if by["land_hephaestus"]["placed_layer"] != "L0":
            self.assertEqual(by["land_hephaestus"]["fallback_reason"], "forced_l0")

    def test_numpy_failure_falls_back_to_l0(self):
        if not compute_envelope.probe()["L1"]:
            self.skipTest("numpy not installed")
        with mock.patch.object(swarm_envelope, "land_l1", side_effect=ImportError("numpy")):
            p = swarm_envelope.run_peer("land_hephaestus", repeats=1)
        self.assertEqual(p["placed_layer"], "L1")
        self.assertEqual(p["layer_used"], "L0")
        self.assertIn("L1 numpy unavailable", p["fallback_reason"])
        self.assertTrue(p["parity_vs_l0"])

    def test_l3_parity_failure_falls_back_to_l0(self):
        if not compute_envelope.probe()["L3"]:
            self.skipTest("C11 library not available")
        with mock.patch.object(swarm_envelope, "trit_l3", return_value=([0], "T1_c11_swar64")):
            p = swarm_envelope.run_peer("trit_infer", repeats=1)
        self.assertEqual(p["placed_layer"], "L3")
        self.assertEqual(p["layer_used"], "L0")
        self.assertIn("parity failed", p["fallback_reason"])
        self.assertFalse(p["c_kernel"])

    def test_l3_python_tier_is_not_reported_as_l3(self):
        if not compute_envelope.probe()["L3"]:
            self.skipTest("C11 library not available")
        scores = swarm_envelope.trit_l0()
        with mock.patch.object(swarm_envelope, "trit_l3", return_value=(scores, "T1_python_bitplane")):
            p = swarm_envelope.run_peer("trit_infer", repeats=1)
        self.assertEqual(p["layer_used"], "L0")
        self.assertIn("C library not used", p["fallback_reason"])

    def test_invariants_and_selftest(self):
        out = swarm_envelope.selftest(repeats=1)
        self.assertTrue(out["ok"], out["checks"])
        real = out["real"]
        self.assertEqual(real["protocol"], "goldend-osai-omega/1")
        self.assertEqual(real["rate"], 0.05)
        self.assertIs(real["model_pull"], False)
        self.assertEqual(real["bind"], "127.0.0.1")
        self.assertIs(real["hid_on_equity"], False)
        self.assertIs(real["watts_measured"], False)
        self.assertIs(real["user_space"], True)

    def test_unknown_peer_rejected(self):
        with self.assertRaises(KeyError):
            swarm_envelope.run_peer("not_a_peer")


if __name__ == "__main__":
    unittest.main()
