# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import switch as S

class T(unittest.TestCase):
    def setUp(self):
        self.sw = S.switch("bench_gate", 28, "os")
    def test_absent_held(self):
        r = S.classify(self.sw, 999, present=False)
        self.assertEqual((r["class"], r["trit"], r["decision"]),
                         ("singularity_abstain", 0, "held"))
    def test_inside_passed(self):
        r = S.classify(self.sw, -321)
        self.assertEqual((r["class"], r["trit"]),
                         ("inside_horizon", -1))
    def test_tie_photon(self):
        self.assertEqual(S.classify(self.sw, -320)["decision"],
                         "photon")
        self.assertEqual(
            S.classify(self.sw, 500, margin=0)["class"],
            "horizon_tie_held")
    def test_photon_band(self):
        self.assertEqual(S.classify(self.sw, -319)["class"],
                         "photon_sphere")
        self.assertEqual(S.classify(self.sw, -280)["class"],
                         "photon_sphere")
    def test_accretion_escaped(self):
        self.assertEqual(S.classify(self.sw, 0)["class"],
                         "accretion")
        self.assertEqual(
            S.classify(self.sw, 0, vote_complete=True)["class"],
            "escaped")
    def test_phase_meta_only(self):
        p = {"switch": self.sw, "score": 10,
             "meta": {"phase": S.phase_meta(5, 5)}}
        a = S.decide(p)
        b = S.decide({"switch": self.sw, "score": 10})
        self.assertEqual(a["decision"], b["decision"])
        self.assertEqual(a["class"], b["class"])
        self.assertEqual(S.phase_meta(0, 0), "unphased")
        self.assertEqual(S.phase_meta(-5, 5), "drift_down")
    def test_sealed_never(self):
        for n in ("train", "fetch", "mint", "junior_svd"):
            sw = S.switch(n, 28, "os")
            r = S.flip_check(sw, 1, "a" * 64, True)
            self.assertFalse(r["allowed"], n)
    def test_flip_needs_proof_and_word(self):
        self.assertFalse(S.flip_check(self.sw, 1)["allowed"])
        self.assertFalse(
            S.flip_check(self.sw, 1, "a" * 64)["allowed"])
        self.assertTrue(
            S.flip_check(self.sw, 1, "a" * 64, True)["allowed"])
    def test_refusals(self):
        for bad in (lambda: S.classify(self.sw, 1.5),
                    lambda: S.classify(self.sw, True),
                    lambda: S.switch("Bad Name", 28, "os"),
                    lambda: S.switch("x", 29, "os"),
                    lambda: S.decide({"switch": self.sw,
                                      "score": 1,
                                      "meta": {"email": "x"}}),
                    lambda: S.dispatch("switch.nope", {})):
            with self.assertRaises(ValueError):
                bad()
    def test_roadmap_done0(self):
        r = S.roadmap()
        self.assertEqual(r["done"], 0)
        self.assertTrue(all(not i["done"] for i in r["items"]))
        self.assertEqual(r["census"]["goldend_py"], 152)
        self.assertIn("stonefield", r["no_switch"])
    def test_dispatch_readonly(self):
        for d in S.descriptors():
            self.assertTrue(d["read_only"])
            self.assertFalse(d["spawn"] or d["fetch"]
                             or d["socket"])
        r = S.dispatch("switch.classify",
                       {"switch": self.sw, "score": -320})
        self.assertEqual(r["decision"], "photon")
    def test_bench_deterministic(self):
        a, b = S.bench(), S.bench()
        self.assertEqual(a, b)
        self.assertEqual(sum(a["counts"].values()), 400)
        self.assertFalse(any(a["flags"].values()))

if __name__ == "__main__":
    unittest.main()
