# SPDX-License-Identifier: MIT
import json
import pathlib
import tempfile
import unittest

from goldend import core_rigidity128 as cr


class TestCoreRigidity128(unittest.TestCase):
    def test_goldend_tree_rigid(self):
        a = cr.audit_tree()
        self.assertEqual(a["non_stdlib_imports"], {})
        self.assertEqual(a["canonical_close_defs"], ["core.py"])
        self.assertEqual(a["svd_active_candidates"], [])
        self.assertGreater(a["files_scanned"], 100)

    def test_auditor_catches_planted_violations(self):
        with tempfile.TemporaryDirectory() as td:
            p = pathlib.Path(td) / "bad.py"
            p.write_text("import numpy\n"
                         "def canonical_close(a, b):\n"
                         "    return np.linalg.svd(a)\n")
            a = cr.audit_tree(td)
            self.assertIn("numpy", a["non_stdlib_imports"])
            self.assertEqual(a["canonical_close_defs"], ["bad.py"])
            self.assertEqual(a["svd_active_candidates"], ["bad.py"])

    def test_seal_record_normalized_shape(self):
        body = {"audit_date": "2026-12-30",
                "evidence": "measured-here", "n": 3}
        s = cr.seal_record(body, "0" * 64)
        self.assertEqual(sorted(s), sorted(cr.CLOSE_SHAPE))
        self.assertEqual(s["close"], s["close_256"][:16])
        s2 = cr.seal_record(body, "0" * 64)
        self.assertEqual(s, s2)  # deterministic rerun exact

    def test_seal_rejects_float_wallclock_badlabel(self):
        base = {"audit_date": "2026-12-30",
                "evidence": "measured-here"}
        with self.assertRaises(ValueError):
            cr.seal_record({**base, "x": 1.5}, "0" * 64)
        with self.assertRaises(ValueError):
            cr.seal_record({**base, "wall_s": 3}, "0" * 64)
        with self.assertRaises(ValueError):
            cr.seal_record({**base, "evidence": "vibes"}, "0" * 64)
        with self.assertRaises(ValueError):
            cr.seal_record({"evidence": "fixture"}, "0" * 64)

    def test_results_shape_audit(self):
        with tempfile.TemporaryDirectory() as td:
            d = pathlib.Path(td)
            (d / "good.json").write_text(json.dumps(
                {"close": "a" * 16, "close_256": "a" * 64,
                 "audit_date": "2026-12-30",
                 "evidence": "fixture"}))
            (d / "drift.json").write_text(json.dumps(
                {"fixture_close": "b" * 16}))
            out = cr.audit_results_shapes(td)
            self.assertEqual(out["normalized"], ["good.json"])
            self.assertIn("drift.json", out["drift"])

    def test_inference_and_status(self):
        out = cr.inference()
        self.assertTrue(out["rigid"])
        self.assertEqual(out["flags"]["train"], False)
        st = cr.status()
        self.assertTrue(st["read_only"])
        self.assertEqual(st["write_tools"], [])
        self.assertIn("scorer_routing", st["surfaces"])


if __name__ == "__main__":
    unittest.main()
