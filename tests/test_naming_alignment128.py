# SPDX-License-Identifier: MIT
import unittest

from goldend import naming_alignment128 as na
from goldend.ecosystem import MODULE_MAP


class TestNamingAlignment128(unittest.TestCase):
    def test_registered_ecosystem149(self):
        self.assertIn("naming_alignment128", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 149)

    def test_chronos_canonical_land(self):
        r = na.resolve_name("Chronos")
        self.assertEqual(r["status"], "canonical")
        self.assertEqual(r["kingdom"], "Land")

    def test_chronus_superseded_alias_labelled(self):
        r = na.resolve_name("Chronus")
        self.assertEqual(r["canonical"], "Chronos")
        self.assertEqual(r["status"], "superseded_alias")
        self.assertEqual(r["kingdom"], "Land")

    def test_cronus_never_canonical(self):
        r = na.resolve_name("Cronus")
        self.assertEqual(r["canonical"], "Chronos")
        self.assertEqual(r["status"], "never_canonical")

    def test_partition_22_ledgers(self):
        counts = {k: v["count"] for k, v in na.PARTITION.items()}
        self.assertEqual(counts,
                         {"Land": 9, "Sea": 6, "LandxSea": 7})
        self.assertEqual(sum(counts.values()), 22)
        self.assertEqual(na.partition_of("Poseidon"), "Sea")
        self.assertEqual(na.partition_of("mce_gate_ledger.jsonl"),
                         "LandxSea")
        self.assertEqual(
            na.partition_of("brain_activity_ledger.jsonl"), "Land")

    def test_bare_mce_refused_strand_qualified_ok(self):
        self.assertFalse(na.check_strand_qualified("MCE")["ok"])
        self.assertFalse(na.check_strand_qualified(" mce ")["ok"])
        self.assertTrue(
            na.check_strand_qualified("mce.gate")["ok"])

    def test_casing_split(self):
        self.assertTrue(na.validate_casing(
            "temporal", "osai-tripack-4b")["ok"])
        self.assertFalse(na.validate_casing(
            "temporal", "osai_tripack_4b")["ok"])
        self.assertTrue(na.validate_casing(
            "activepieces", "piece:junior-mce")["ok"])
        self.assertFalse(na.validate_casing(
            "activepieces", "junior-mce")["ok"])
        self.assertTrue(na.validate_casing(
            "mcp_tool", "osai_w3n_mce")["ok"])
        self.assertTrue(na.validate_casing(
            "flow", "4b_trit_automation")["ok"])
        self.assertFalse(na.validate_casing(
            "flow", "ap.flow.x")["ok"])

    def test_vote_key_normalizer(self):
        lo = na.normalize_vote_key("v1_protocol_id")
        self.assertTrue(lo["ok"])
        self.assertFalse(lo["legacy_read"])
        up = na.normalize_vote_key("V1_loopback_policy")
        self.assertTrue(up["ok"])
        self.assertTrue(up["legacy_read"])
        self.assertEqual(up["emit"], "v1_loopback_policy")
        self.assertFalse(na.normalize_vote_key("v9_nope")["ok"])

    def test_flagstaff_fail_closed_both_casings(self):
        votes = {k: 1 for k in na.VOTE_KEYS}
        self.assertTrue(na.flagstaff_shape(votes)["ok"])
        legacy = {k: 1 for k in na.LEGACY_GATE_VOTE_KEYS}
        # Legacy keys normalize but names differ from emitter
        # canonical set: missing reported, fail-closed.
        shape = na.flagstaff_shape(legacy)
        self.assertFalse(shape["ok"])
        self.assertEqual(len(shape["missing"]), 6)
        votes["v3_safety_flags_locked"] = 0
        self.assertFalse(na.flagstaff_shape(votes)["ok"])
        self.assertFalse(na.flagstaff_shape({})["ok"])

    def test_seal_normalized_shape_deterministic(self):
        prev = "ac7d4b33df8e23d1de66868bbe72460f42533f886634b19f" \
               "180486cd1b48f075"
        s1, body = na.seal_alignment(prev)
        s2, _ = na.seal_alignment(prev)
        self.assertEqual(s1, s2)
        self.assertEqual(sorted(s1), sorted(na.CLOSE_SHAPE))
        self.assertEqual(s1["close"], s1["close_256"][:16])
        self.assertEqual(body["partition_total"], 22)
        self.assertFalse(body["train"])

    def test_status_read_only(self):
        s = na.status()
        self.assertTrue(s["read_only"])
        self.assertEqual(s["write_tools"], [])
        self.assertEqual(s["mce_strands"], 7)


if __name__ == "__main__":
    unittest.main()
