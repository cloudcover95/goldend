# SPDX-License-Identifier: MIT
import unittest
from goldend.corpus_refresh117 import (MEASURED, corpus_refresh117_status,
                                       coverage_gap_closed, merged_records,
                                       retrieval_dilution, verdict)


class TestCorpusRefresh117(unittest.TestCase):
    def test_parity_arithmetic(self):
        self.assertEqual(merged_records(), 5914)
        self.assertEqual(merged_records(), MEASURED["merged_records"])
        self.assertEqual(sum(MEASURED["delta_domains"].values()), 469)
        self.assertEqual(retrieval_dilution(), -0.0065)
        self.assertTrue(all(v == 0 for v in
                            MEASURED["canonical_new_surface_records"]
                            .values()))
        self.assertTrue(coverage_gap_closed())
        self.assertEqual(MEASURED["delta_sha_overlap_vs_canonical"], 0)
        self.assertLess(MEASURED["curated_same_domain_at5"],
                        MEASURED["merged_full_same_domain_at5"])

    def test_candidate_not_adopted_no_silent_rebaseline(self):
        v = verdict()
        self.assertTrue(v["candidate_only"])
        self.assertFalse(v["adopted"])
        self.assertFalse(v["silent_rebaseline"])
        self.assertTrue(v["canonical_hold_0.5209_unchanged"])
        self.assertFalse(MEASURED["canonical_overwritten"])
        s = corpus_refresh117_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertTrue(s["flags"]["svd_removed"])
        self.assertFalse(s["watts_measured"])


if __name__ == "__main__":
    unittest.main()
