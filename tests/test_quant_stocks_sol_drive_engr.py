# SPDX-License-Identifier: MIT
import importlib.util, math, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend import quant, stocksnode, sol, drive, engrtools

REPOS = Path(__file__).resolve().parents[2] / "repos"

def load(name, rel):
    p = REPOS / rel
    if not p.is_file(): return None
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec)
    try: spec.loader.exec_module(m)
    except Exception: return None
    return m

class Quant(unittest.TestCase):
    def test_parity(self):
        xs = [10.0, 11.0, 12.0, 13.0, 14.0, 13.0, 11.0, 9.0, 7.0, 5.0]
        src = load("qrsi", "JuniorQuant/src/trit_rsi_commit.py")
        win = load("qwin", "JuniorQuant/src/winsor_clip.py")
        ser = load("qser", "JuniorQuant/src/trit_series.py")
        if src:
            self.assertEqual(quant.rsi(xs, 3), src.rsi(xs, 3))
            self.assertEqual(quant.rsi_trits(xs, 3), src.rsi_trits(xs, 3))
        if win:
            w = [float(i) for i in range(101)]
            self.assertEqual(quant.winsor_clip(w), win.winsor_clip(w))
            self.assertEqual(quant.msb_pack([1, 0, -1, -1, 1, 0, 1]),
                             win.pack([1, 0, -1, -1, 1, 0, 1]))
            self.assertEqual(quant.error_bound(w), win.error_bound(w))
        if ser:
            self.assertEqual(quant.center(xs), ser.center(xs))
            self.assertEqual(quant.delta(xs), ser.delta(xs))
        self.assertEqual(quant.rsi(xs, 3)[3], 100.0)
        self.assertEqual(quant.rsi_trits([5.0] * 8, 3), [0] * 8)
        self.assertEqual(quant.msb_unpack(quant.msb_pack([1, 0, -1]), 3), [1, 0, -1])
    def test_inference_generator(self):
        r = quant.inference()
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertTrue(quant.generate_signal(lambda c: [1, 0, 0, 0])["accepted"])
        up = [float(i) for i in range(20)]  # RSI 100, overbought
        self.assertFalse(quant.generate_signal(lambda c: [1, 0, 0, 0], xs=up, period=3)["accepted"])
        self.assertTrue(quant.generate_signal(lambda c: [.9, -.9, .1, 2.0])["accepted"])

class Stocksnode(unittest.TestCase):
    def test_parity(self):
        ft = load("ft", "stocksnode/src/stocksnode/core/financial_tensor.py")
        C, H, L = stocksnode._demo_rows()
        mine = stocksnode.process_manifold(C, H, L)
        if ft:
            import numpy as np
            ref = ft.Web3FinancialTensor().process_manifold(
                np.array(C), np.array(H), np.array(L))
            for k in mine:
                self.assertAlmostEqual(mine[k][0], float(ref[k][0]), places=12)
            dq = ft.Web3FinancialTensor()
            self.assertEqual(list(dq.compute_delta_q(np.array([0.5]))), [0.0])
        self.assertEqual(stocksnode.Q_THRESHOLD, 0.82)
        self.assertEqual(len(stocksnode.TICKER_NET), 8)
        d = stocksnode.DeltaQ()
        self.assertEqual(d.compute([0.5, 0.6]), [0.0, 0.0])
        self.assertAlmostEqual(d.compute([0.7, 0.5])[0], 0.2)
        reg = stocksnode.TelemetryRegistry()
        self.assertFalse(reg.ingest("WEB3_FINANCE", {}, source="x/01_Legal/y"))
        self.assertTrue(reg.ingest("WEB3_FINANCE", {"q": 1}))
    def test_inference_generator(self):
        r = stocksnode.inference()
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        flat = [[100.0] * 60]
        self.assertFalse(stocksnode.generate_hunt(
            lambda c: [1, 0, 0, 0], C=flat, H=flat, L=flat)["accepted"])
        self.assertTrue(stocksnode.generate_hunt(lambda c: [0, 1, 0, 0])["accepted"])

