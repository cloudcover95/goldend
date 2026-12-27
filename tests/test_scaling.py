# SPDX-License-Identifier: MIT
import math, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "repos/JuniorHome"))
from goldend.scaling import (CONFIGS, budget, tile_32kb, memsys_fetch_tile,
                             sorting_1080p, claim_audit, flip, inference)
from goldend.web3node import scaling_rail

class T(unittest.TestCase):
    def test_4b_parity_brain_4b(self):
        try:
            from ports.brain.brain_4b import architecture_budget
        except ImportError:
            self.skipTest("Sibling JuniorHome ports.brain.brain_4b not on PYTHONPATH")
        a, b = architecture_budget(), budget("4B")
        self.assertEqual(a["total_params"], b["total_params"])  # 3322088448
        self.assertAlmostEqual(a["total_model_gb"], b["model_tq2_gib"], places=3)
        self.assertAlmostEqual(a["est_residency_32k_gb"],
                               b["residency_gib"]["32768"], places=3)
    def test_scale_table_exact(self):
        expect = {"6M": 6394560, "4B": 3322088448,
                  "12B": 12279280640, "24B+": 24142064128}
        for k, n in expect.items():
            self.assertEqual(budget(k)["total_params"], n, k)
        self.assertTrue(budget("24B+")["fits_gib"]["16"])
        self.assertGreater(budget("6M")["bw_ceiling_tok_s"],
                           budget("24B+")["bw_ceiling_tok_s"])
    def test_density_derivation(self):
        self.assertAlmostEqual(32 / math.log2(3), 20.19, places=2)  # theory only
        self.assertEqual(32 / 2, 16)                                  # stored I2_S
        self.assertAlmostEqual(32 / 2.25, 14.22, places=2)            # TQ2_0
    def test_tile_32kb(self):
        t = tile_32kb("4B")
        self.assertEqual(t["capacity"]["i2s_trits"], 131072)
        self.assertEqual(t["capacity"]["fp32_params"], 8192)
        self.assertEqual(t["gemv_rows_per_tile"], 38)
        self.assertEqual(budget("4B")["per_layer_i2s_tiles_32kb"], 768)
        self.assertEqual(tile_32kb("6M")["gemv_rows_per_tile"], 678)
    def test_memsys_fetch_tile(self):
        m = memsys_fetch_tile()
        self.assertEqual((m["docs_per_32kb_tile"], m["corpus_tiles"]), (4096, 2))
        self.assertTrue(m["strat384_fits_tile"])
    def test_sorting(self):
        s = sorting_1080p()
        self.assertEqual(s["pixels"], 2073600); self.assertEqual(s["tiles_32kb"], 507)
        self.assertAlmostEqual(s["radix4_ms_at_bandwidth"], 1.106, places=3)
    def test_claim_verdicts(self):
        v = [c["verdict"] for c in claim_audit()]
        self.assertEqual(v, ["partially_derived", "overstated_as_stored",
                             "unmeasured", "derived_with_method_caveat",
                             "not_derivable_as_stated"])
    def test_flip_and_rail_gate(self):
        self.assertTrue(flip("12B")["accepted"])
        self.assertFalse(flip("12B", generator=lambda c: [1, 1, 1, 1])["accepted"])
        r = scaling_rail("24B+")
        self.assertTrue(r["accepted"]); self.assertFalse(r["chain"])
        self.assertEqual(r["gaia_hex"], "95")
        with self.assertRaises(ValueError): flip("70B")
    def test_inference_receipt_flags(self):
        r = inference("6M")
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertFalse(any(v for k, v in r["receipt"]["flags"].items()
                             if k != "svd_removed"))
        self.assertEqual(inference("6M")["receipt"]["close"], r["receipt"]["close"])
if __name__ == "__main__":
    unittest.main()

class FPGA(unittest.TestCase):
    def test_base243_codec_golden(self):
        from goldend.scaling import pack_trits5, unpack_trits5
        import random; random.seed(7)
        t = [random.choice([-1, 0, 1]) for _ in range(10003)]
        p = pack_trits5(t)
        self.assertEqual(unpack_trits5(p, len(t)), t)  # bit-exact golden
        self.assertEqual(len(p), 2001)                  # 1.6 bpw
        with self.assertRaises(ValueError): unpack_trits5(bytes([243]), 5)
    def test_kev_arithmetic(self):
        from goldend.scaling import fpga_kev_audit, compiler_bound
        a = fpga_kev_audit()
        self.assertEqual(a["int4_weight_mb"], 1.58)
        self.assertEqual(a["cliff_params_int4_at_on_chip"], 6000000)
        self.assertEqual(a["capacity_params_at_on_chip"]["ternary_base243_1p6bpw"], 15000000)
        self.assertEqual(a["capacity_params_at_on_chip"]["ternary_i2s_2bpw"], 12000000)
        self.assertEqual(a["extension_vs_int4"], 2.5)
        self.assertFalse(compiler_bound(10_000_000, 4)["resident_on_chip"])
        self.assertTrue(compiler_bound(10_000_000, 1.6)["resident_on_chip"])
        # DDR streaming bound >> Arm 11 tok/s: cliff = losing accelerator
        self.assertGreater(compiler_bound(6_300_000, 4, batch=1)["bound_tok_s"], 1000)
