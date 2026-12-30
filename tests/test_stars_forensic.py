import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend.constellation import (PINNED, list_constellations,
    plan_constellation_compute)
from goldend.context_culler import (cull_context, fetch_cull,
    ThinkStreamStripper, VerbatimVault)
class Forensic(unittest.TestCase):
    def test_registry28_frameforge_gated23(self):
        self.assertEqual(PINNED["FrameForge"], (23, "media", "pin:gated"))
        self.assertEqual(PINNED["AGI_SDK"][0], 15)
        self.assertEqual(PINNED["JuniorSea"][0], 27)
    def test_drive_sceneforge_registered(self):
        self.assertIn("constellation.drive_sceneforge", list_constellations())
        plan = plan_constellation_compute("constellation.drive_sceneforge")
        ff = [s for s in plan["stars"] if s["module"] == "FrameForge"][0]
        self.assertEqual(ff["assigned_lane"], "gated_not_executed")
    def test_stub_budget_within(self):
        chunks = [f"chunk {i} " + "word " * 40 for i in range(30)]
        r = cull_context("chunk", chunks, budget_tokens=512)
        self.assertLessEqual(r["tokens_est_kept"], 512)
    def test_think_split_no_leak(self):
        ts = ThinkStreamStripper()
        kept = ts.feed("hi <thi") + ts.feed("nk>secret</thi") + ts.feed("nk> yo") + ts.flush()
        self.assertNotIn("secret", kept); self.assertEqual(len(ts.vault.records), 1)
    def test_vault_dedupe_tamper(self):
        v = VerbatimVault(); a = v.vault_chunk("x"); b = v.vault_chunk("x")
        self.assertEqual(a["drawer"], b["drawer"]); self.assertEqual(len(v.records), 1)
        v.records[0]["verbatim"] = "evil"
        with self.assertRaises(ValueError): v.recall(a["drawer"])
    def test_fetch_cull(self):
        r = fetch_cull("stars trit", ["stars trit packing\n\n" + "filler " * 200,
                                      "sea kernel\n\n" + "other " * 200],
                       budget_tokens=512)
        self.assertFalse(r["fetch"]["network"]); self.assertTrue(r["verbatim_recall_exact"])
if __name__ == "__main__": unittest.main()
