# SPDX-License-Identifier: MIT
import importlib.util, math, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend import coach, fetch, climbs, poker

REPOS = Path(__file__).resolve().parents[2] / "repos"

def load(name, rel):
    p = REPOS / rel
    if not p.is_file():
        return None
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(m)
    except Exception:
        return None
    return m

class Coach(unittest.TestCase):
    def test_parity(self):
        hr = load("hr", "JuniorCoach/backend/hr_zones.py")
        rd = load("rd", "JuniorCoach/backend/mvp/readiness.py")
        tl = load("tl", "JuniorCoach/backend/mvp/training_load.py")
        if hr:
            self.assertEqual(coach.zone_table(200, 60), hr.zone_table(200, 60))
            self.assertEqual(coach.zone_for(150, 200, 60), hr.zone_for(150, 200, 60))
        if rd:
            self.assertAlmostEqual(coach.readiness_score(6, 55, 50, 3),
                                   rd.readiness_score(6, 55, 50, 3))
        if tl:
            self.assertAlmostEqual(coach.acwr([100]*21+[200]*7), tl.acwr([100]*21+[200]*7))
        self.assertEqual(coach.zone_table(200, 60)["Z1 recovery"], (130, 144))
        self.assertAlmostEqual(coach.acwr([100]*28), 1.0)
        self.assertEqual(coach.taper_plan(100, 7)[-1], 60.0)
        self.assertAlmostEqual(coach.sweat_rate_l_per_h(60, 59, .5, 1.5), 1.0)
    def test_inference_generator(self):
        r = coach.inference()
        self.assertEqual(r["readiness"], 100.0); self.assertEqual(r["label"], "push")
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertTrue(coach.generate_session(lambda c: [1, 1, 1, 1])["accepted"])
        self.assertFalse(coach.generate_session(lambda c: [1, 0, 0, 0], readiness=30)["accepted"])
        self.assertTrue(coach.generate_session(lambda c: [.9, -.9, .1, 2.0])["accepted"])

class Fetch(unittest.TestCase):
    def test_parity(self):
        gb = load("gb", "JuniorFetch/gaia_bridge.py")
        if gb:
            ref = gb.gaia_receipt("JuniorFetch")
            mine = fetch.inference("JuniorFetch")
            self.assertEqual(mine["i2s_hex"], ref["pack"]["i2s_hex"])
            self.assertEqual(mine["etch"]["active"], ref["pack"]["active"])
        self.assertEqual(fetch.q_mark(1.8), round(1 - math.exp(-9.0), 4))
        mesh = fetch.TritMesh()
        self.assertFalse(mesh.etch("x", z_score=0.01)["etched"])  # below etch 0.50
        mesh.etch("goldend trit mesh local")
        hits = mesh.bit_drift_search("goldend trit mesh local")
        self.assertEqual(hits[0]["drift"], 0.0)
    def test_generator(self):
        self.assertTrue(fetch.generate_query(lambda c: [1, -1, 1, 0]*2)["accepted"])
        self.assertFalse(fetch.generate_query(lambda c: [0]*8)["accepted"])

class Climbs(unittest.TestCase):
    def test_parity(self):
        nav = load("nav", "JuniorClimbs/backend/navmesh_engine.py")
        if nav:
            self.assertEqual(climbs.goto(40, -105, 40.1, -105.1),
                             {**nav.goto(40, -105, 40.1, -105.1), "offline": True})
            self.assertEqual(climbs.compass(90), nav.compass(90))
        self.assertEqual(climbs.ternary_embed(""), [0]*32)
        self.assertAlmostEqual(climbs.cosine_ternary([1, -1], [1, -1]), 1.0)
        lock = climbs.look_lock(0, [{"name": "dry arete", "yaw_deg": 10},
                                    {"name": "icy slab", "yaw_deg": 90}])
        self.assertEqual(lock["mode"], "ar-lock")
        self.assertEqual(lock["locked"]["name"], "dry arete")
    def test_inference_generator(self):
        r = climbs.inference()
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertTrue(climbs.generate_route(lambda c: [1, 1, 1, 0])["accepted"])
        self.assertFalse(climbs.generate_route(lambda c: [1, 1, -1, 0])["accepted"])

class Poker(unittest.TestCase):
    def test_parity(self):
        po = load("po", "JuniorPoker/juniorpoker/pot_odds.py")
        rk = load("rk", "JuniorPoker/juniorpoker/rank.py")
        if po:
            for f in ("pot_odds", "break_even_equity", "mdf", "call_ev"):
                self.assertAlmostEqual(getattr(poker, f)(100, 50) if f != "call_ev"
                                       else poker.call_ev(.4, 100, 50),
                                       getattr(po, f)(100, 50) if f != "call_ev"
                                       else po.call_ev(.4, 100, 50))
        if rk:
            self.assertEqual(poker.seven(list(range(7))), rk.seven(list(range(7))))
            self.assertEqual(poker.five([0, 13, 26, 39, 1]), rk.five([0, 13, 26, 39, 1]))
        self.assertEqual(poker.pot_odds(100, 50), 3.0)
        self.assertEqual(poker.break_even_equity(100, 50), 0.25)
        self.assertAlmostEqual(poker.kelly_fraction(0.6, 1.0), 0.2)
        self.assertEqual(poker.face(0), "Ac")
        self.assertEqual(sorted(poker.shuffle(1, 7)), list(range(52)))
        self.assertEqual(poker.shuffle(1, 7), poker.shuffle(1, 7))
    def test_inference_generator(self):
        r = poker.inference()
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertTrue(r["should_call"])  # ev .4*150-.6*50=30
        self.assertTrue(poker.generate_action(lambda c: [1, 0, 0, 0])["accepted"])
        self.assertFalse(poker.generate_action(lambda c: [1, 0, 0, 0], equity=0.1)["accepted"])

if __name__ == "__main__":
    unittest.main()
