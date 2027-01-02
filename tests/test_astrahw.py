import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
import astrahw as a


class T(unittest.TestCase):
    def test_tiers(self):
        self.assertEqual(len(a.HARDWARE), 12)
        for name in a.HARDWARE:
            t = a.tier(name)
            self.assertTrue(t["ok"] and t["within_envelope"])
            self.assertFalse(t["hardware_present"] or t["wired"]
                             or t["actuate"] or t["watts_measured"])

    def test_unknown_tier_deny_logged(self):
        a.DENY_LOG.clear()
        r = a.tier("nope")
        self.assertFalse(r["ok"] or r["silent_deny"])
        self.assertEqual(len(a.DENY_LOG), 1)

    def test_gaia_ms(self):
        self.assertEqual(a.pack([0, 1, -1, 0]), bytes([0x24]))
        self.assertEqual(a.pack([0, 1, -1, 0], "ms"), bytes([0x49]))

    def test_absmean_tie_zero(self):
        r = a.junior_absmean([50] * 32 + [150] * 32)
        self.assertTrue(all(t == 0 for t in r["trits"][:32]))

    def test_budget_held_denominator(self):
        rows = [a._synth(i) for i in range(20)]
        r = a.filter_tier("pico", rows, a._synth(0))
        self.assertEqual(r["denominator"], 20)
        self.assertEqual(r["etched"] + r["photon"] + r["held"], 20)
        self.assertGreaterEqual(r["held"], 4)

    def test_anchor(self):
        row = [0] * 64; row[7] = -900; row[9] = 900
        r = a.anchor(row)
        self.assertEqual((r["anchor"], r["sign"]), (7, -1))

    def test_stage_no_commit(self):
        p = a.stage_plan()
        self.assertFalse(p["commit"])
        self.assertEqual([x["repo"] for x in p["order"]],
                         ["goldend", "JuniorHome"])

    def test_script_refused(self):
        r = a.script([{"op": "actuate"}])
        self.assertFalse(r["ok"])

    def test_script_ops(self):
        r = a.script([{"op": "tier", "tier": "pi5"},
                      {"op": "stage"}, {"op": "status"},
                      {"op": "note", "note": "x"}])
        self.assertTrue(r["ok"])
        self.assertEqual(r["denominator"], 4)

    def test_bench(self):
        b = a.bench()
        self.assertEqual(b["denominator"], 400)
        self.assertEqual(b["etched"] + b["photon"] + b["held"], 400)
        self.assertEqual(b["tiers"], 12)
        self.assertEqual(a.bench()["close"], b["close"])


if __name__ == "__main__":
    unittest.main()
