# SPDX-License-Identifier: MIT
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend.triton_tile import (FORMATS, autotune, bench_cpu, configs, cost,
                                 inference, tile_bytes, tiled_trit_gemv,
                                 _seeded_trits)

class T(unittest.TestCase):
    def test_search_space(self):
        self.assertEqual(len(configs()), 5 * 4 * 4 * 4 * 4)
    def test_tile_budget_prune(self):
        big = {"BLOCK_M": 256, "BLOCK_N": 128, "BLOCK_K": 256,
               "num_warps": 8, "num_stages": 4}
        self.assertGreater(tile_bytes(big, 16, 8), 32768)   # fp16 illegal
        # act tile (BN*BK int8) dominates: 4*(16384+32768) exact
        self.assertEqual(tile_bytes(big, 2, 8), 196608)
        a = autotune(3072, 128, 3072, fmt="fp16")
        b = autotune(3072, 128, 3072, fmt="i2s")
        self.assertLess(a["configs_legal"], b["configs_legal"])  # density buys tiles
        self.assertTrue(all(t["legal"] for t in b["top"]))
    def test_density_traffic_exact(self):
        cfg = {"BLOCK_M": 64, "BLOCK_N": 64, "BLOCK_K": 64,
               "num_warps": 4, "num_stages": 2}
        i2s = cost(cfg, 3072, 128, 3072, fmt="i2s")
        fp16 = cost(cfg, 3072, 128, 3072, fmt="fp16")
        self.assertEqual(FORMATS["fp16"] / FORMATS["i2s"], 8)  # stored 8x vs fp16
        self.assertLess(i2s["traffic_bytes"], fp16["traffic_bytes"])
        self.assertGreater(i2s["arith_intensity_ops_per_byte"],
                           fp16["arith_intensity_ops_per_byte"])
    def test_autotune_cache_key(self):
        a = autotune(192, 1, 192); b = autotune(192, 1, 192)
        self.assertFalse(a["cache_hit"]); self.assertTrue(b["cache_hit"])
        self.assertEqual(a["best"], b["best"])
    def test_tiled_gemv_exact_tails(self):
        w = _seeded_trits(37, 53); acts = [(i % 7) - 3 for i in range(53)]
        ref = [sum(w[r][c] * acts[c] for c in range(53)) for r in range(37)]
        for bm, bk in ((16, 32), (32, 64), (128, 256), (1, 1)):
            self.assertEqual(tiled_trit_gemv(w, acts, bm, bk), ref)
    def test_bench_cpu_labelled(self):
        b = bench_cpu(256, 128, repeats=2)
        self.assertIn("not GPU", b["label"])
        self.assertTrue(all(c["exact"] for c in b["configs"].values()))
    def test_inference_no_gpu_claim(self):
        r = inference()
        self.assertFalse(r["gpu_claim"])
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertFalse(r["flags"]["model_pull"])

if __name__ == "__main__":
    unittest.main()
