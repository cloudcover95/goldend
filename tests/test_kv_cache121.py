import sys, unittest
sys.path.insert(0, '/home/hatch/workspace/juniorcloud/goldend')
from goldend.kv_cache121 import KVCache, route_score, gate_for, freedman_hist, kv_cache121_status

class TestKVCache121(unittest.TestCase):
    def test_gate_scaling(self):
        self.assertEqual(gate_for(64), -320)
        self.assertEqual(gate_for(32), -160)
    def test_route_key(self):
        self.assertEqual(route_score([1, 1], [1, 1]), 22)
        self.assertEqual(route_score([1, 1], [-1, -1]), -58)
    def test_freedman_hist(self):
        self.assertEqual(freedman_hist([1, 0, -1], [1, 0, -1]), 0.0)
        self.assertGreater(freedman_hist([1, 1, 1], [-1, -1, -1]), 1.0)
    def test_cull_gate_and_redundancy(self):
        c = KVCache(dim=64, budget=10)
        q = [1] * 64
        c.append(0, [1] * 64, [1.0])
        c.append(1, [1] * 64, [2.0])          # redundant twin
        c.append(2, [-1] * 64, [3.0])          # below gate vs q
        r = c.cull(q)
        self.assertEqual(r["kept"], 1)
        self.assertEqual(c.stats["culled_redundant"], 1)
        self.assertEqual(c.stats["culled_gate"], 1)
    def test_flagstaff_pinned_survives(self):
        c = KVCache(dim=64, budget=2)
        c.append(0, [-1] * 64, [9.0], pinned=True)   # terrible score, pinned
        c.append(1, [1] * 64, [1.0])
        c.append(2, [1] * 64, [2.0])
        c.cull([1] * 64)
        poss = [e["pos"] for e in c.entries]
        self.assertIn(0, poss)
    def test_locked_never_evicts(self):
        c = KVCache(dim=64, budget=1, max_age=0)
        c.append(0, [-1] * 64, [9.0], pinned=True, locked=True)
        for i in range(1, 6):
            c.append(i, [1] * 64, [float(i)])
        c.cull([1] * 64)
        self.assertIn(0, [e["pos"] for e in c.entries])
    def test_cold_roundtrip_shape(self):
        c = KVCache(dim=4)
        e = {"k": [1, 0], "v": [0.9, -0.8, 0.1, 0.0]}
        back = c.cold_load(c.cold_store(e))
        self.assertEqual(len(back), 4)
    def test_status(self):
        st = kv_cache121_status()
        self.assertFalse(st["trained_mask_network"])
        self.assertEqual(st["ecosystem_modules"], 133)
if __name__ == "__main__":
    unittest.main()