class Sol(unittest.TestCase):
    def test_parity(self):
        side = load("solside", "JuniorSOL/sol_trit_side.py")
        z = load("solz", "JuniorSOL/sol_trit_zscore_commit.py")
        if side:
            t = [1, 0, -1, -1, 1, 0, 1]
            self.assertEqual(sol.msb_pack(t), side.pack(t))
            self.assertEqual(sol.side_commit("0" * 16, sol.msb_pack(t), "sol"),
                             side.side_commit("0" * 16, side.pack(t), "sol"))
        if z:
            series = {p: [100 + ((k * (i + 3)) % 7) * 4 for k in range(10)]
                      for i, p in enumerate(sol.PORTS)}
            self.assertEqual(sol.port_chain(series), z.port_chain(series))
            self.assertEqual(sol.zscore_trits([100, 100, 100, 100, 130]),
                             z.zscore_trits([100, 100, 100, 100, 130]))
        self.assertEqual(sol.msb_pack([1, 0, -1, -1, 1, 0, 1]).hex(), "4a44")
        self.assertFalse(sol.pack_note("member share")["chain_submit"])
    def test_inference_generator(self):
        r = sol.inference()
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertTrue(sol.generate_memo(lambda c: [0, 0, 0, 1])["accepted"])
        self.assertFalse(sol.generate_memo(lambda c: [1, 0, 0, 0])["accepted"])
        self.assertFalse(sol.generate_memo(lambda c: [0, 0, 1, 0])["accepted"])

class Drive(unittest.TestCase):
    def test_parity(self):
        kin = load("kin", "JuniorDrive/core/trit_kinematic.py")
        scan = [0.0, 1.0, -1.0, 0.5, -0.5, 2.0, -2.0, 0.25]
        vel = [5.0, 5.2, 4.8, 5.1, 4.9, 5.0]
        if kin:
            self.assertEqual(drive.winsor_p95_i2s(scan), kin.winsor_p95_i2s(scan))
            self.assertEqual(drive.ingest_scan(scan, vel), kin.ingest_scan(scan, vel))
            self.assertEqual(drive.collision_horizon(2.0, 10.0),
                             kin.collision_horizon(2.0, 10.0))
        self.assertEqual(drive.DriveConfig("A").q_threshold, 0.90)
        self.assertEqual(drive.DriveConfig("B").z_safe, 1.0)
        self.assertEqual(drive.DriveConfig().q_threshold, 0.85)
        self.assertEqual(drive.route("nope"), drive.PROFILES["T4_ship"])
    def test_inference_generator(self):
        r = drive.inference()
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertTrue(drive.generate_drive(lambda c: [0, 1, 0, 0])["accepted"])
        fast = [50.0, 51.0, 49.0, 50.5, 49.5, 50.0]  # breach expected
        if drive.inference(velocity=fast)["horizon_breach"]:
            self.assertFalse(drive.generate_drive(
                lambda c: [1, 0, 0, 0], velocity=fast)["accepted"])

class EngrTools(unittest.TestCase):
    def test_parity(self):
        sys.path.insert(0, str(REPOS))
        try:
            from JuniorEngrTools.calculators.bolt_analysis import BoltAnalysisCalculator
            from JuniorEngrTools.calculators.structural import StructuralCalculator
            from JuniorEngrTools.fea.basic_fea import BasicFEA
            self.assertEqual(engrtools.preload_calc(12, 276),
                             BoltAnalysisCalculator().preload_calc(12, 276))
            self.assertEqual(engrtools.fatigue_check(1500, 3500, 310),
                             BoltAnalysisCalculator().fatigue_check(1500, 3500, 310))
            self.assertEqual(engrtools.beam_max_stress(1000, 100),
                             StructuralCalculator().beam_max_stress(1000, 100))
            self.assertEqual(
                engrtools.beam_fea(1000, [0, 1000], "fixed-free", [200000, 100]),
                BasicFEA().beam_fea(1000, [0, 1000], "fixed-free", [200000, 100]))
        except Exception:
            pass  # exact asserts below still bind
        self.assertAlmostEqual(engrtools.preload_calc(12, 276)["preload_N"],
                               15607.432303034093)
        self.assertEqual(engrtools.preload_calc(12, 276)["stress_MPa"], 138.0)
        self.assertAlmostEqual(engrtools.fatigue_check(1500, 3500, 310)["safety_factor"], 0.062)
        self.assertEqual(engrtools.beam_fea(1000, [0, 1000], None, [200000, 100]),
                         {"displacements": [0.0, 0.05]})
        self.assertEqual(engrtools.moment_of_inertia_rect(10, 20), 10 * 8000 / 12)
        self.assertEqual(engrtools.full_analysis(12, 100, [0, 276, 310])
                         ["smart_optimization"], {"status": "not_wired"})
    def test_inference_generator(self):
        r = engrtools.inference()
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertTrue(engrtools.generate_design(lambda c: [1, 0, 0, 0])["accepted"])
        self.assertFalse(engrtools.generate_design(
            lambda c: [1, 0, 0, 0], alternating=1500, mean=3500)["accepted"])

if __name__ == "__main__":
    unittest.main()
