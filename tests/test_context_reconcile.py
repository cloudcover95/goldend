import tomllib, unittest
from goldend.context_reconcile import (CANONICAL, KNOWN_CONTEXT, inventory,
    stale_claims, arch_state_toml, continue_bundle, validate_bundle,
    reconcile, inference)
from goldend.ecosystem import audit

class TestContextReconcile(unittest.TestCase):
    def test_canonical_registry28(self):
        self.assertEqual(CANONICAL["registry_slots"], 28)
        self.assertEqual(CANONICAL["slots"]["JuniorSea"], 27)
        self.assertEqual(CANONICAL["slots"]["FrameForge"], 23)
        self.assertFalse(CANONICAL["phoenix_commits"])
    def test_inventory_classifies_and_hashes(self):
        rows = inventory({"JHinfmathideasv0001.rtf": b"x",
                          "unknown.rtf": b"yy"})
        self.assertEqual(rows[0]["classification"], "landed")
        self.assertEqual(rows[1]["classification"], "unclassified")
        self.assertEqual(len(rows[0]["sha256"]), 64)
    def test_missing_model_prompts_labelled(self):
        self.assertEqual(KNOWN_CONTEXT["JH_model_promptsv000.rtf"][0],
                         "missing")
    def test_stale_claims_corrected(self):
        hits = stale_claims("25-repo registry, FrameForge slot #15, "
                            "fonts.googleapis.com, Proceed with the commit")
        self.assertGreaterEqual(len(hits), 4)
    def test_arch_state_toml_parses(self):
        d = tomllib.loads(arch_state_toml())
        self.assertEqual(d["registry"]["slots"], 28)
        self.assertEqual(d["chain"]["close_bits"], 256)
        self.assertFalse(d["flags"]["ml_kem"])
    def test_continue_bundle_sanitized(self):
        b = continue_bundle(); v = validate_bundle(b)
        self.assertTrue(v["ok"], v)
        self.assertEqual(len(b), 6)
        self.assertIn(".continue/rules/03-scheduler-automation.md", b)
        self.assertNotIn("config.yaml", " ".join(b))
    def test_reconcile_receipt_flagstaff(self):
        r = reconcile({"JHinfmathideasv0001.rtf": b"z"},
                      {"x": "25 pinned modules"})
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertEqual(len(r["close_256"]), 64)
        self.assertTrue(r["continue_bundle"]["ok"])
    def test_ecosystem_aligned_65(self):
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 142)
    def test_context57plus_canonical(self):
        self.assertEqual(CANONICAL["ecosystem_modules"], 142)
        self.assertEqual(CANONICAL["scheduler_lanes"], 22)
        self.assertEqual(CANONICAL["latest_confirmed_pack"], 116)
        hits = stale_claims("ecosystem57 goldend266")
        self.assertEqual(len(hits), 2)
        d = tomllib.loads(arch_state_toml())
        self.assertEqual(d["context57plus"]["ecosystem_modules"], 142)
        self.assertEqual(d["chain"]["pack"], 115)
    def test_inference_surface(self):
        i = inference()
        self.assertEqual(i["known_context"], 11)
        self.assertFalse(i["watts_measured"])

if __name__ == "__main__":
    unittest.main()
