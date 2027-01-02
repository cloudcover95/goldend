import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "core"))
try:
    import narwhal as nw
except ImportError:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "core"))
    import narwhal as nw

class Narwhal(unittest.TestCase):
    def test_gaia_ms(self):
        self.assertEqual(nw.pack_gaia([0,1,-1,0]), 0x24)
        self.assertEqual(nw.pack_ms([0,1,-1,0]), 0x49)
    def test_absmean_gamma(self):
        self.assertEqual(nw.junior_absmean([1000,-1000]), [1,-1])
        g = nw.gamma_ledger([1000,-1000])
        self.assertEqual((g["sum_capped"], g["n"]), (2000, 2))
    def test_anchor_sparse_present(self):
        row = [0]*64; row[5] = 900; row[9] = -900; row[20] = 100
        self.assertEqual(nw.anchor(row), 5)  # tie lowest
        mask = [1]*64; mask[5] = 0
        self.assertEqual(nw.anchor(row, mask), 9)  # absent skipped
        self.assertIsNone(nw.anchor([0]*64))
    def test_touch_recall_one_cell(self):
        row = [1000]*64
        t = nw.touch(row)
        self.assertEqual(t["ring"], "etched")
        self.assertEqual(t["cells_read"], 64)
        r = nw.recall(row, t)
        self.assertTrue(r["recalled"])
        self.assertEqual(r["cells_read"], 1)
        flipped = [-1000]*64
        self.assertFalse(nw.recall(flipped, t)["recalled"])
    def test_ring_outside_phase(self):
        for phase in (None, "a", "b", 7):
            self.assertEqual(nw.ring_classify(1, phase), "etched")
            self.assertEqual(nw.ring_classify(0, phase), "photon")
            self.assertEqual(nw.ring_classify(-1, phase), "held")
    def test_weights_context(self):
        w = nw.weights_context([1000]*64)
        self.assertTrue(w["weights_absent"])
        self.assertFalse(w["identity_from_weights"])
        self.assertTrue(w["custody"]["promotion_held"])
        with self.assertRaises(ValueError):
            nw.weights_context([1000]*64, mount="live")
    def test_refused_and_float(self):
        for op in ("train","fetch","git","generate"):
            with self.assertRaises(ValueError):
                nw.script([{"op": op}])
        with self.assertRaises(ValueError):
            nw.script([{"op":"ring","margin":1.5}])
    def test_script_deny_logged(self):
        r = nw.script([{"op":"touch","row":[0]*64},
                       {"op":"ring","margin":0}])
        self.assertEqual(len(r["deny_log"]), 1)
        self.assertEqual(r["silent_deny"], 0)
        self.assertEqual(r["photon"], 1)
        self.assertEqual(r["denominator"], 2)
    def test_efficiency_denominator(self):
        b = nw.bench()
        self.assertEqual(b["denominator"], 400)
        self.assertEqual(b["rescan_cells"], 400*4*64)
        self.assertLess(b["touch_cells"], b["rescan_cells"])
        self.assertGreater(b["efficiency_milli"], 1000)
        self.assertEqual(b["etched"]+b["photon"]+b["held"], 400)
    def test_bench_close(self):
        b = nw.bench()
        self.assertEqual(b["close"], nw.bench()["close"])
        self.assertTrue(b["synthetic"])
        self.assertFalse(b["phase_decides"])

if __name__ == "__main__":
    unittest.main()

class Narwhal309(unittest.TestCase):
    def test_spelling_efficiency(self):
        self.assertEqual(nw.SPELLING, "narwhal")
        self.assertEqual(nw.EFFICIENCY_MILLI, 3820)
        inv = nw.inventory()
        self.assertEqual(inv["spelling"], "narwhal")
    def test_script_layering(self):
        r = nw.script([{"op":"touch"},{"op":"touch"},
            {"op":"recall","anchor":0},{"op":"status"}])
        self.assertEqual(r["denominator"], 4)
        self.assertEqual(r["receipts"][1]["layer_depth"], 2)
        self.assertEqual(r["receipts"][3]["layers"], 2)
        self.assertEqual(r["silent_deny"], 0)
    def test_refused_before_run(self):
        with self.assertRaises(ValueError):
            nw.script([{"op":"touch"},{"op":"train"}])
