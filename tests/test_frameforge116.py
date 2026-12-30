# SPDX-License-Identifier: MIT
import math
import unittest

from goldend import frameforge as ff
from goldend import frameforge116 as f116


class FrameForge116Test(unittest.TestCase):
    def test_exhaustive_legal_gate_vacuous(self):
        ex = f116.exhaustive_legal()
        self.assertEqual(ex["legal"], 81)
        self.assertEqual(ex["min_margins"],
                         {"side": 129.0, "top": 175.5, "bottom": 123.5})
        self.assertEqual(ex["distinct_fighter_pairs"], 16)

    def test_only_rejections_nonfinite_empty(self):
        for bad in (lambda c: [math.nan] * 8, lambda c: [math.inf] * 8,
                    lambda c: []):
            with self.assertRaises(ValueError):
                ff.generate_arena(bad)
        ones = ff.generate_arena(lambda c: [1.0] * 8)
        neg = ff.generate_arena(lambda c: [-1.0] * 8)
        self.assertEqual(ones["fighters"], ["relay", "relay"])
        self.assertEqual(neg["fighters"], ones["fighters"])

    def test_soft_floor_overshoot_invariant_and_cap(self):
        for load in (28.25, 114.0, 226.0, 452.0):
            r = f116.soft_floor_response(load)
            self.assertEqual(r["peak_tick"], 62)
            self.assertAlmostEqual(r["peak"] / r["target"],
                                   1.036408, places=5)
            self.assertAlmostEqual(r["settle600"], r["target"], places=6)
            self.assertAlmostEqual(r["recovered600"], 0.0, places=6)
        self.assertEqual(f116.soft_floor_response(452.0)["target"], 2.0)
        rigid = ff.Floor(ff.PLATFORMS[0])
        self.assertEqual(rigid.step(load=452.0), 0.0)

    def test_blender_scripts_compile_obj_parity(self):
        for stage in ff.STAGES:
            compile(ff.blender_script(stage), stage, "exec")
            obj = ff.emit_obj(stage)
            self.assertEqual(
                sum(1 for ln in obj.splitlines() if ln.startswith("v ")), 32)
            self.assertEqual(
                sum(1 for ln in obj.splitlines() if ln.startswith("f ")), 24)

    def test_status_flags_and_verdict(self):
        s = f116.frameforge116_status()
        self.assertFalse(any(v for k, v in s["flags"].items() if k != "svd_removed"))
        self.assertTrue(s["flags"]["svd_removed"])
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertTrue(s["verdict"]["legal_gate_vacuous_over_trit_schema"])
        self.assertFalse(s["verdict"]["physics_changed"])
        self.assertEqual(f116.inference()["receipt"]["prev"], "0" * 16)


if __name__ == "__main__":
    unittest.main()
