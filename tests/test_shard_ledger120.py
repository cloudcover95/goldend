import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from goldend.shard_ledger120 import (append_shard, audit_shards,
                                     shard_record, verify_chain)

class TestShardLedger120(unittest.TestCase):
    def test_chain_and_missing_detection(self):
        with tempfile.TemporaryDirectory() as td:
            lp = os.path.join(td, "shards.jsonl")
            append_shard(lp, shard_record("wikitext", "shard0", 900675,
                                          156987808, "a" * 64, "drive:13YJR"))
            append_shard(lp, shard_record("wikitext", "shard0", 900675,
                                          156987808, "a" * 64, "drive:dup",
                                          role="duplicate"))
            self.assertTrue(verify_chain(lp)["ok"])
            a = audit_shards(lp, "wikitext", ["shard0", "shard1"])
            self.assertEqual(a["missing"], ["shard1"])
            self.assertFalse(a["trainable"])
            self.assertEqual(len(a["duplicates"]), 1)

    def test_trainable_when_complete(self):
        with tempfile.TemporaryDirectory() as td:
            lp = os.path.join(td, "s.jsonl")
            append_shard(lp, shard_record("ds", "s0", 1, 1, "b" * 64, "local"))
            append_shard(lp, shard_record("ds", "s1", 1, 1, "c" * 64, "local"))
            a = audit_shards(lp, "ds", ["s0", "s1"])
            self.assertTrue(a["trainable"])

    def test_tamper_breaks_chain(self):
        with tempfile.TemporaryDirectory() as td:
            lp = os.path.join(td, "s.jsonl")
            append_shard(lp, shard_record("ds", "s0", 1, 1, "b" * 64, "local"))
            rows = open(lp).read().splitlines()
            r = json.loads(rows[0]); r["rows"] = 999
            open(lp, "w").write(json.dumps(r) + "\n")
            self.assertFalse(verify_chain(lp)["ok"])

if __name__ == "__main__":
    unittest.main()
