# SPDX-License-Identifier: MIT
"""MathForge: sceneforge clone as math-inference / JuniorLLM data core."""
import json, unittest
from goldend import mathforge as mf
from goldend.core import FLAGS

class MathForge(unittest.TestCase):
    def test_all_families_parity_legal(self):
        for fam in mf.FAMILIES:
            b = mf.build_math({"family": fam, "seed": 3})
            self.assertTrue(b["filter"]["parity_exact"], fam)
            self.assertTrue(b["mesh_parity"]["parity_exact"], fam)
            self.assertEqual(len(b["trits"]), 96)
            self.assertEqual(len(b["i2s_hex"]), 48)
        with self.assertRaises(ValueError):
            mf.import_math_spec({"family": "nope"})

    def test_deterministic_and_lod_clone(self):
        a = mf.build_math({"family": "gaussian", "seed": 5}, lod_trit=1)
        b = mf.build_math({"family": "gaussian", "seed": 5}, lod_trit=1)
        self.assertEqual(a["mesh"]["mesh_sha256"], b["mesh"]["mesh_sha256"])
        self.assertEqual((a["scaling"]["mesh_vertices"],
                          a["scaling"]["mesh_faces"]), (384, 690))

    def test_training_dataset_splits_chain(self):
        ds = mf.training_dataset(n_per_family=16)
        m = ds["manifest"]
        self.assertEqual((m["records"], m["train"], m["val"]), (80, 70, 10))
        lines = ds["jsonl"].strip().splitlines()
        self.assertEqual(len(lines), 80)
        rec = json.loads(lines[0])
        self.assertIn("context=", rec["text"]); self.assertIn("target=", rec["text"])
        self.assertTrue(all(t in (-1, 0, 1) for t in rec["target_trits"]))
        self.assertTrue(all(t in (-1, 0, 1, 2) for t in rec["context_trits"]))
        again = mf.training_dataset(n_per_family=16)
        self.assertEqual(m["jsonl_sha256"], again["manifest"]["jsonl_sha256"])
        self.assertEqual(m["chain_tip"], again["manifest"]["chain_tip"])

    def test_inference_scoring_baselines(self):
        oracle = mf.infer_field(lambda ctx: mf.training_record(
            ctx["family"], 7)["target_trits"], "fourier", 7)
        self.assertEqual(oracle["score"]["accuracy"], 1.0)
        self.assertEqual(oracle["score"]["ham"], 0)
        zero = mf.infer_field(lambda ctx: [0.0]*96, "fourier", 7)
        self.assertLess(zero["score"]["accuracy"], 1.0)
        bl = mf.baselines()
        self.assertEqual(bl["oracle_analytic"]["ham"], 0)
        self.assertEqual(bl["oracle_analytic"]["integer_key"], 11*bl["oracle_analytic"]["dot"])
        self.assertGreaterEqual(bl["persistence"]["accuracy"],
                                bl["zero"]["accuracy"] - 0.2)
        with self.assertRaises(ValueError):
            mf.infer_field(lambda ctx: [0.0]*3, "fourier", 7)

    def test_inference_entry_flags(self):
        inf = mf.inference()
        self.assertTrue(inf["filter_parity"] and inf["mesh_parity"])
        self.assertEqual(inf["dataset"]["records"], 40)
        self.assertTrue(all(v is False for k, v in inf["flags"].items()
                            if k != "svd_removed"))
        self.assertEqual(inf["clone_of"], "sceneforge")

if __name__ == "__main__":
    unittest.main()
