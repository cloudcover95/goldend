# SPDX-License-Identifier: MIT
import unittest
from goldend.meteor_ablation115 import (
    ablation_centroids, meteor_ablation_status, inference, VARIANTS,
    POOLED5FOLD)
from goldend.protocol_training113 import (
    soft_meteor_native_centroids, pack86_sign_soft_centroids,
    sign_centroid, absmean_centroid)
from goldend.ecosystem import MODULE_MAP

ROWS = {"a": [(1, 1, 0, -1), (1, 0, 1, -1), (1, 1, 1, 0), (0, 1, 1, -1)],
        "b": [(-1, -1, 0, 1), (-1, 0, -1, 1), (0, -1, -1, 1),
              (-1, -1, 1, 0)]}

class TestMeteorAblation115(unittest.TestCase):
    def test_six_variants_all_domains_trit(self):
        out = ablation_centroids(ROWS)
        self.assertEqual(tuple(out), VARIANTS)
        for cents in out.values():
            self.assertEqual(sorted(cents), ["a", "b"])
            for c in cents.values():
                self.assertTrue(all(t in (-1, 0, 1) for t in c))
    def test_parity_slice1_and_pack86(self):
        out = ablation_centroids(ROWS)
        self.assertEqual(out["absmean_meteor_absmean_slice1"],
                         soft_meteor_native_centroids(ROWS))
        self.assertEqual(out["sign_meteor_sign"],
                         pack86_sign_soft_centroids(ROWS))
        self.assertEqual(out["sign_unweighted"]["a"],
                         sign_centroid(ROWS["a"]))
        self.assertEqual(out["absmean_unweighted"]["a"],
                         absmean_centroid(ROWS["a"]))
    def test_rejects_empty(self):
        with self.assertRaises(ValueError): ablation_centroids({})
        with self.assertRaises(ValueError):
            ablation_centroids({"a": []})
    def test_measured_verdict_ordering(self):
        # interaction: neither component alone beats bar pooled
        self.assertLess(POOLED5FOLD["absmean_unweighted"],
                        POOLED5FOLD["sign_unweighted"])
        self.assertLess(POOLED5FOLD["sign_meteor_sign"],
                        POOLED5FOLD["sign_unweighted"])
        self.assertGreater(POOLED5FOLD["sign_meteor_absmean"],
                           POOLED5FOLD["absmean_meteor_sign"])
        self.assertEqual(max(POOLED5FOLD, key=POOLED5FOLD.get),
                         "absmean_meteor_absmean_slice1")
    def test_status_invariants(self):
        s = meteor_ablation_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertEqual(s["ecosystem_modules"], 73)
        self.assertFalse(s["routing_default"])
        self.assertIn("meteor_ablation115", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 143)
        self.assertEqual(len(inference()["close"]), 16)

if __name__ == "__main__":
    unittest.main()
