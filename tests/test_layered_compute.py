# SPDX-License-Identifier: MIT
import sys, unittest
sys.path.insert(0, __file__.rsplit("/tests/", 1)[0])
from goldend.layered_compute import (LAYERS, soft_centroid, meteor_weights,
    native_route, trit_pack_layer, layered_workflow, inference)

class LayeredCompute(unittest.TestCase):
    def test_soft_centroid_all_rows(self):
        self.assertEqual(soft_centroid([[1, -1], [1, 1]]), [1, 0])
        self.assertEqual(soft_centroid([[1], [-1]], [0.25, 1.0]), [-1])
        with self.assertRaises(ValueError): soft_centroid([[2]])
        with self.assertRaises(ValueError): soft_centroid([[1]], [float("nan")])
    def test_meteor_weights_soft_range(self):
        w = meteor_weights([1]*64, [[1]*64, [-1]*64])
        self.assertEqual(len(w), 2)
        self.assertTrue(all(0.1 <= x <= 1.0 for x in w))
    def test_native_route_horizon_abstain(self):
        cents = {"a": [1]*64, "b": [-1]*64}
        r = native_route([1]*64, cents)
        self.assertEqual(r["route"], "a"); self.assertFalse(r["abstain"])
        r2 = native_route([0]*64, cents, gate_key=0)
        self.assertTrue(r2["abstain"]); self.assertIsNone(r2["route"])
        with self.assertRaises(ValueError): native_route([3]*64, cents)
    def test_trit_pack_layer_roundtrip_layout(self):
        p = trit_pack_layer([[0]*70 + [1, -1]*15])
        self.assertEqual(p["format"], "bitcos"); self.assertTrue(p["roundtrip_exact"])
        p2 = trit_pack_layer([[1, -1, 0, 1]*25])
        self.assertEqual(p2["format"], "base243")
        self.assertNotEqual(p["first_row_gaia_i2s_hex"],
                            p["first_row_ms_i2s_hex_labelled"])
    def test_workflow_receipt_layers(self):
        out = layered_workflow({"land": [[1, 0, -1, 1]*16],
                                "sea": [[-1, 0, 1, -1]*16]},
                               [1, 0, -1, 1]*16)
        self.assertEqual(out["route"]["route"], "land")
        self.assertEqual(out["receipt"]["votes_passed"], 6)
        self.assertIsNone(LAYERS["L0_kernel_filter"]["registry_slot"])
        self.assertFalse(LAYERS["L3_inference"]["per_row_key_selection"])
        self.assertEqual(inference()["receipt"]["votes_passed"], 6)
if __name__ == "__main__": unittest.main()
