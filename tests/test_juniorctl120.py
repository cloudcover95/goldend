# SPDX-License-Identifier: MIT
import unittest
from goldend.juniorctl120 import (MEASURED, juniorctl120_status,
                                  probe_parity, verdict)
from goldend.ecosystem import MODULE_MAP


class TestJuniorctl120(unittest.TestCase):
    def test_src_pack_is_ms_not_gaia(self):
        self.assertTrue(MEASURED["all_src_eq_ms"])
        self.assertEqual(MEASURED["nonzero_vectors_src_eq_gaia"], 0)
        self.assertEqual(MEASURED["vectors_src_hex"],
                         MEASURED["vectors_ms_hex"])
        self.assertNotEqual(MEASURED["vectors_src_hex"],
                            MEASURED["vectors_gaia_hex"])
        self.assertEqual(MEASURED["vectors_src_hex"][0], "86")
        self.assertEqual(MEASURED["vectors_gaia_hex"][0], "61")
        self.assertEqual(MEASURED["src_code_map"], {-1: 0, 0: 1, 1: 2})
        self.assertEqual(MEASURED["src_code_map_is"], "ms")

    def test_live_probe_parity(self):
        p = probe_parity()
        self.assertEqual(p["vectors_checked"], 5)
        self.assertTrue(p["all_src_eq_ms"])
        self.assertEqual(p["nonzero_vectors_src_eq_gaia"], 0)
        self.assertEqual(p["sign_flips_probe5"], [2, 2, 1, 0, 5])
        self.assertEqual(p["sign_flips_probe5_total"], 10)
        self.assertTrue(p["translate_fix_exact_all"])
        self.assertEqual(
            sum(MEASURED["cross_decode_sign_flips_per_vector"]), 23)
        self.assertEqual(MEASURED["cross_decode_sign_flips_total"], 23)

    def test_candidate_not_adopted_no_silent_default(self):
        v = verdict()
        self.assertTrue(v["candidate_only"])
        self.assertFalse(v["adopted"])
        self.assertFalse(v["silent_default"])
        self.assertFalse(v["live_juniorhome_wired"])
        self.assertTrue(v["validator_blind_recorded_not_repaired"])
        self.assertEqual(MEASURED["web3_height"], 153106698)
        self.assertFalse(MEASURED["web3_height_in_t_range_67_256"])
        self.assertEqual(MEASURED["src_height_range"], [67, 256])
        self.assertEqual(MEASURED["stub_ue_key"], "ue_boot")
        self.assertEqual(MEASURED["canonical_ue_flag"], "ue5_launch")
        self.assertTrue(all(MEASURED["invariants_agree"].values()))
        self.assertTrue(MEASURED["close_256"].startswith(
            MEASURED["close"]))
        s = juniorctl120_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertTrue(s["flags"]["svd_removed"])
        self.assertFalse(s["watts_measured"])
        self.assertEqual(len(MODULE_MAP), 123)


if __name__ == "__main__":
    unittest.main()
