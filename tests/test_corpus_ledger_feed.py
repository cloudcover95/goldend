#!/usr/bin/env python3
# filepath: tests/test_corpus_ledger_feed.py
# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from goldend import corpus_ledger_feed as feed
class Custody(unittest.TestCase):
    def test_train_flag_hard(self):
        with self.assertRaises(feed.CustodyViolation):
            feed.guard_flags({**feed.FLAGS, "train": True})
    def test_candidate_refused(self):
        with self.assertRaises(feed.CustodyViolation):
            feed.guard_corpus("candidate6097")
        self.assertTrue(feed.guard_corpus("candidate6097", cloud_adopted=True))
    def test_wikitext_refused(self):
        with self.assertRaises(feed.CustodyViolation):
            feed.guard_corpus("wikitext")
    def test_seed4_sealed(self):
        with self.assertRaises(feed.CustodyViolation):
            feed.run_seed4()
        self.assertEqual(feed.SEED4["status"],
                         "NOT_RUN_SEALED_AWAITING_CLOUD_WORD")
    def test_split_hashes_and_disjoint(self):
        bench = os.environ.get("GOLDEND_BENCH_ROOT", "")
        if not os.path.exists(os.path.join(bench, "corpus/corpus.jsonl")):
            self.skipTest("corpus absent; corpus stays bench/pack")
        rows, held, elig = feed.load_canonical(bench)
        self.assertEqual((len(rows), len(held), len(elig)), (5445, 788, 4657))
    def test_record_validator(self):
        r = feed.record(1, "t", "p", "d", {"x": 1}, 1, "weights_absent")
        self.assertEqual(r["schema"], "juniorllm-inference-run/1")
        with self.assertRaises(feed.CustodyViolation):
            feed.validate(dict(r, train=True))
    def test_gaia_decode(self):
        self.assertEqual(feed.decode("24"), [0, 1, -1, 0])
if __name__ == "__main__":
    unittest.main()
