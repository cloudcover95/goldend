import unittest
from goldend.protocol_training113 import (
    soft_meteor_native_centroids, pack86_sign_soft_centroids,
    junior_absmean, evaluate, protocol_training_status, BAR, EXACT_SLICE1)
class T(unittest.TestCase):
    def test_exact_beats_bar_record(self):
        self.assertGreater(EXACT_SLICE1, BAR)
        s = protocol_training_status()
        self.assertEqual(s["epochs_adopted"], 1)
        self.assertFalse(s["routing_default"]); self.assertFalse(s["watts_measured"])
    def test_centroids_and_eval(self):
        rows = {"a": [(1,0,-1,1)]*4, "b": [(-1,0,1,-1)]*4}
        c = soft_meteor_native_centroids(rows)
        self.assertEqual(c["a"], (1,0,-1,1))
        e = evaluate(c, [(1,0,-1,1),(-1,0,1,-1)], ["a","b"])
        self.assertEqual(e["acc"], 1.0)
        self.assertEqual(pack86_sign_soft_centroids(rows)["b"], (-1,0,1,-1))
    def test_rejected_not_repaired(self):
        with self.assertRaises(ValueError): junior_absmean([float("nan")])
        with self.assertRaises(ValueError):
            soft_meteor_native_centroids({"a": [(2,0,0,0)]})
if __name__ == "__main__": unittest.main()
