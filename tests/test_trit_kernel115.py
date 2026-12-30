# SPDX-License-Identifier: MIT
import unittest
from goldend.trit_kernel115 import (batch_keys_l0, horizon_batch_gate,
    argmin_l0, pack_gaia_strict, unpack_gaia_strict,
    ms_export_labelled, unpack_ms_labelled, layered_pack,
    dispatch_policy, parity_check, status)
from goldend.trit_filter import pure_distance
from goldend.ecosystem import MODULE_MAP, audit

Q = [1, 0, -1, 1] * 16
ROWS = [Q, [0] * 64, [-1, 1, 0, 0] * 16, list(Q)]


class TritKernel115(unittest.TestCase):
    def test_keys_match_pure_distance(self):
        self.assertEqual(batch_keys_l0(Q, ROWS),
                         [pure_distance(Q, r)["key"] for r in ROWS])

    def test_horizon_boundary_inside(self):
        keys = batch_keys_l0(Q, ROWS)
        gate = keys[2]
        h = horizon_batch_gate(keys, gate)
        self.assertIn(2, h["inside"])
        self.assertEqual(h["path"], "batch_keys+gate")

    def test_argmin_tie_first(self):
        a = argmin_l0(Q, ROWS)
        self.assertEqual(a["best_idx"], 0)  # duplicate at idx 3
        self.assertEqual(2 * a["best_key"],
                         11 * a["eq"] - a["best_dist"])

    def test_gaia_strict_rejects_0b11_and_padding(self):
        bad = bytearray(pack_gaia_strict(Q))
        bad[0] |= 3
        with self.assertRaises(ValueError):
            unpack_gaia_strict(bytes(bad), 64)
        self.assertEqual(unpack_gaia_strict(pack_gaia_strict(Q), 64), Q)
        with self.assertRaises(ValueError):
            unpack_gaia_strict(b"\x04", 1)  # nonzero padding code

    def test_ms_labelled_export_only(self):
        ms = ms_export_labelled(Q)
        self.assertEqual(ms["label"],
                         "ms_export_labelled_not_internal")
        self.assertNotEqual(ms["i2s_hex_ms"],
                            ms["gaia_i2s_hex_internal"])
        self.assertEqual(
            unpack_ms_labelled(bytes.fromhex(ms["i2s_hex_ms"]), 64), Q)

    def test_layered_storage_crossover(self):
        sparse = layered_pack([[0] * 45 + [1, -1] * 9 + [1]] * 4)
        dense = layered_pack([[1, -1, 0, 1] * 16] * 4)
        self.assertEqual(sparse["storage"]["format"], "bitcos")
        self.assertEqual(dense["storage"]["format"], "base243")
        self.assertTrue(sparse["storage"]["roundtrip_exact"])

    def test_dispatch_horizon_never_c_scan(self):
        for dim, n in ((64, 5445), (256, 1024)):
            d = dispatch_policy("horizon", dim, n, c_available=True)
            self.assertEqual(d["path"], "c_batch_keys+gate")
            self.assertEqual(d["c_horizon_scan"],
                             "probe_only_never_dispatch")
        self.assertEqual(dispatch_policy("argmin", 64, 5445, True)
                         ["path"], "c_batch_keys+max")
        d = dispatch_policy("argmin", 256, 1024, True)
        self.assertEqual(d["path"], "c_batch_keys+max")
        self.assertEqual(d["c_pure_dist_argmin"],
                         "probe_stats_only_not_dispatch")
        self.assertEqual(dispatch_policy("keys", 64, 10, False)
                         ["path"], "l0_batch_keys")

    def test_rejected_not_repaired(self):
        with self.assertRaises(ValueError):
            batch_keys_l0([2] * 64, ROWS)
        with self.assertRaises(ValueError):
            batch_keys_l0(Q, [[1] * 32])

    def test_parity_check_reports_mismatch(self):
        self.assertTrue(parity_check([1, 2], [1, 2])["exact"])
        bad = parity_check([1, 2], [1, 3])
        self.assertFalse(bad["exact"])
        self.assertEqual(bad["first_mismatch"], 1)

    def test_status_and_ecosystem(self):
        s = status()
        self.assertEqual(s["ecosystem_modules"], 73)
        self.assertTrue(s["no_so_shipped"])
        self.assertEqual(s["horizon_path"], "batch_keys+gate")
        self.assertIn("trit_kernel115", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 143)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 143)


if __name__ == "__main__":
    unittest.main()
