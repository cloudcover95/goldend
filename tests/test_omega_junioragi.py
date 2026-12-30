# SPDX-License-Identifier: MIT
import importlib.util, pathlib, sys, unittest
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "goldend"))
from goldend import omega, junioragi
def load(name, rel):
    path = ROOT / rel
    if not path.is_file() and rel.startswith("repos/"):
        path = ROOT / rel[6:]  # sandbox sibling layout: /repos/<repo>
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m
    spec.loader.exec_module(m); return m
class OmegaParity(unittest.TestCase):
    def test_freq_exact_vs_source(self):
        src = load("omega_freq", "repos/JuniorOmega/core/omega_freq.py")
        for hz in (0, 1, 2.5, 440):
            self.assertEqual(omega.omega_from_hz(hz), src.omega_from_hz(hz))
            self.assertEqual(omega.hz_from_omega(hz + 1), src.hz_from_omega(hz + 1))
        self.assertAlmostEqual(omega.period_from_omega(omega.omega_from_hz(1)), 1.0, places=12)
    def test_hysteresis_exact_vs_source(self):
        src = load("hysteresis_gate", "repos/JuniorOmega/core/hysteresis_gate.py")
        s = [0,0.6,0.4,0.6,1.0,0.6,0.4,0.6,0.1,0.0]
        self.assertEqual(omega.gate(s, 0.2, 0.9), src.gate(s, 0.2, 0.9))
        self.assertEqual(omega.edges(omega.gate(s, 0.2, 0.9)), [4, 8])
        self.assertEqual(omega.gate([1,0,0,0], 0.2, 0.9, min_hold=2),
                         src.gate([1,0,0,0], 0.2, 0.9, min_hold=2))
    def test_bucket_pagehinkley_exact_vs_source(self):
        tb = load("token_bucket", "repos/JuniorOmega/core/token_bucket.py")
        a, b = omega.TokenBucket(2, 1.0), tb.TokenBucket(2, 1.0)
        for t in (0.0, 0.0, 0.0, 1.0, 100.0, 100.0, 100.0):
            self.assertEqual(a.try_consume(t), b.try_consume(t))
        ph = load("page_hinkley", "repos/JuniorOmega/core/page_hinkley.py")
        x, y = omega.PageHinkley(0.005, 20.0), ph.PageHinkley(0.005, 20.0)
        seq = [1.0]*200 + [5.0]*200
        self.assertEqual([x.update(v) for v in seq], [y.update(v) for v in seq])
    def test_jobs_allowlist(self):
        self.assertEqual(omega.OMEGA_JOBS,
                         ["dash-viewport","gaia-spine","terrain-obj","agi-capsule"])
        self.assertTrue(omega.omega_job("terrain-obj")["accepted"])
        r = omega.omega_job("ue5-launch")
        self.assertFalse(r["accepted"]); self.assertFalse(r["ue5_launch"])
    def test_inference_deterministic_generator_gate(self):
        a, b = omega.inference(), omega.inference()
        self.assertEqual(a["receipt"]["close"], b["receipt"]["close"])
        self.assertFalse(a["page_hinkley"]["false_alarm"])
        self.assertIsNotNone(a["page_hinkley"]["shift_hit"])
        bad = omega.inference(generator=lambda ctx: [1,1,1,1])
        self.assertFalse(bad["accepted"])
class JuniorAGI(unittest.TestCase):
    def test_composition(self):
        r = junioragi.inference()
        self.assertTrue(r["accepted"]); self.assertEqual(len(r["stage_closes"]), 5)
        self.assertEqual(len(set(r["stage_closes"])), 5)
        self.assertEqual(r["agi"]["port"], "JuniorGaia")
        self.assertTrue(r["stock"]["paper_only"]); self.assertFalse(r["stock"]["broker"])
        self.assertFalse(r["web3node"]["chain"])
        self.assertEqual(r["blackbox"]["flagstaff_acc"], 1.0)
        self.assertEqual(r["receipt"]["prev"], r["stage_closes"][-1])
    def test_deterministic_and_generator_rejected(self):
        self.assertEqual(junioragi.inference()["receipt"]["close"],
                         junioragi.inference()["receipt"]["close"])
        self.assertFalse(junioragi.inference(generator=lambda c: [0,0,0,1])["accepted"])
        self.assertTrue(junioragi.inference(generator=lambda c: [1,0,-1,0])["accepted"])
if __name__ == "__main__": unittest.main()
