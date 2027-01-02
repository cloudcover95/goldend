import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import shorearch as m
class T(unittest.TestCase):
    def test_label(self):
        self.assertEqual(m.PUBLIC_LABEL, "shore-inference-run/1")
        self.assertTrue(m.architecture()["label_flip_landed"])
    def test_private_not_read(self):
        f = m.architecture()["flags"]
        self.assertFalse(f["private_repo_read"])
        self.assertFalse(f["private_repo_copied"])
    def test_route_base(self):
        b = m.ROUTE_BASE
        self.assertEqual((b["nodes"], b["edges"], b["etched"], b["denominator"]), (98, 91, 202, 784))
    def test_mount(self):
        self.assertEqual(m.mount_state(), "absent_held")
        self.assertEqual(m.mount_state(True, 6), "mounted_unloaded")
        self.assertEqual(m.mount_state(True, 5), "absent_held")
        self.assertEqual(m.mount_state(injected="a", expected="a"), "loaded_etched")
        self.assertEqual(m.mount_state(injected="a", expected="b"), "absent_held")
    def test_custody(self):
        r = m.script([{"op": "custody"}])["receipts"][0]
        self.assertEqual(r["template_copy_milli"], 474)
        self.assertFalse(r["cap_pass"]); self.assertFalse(r["adopted"])
    def test_eval_gate(self):
        r = m.script([{"op": "eval", "a": [1]*64, "b": [1]*64}])
        self.assertEqual(r["etched"], 1)
        self.assertEqual(r["receipts"][0]["score"], 704)
    def test_refused_first(self):
        with self.assertRaises(ValueError):
            m.script([{"op": "note"}, {"op": "read_private"}])
        with self.assertRaises(ValueError):
            m.script([{"op": "train"}])
    def test_deny_logged(self):
        r = m.script([{"op": "route", "tree": "nope"}])
        self.assertEqual(r["silent_deny"], 0)
        self.assertEqual(len(r["deny_log"]), 1)
    def test_absmean_gaia(self):
        self.assertEqual(m.pack_gaia([0, 1, -1, 0]), 0x24)
        self.assertEqual(m.junior_absmean([0]*64), [0]*64)
    def test_bench(self):
        b = m.bench()
        self.assertEqual(b["denominator"], 400)
        self.assertEqual(b["etched"] + b["passed"], 400)
        self.assertEqual(b["close"], m.bench()["close"])
if __name__ == "__main__":
    unittest.main()
