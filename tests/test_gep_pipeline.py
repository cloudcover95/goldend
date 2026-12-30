import unittest
from goldend.gep_pipeline import (channel_pipeline, all_channels,
    pack_blocks, compute_dispatch, mce_mcp_surface, MCP_TOOLS)
from goldend.ecosystem import audit

class TestGepPipeline(unittest.TestCase):
    def test_all_channels_roundtrip_gates(self):
        r = all_channels()
        self.assertTrue(r["all_roundtrip_exact"])
        self.assertEqual(set(r["channels"]),
                         {"fetch","drive","memsys","omega","agi"})
        self.assertEqual(r["gates_held"], ["memsys_clone","omega_repo"])
        for v in r["channels"].values():
            self.assertFalse(any(v["flags"][k] for k in ("mint","socket","fetch","model_pull","ue5_launch","ml_kem")))
            self.assertEqual(v["mce_mcp"]["mcp"]["write_tools"], [])
            self.assertEqual(v["mce_mcp"]["stonefield"]["cells"], 96)
            self.assertEqual(v["receipt"]["votes_passed"], 6)
    def test_block_adaptive_mixed_z(self):
        dense = [1,-1,1,1,-1,1,0,1]*8
        sparse = [0]*58 + [1,-1,1,-1,1,-1]
        mid = [0]*32 + [1,-1]*16
        r = pack_blocks([dense, sparse, mid]*4)
        self.assertTrue(r["roundtrip_exact"])
        self.assertLess(r["adaptive_bytes"], r["best_single_bytes"])
        self.assertGreater(r["saving_vs_best_single_frac"], 0)
    def test_hot_layout_i2s(self):
        r = pack_blocks([[1,0,-1,1]*16], hot=True)
        self.assertEqual(r["layout_hist"], {"i2s_gaia": 1})
    def test_compute_dispatch_labels(self):
        self.assertEqual(compute_dispatch(128)["pick"], "T0_stdlib")
        d = compute_dispatch(10**6, hot=True)
        self.assertIn(d["pick"], ("T1_numpy_optional","T2_c11_optional"))
    def test_mce_mcp_surface(self):
        s = mce_mcp_surface([1,0,-1]*21 + [1], [[1,0,-1]*21+[1]])
        self.assertEqual(s["mcp"]["transport"], "stdio")
        self.assertFalse(s["mcp"]["socket"])
        self.assertEqual(len(MCP_TOOLS), 5)
        self.assertEqual(s["fieldcore"]["status"]["cap"], 64)
    def test_ecosystem65(self):
        a = audit(); self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 146)
    def test_bad_channel_rejected(self):
        with self.assertRaises(ValueError):
            channel_pipeline("nope", "text", "x")
if __name__ == "__main__": unittest.main()
