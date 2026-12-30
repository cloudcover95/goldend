import unittest
from goldend.scaling_roofline114 import (
    SCALES, HOSTS, FORMATS_BPW, BITCOS_Z, EFFICIENCY_BAND,
    footprint, footprints, resident, training_memory, roofline,
    shard_count, shards, diversification_map, slice1_correction,
    scaling_roofline_status, inference)
from goldend.ecosystem import audit, MODULE_MAP

class T(unittest.TestCase):
    def test_footprint_arithmetic(self):
        f4 = footprint("4B")["gb"]
        self.assertEqual(f4["fp16"], 8.0)
        self.assertEqual(f4["i2s"], 1.0)
        self.assertEqual(f4["tq1_base243_approx"], 0.845)      # 1.69bpw
        self.assertEqual(f4["base243_canonical"], 0.8)         # 1.6bpw
        self.assertEqual(f4["bitcos"], 0.7425)                 # 2-0.515
        self.assertAlmostEqual(FORMATS_BPW["bitcos"], 2.0 - BITCOS_Z)
        self.assertEqual(footprint("128B")["gb"]["i2s"], 32.0)
        self.assertEqual(footprint("6M")["gb"]["fp16"], 0.012)
        self.assertEqual(list(footprints()), list(SCALES))
        for label, n in SCALES.items():
            self.assertEqual(footprint(label)["params"], n)
            self.assertLess(footprint(label)["gb"]["bitcos"],
                            footprint(label)["gb"]["base243_canonical"])
            self.assertLess(footprint(label)["gb"]["base243_canonical"],
                            footprint(label)["gb"]["tq1_base243_approx"])
            self.assertLess(footprint(label)["gb"]["tq1_base243_approx"],
                            footprint(label)["gb"]["i2s"])

    def test_labels_unmeasured(self):
        s = scaling_roofline_status()
        self.assertEqual(s["protocol"], "goldend-osai-omega/1")
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertTrue(all(v is False for k, v in s["flags"].items()
                            if k != "svd_removed"))
        self.assertEqual(s["ecosystem_modules"], 65)
        self.assertEqual(s["basis"], "theoretical_unmeasured")
        self.assertFalse(s["watts_measured"]); self.assertFalse(s["m4_claimed"])
        self.assertIn("approx", footprint("4B")["tq1_label"])
        self.assertIn("1.6", footprint("4B")["tq1_label"])
        r = resident("4B")
        self.assertIn("approx", r["label_approx"])
        self.assertAlmostEqual(
            r["resident_gb_approx"],
            r["i2s_gb"] + r["kv8k_gb_approx"] + r["head_fp16_gb_approx"],
            places=6)
        self.assertEqual(r["kv_ctx"], 8192)

    def test_roofline_and_gops_wall(self):
        # ceiling = BW / I2S_GB; 4B I2S = 1.0GB so ceiling == BW
        for host, h in HOSTS.items():
            rl = roofline(host, "4B")
            self.assertEqual(rl["ceiling_tok_s"], h["bw_gbs"])
            self.assertEqual(rl["band_tok_s"],
                             [round(h["bw_gbs"] * EFFICIENCY_BAND[0], 4),
                              round(h["bw_gbs"] * EFFICIENCY_BAND[1], 4)])
            # GOPS wall: 4 x BW at I2_S, scale-independent
            self.assertEqual(rl["gops_required_at_ceiling"],
                             round(4 * h["bw_gbs"], 4))
            self.assertFalse(rl["watts_measured"])
            self.assertFalse(rl["m4_claimed"])
        self.assertEqual(roofline("M4", "128B")["ceiling_tok_s"], 3.75)
        self.assertEqual(roofline("RPi5", "128B")["band_tok_s"],
                         [round(0.4375 * 0.45, 4), round(0.4375 * 0.60, 4)])
        self.assertEqual(roofline("M4Ultra", "32B")["gops_for_10_tok_s"],
                         320.0)

    def test_training_memory(self):
        t = training_memory("4B")
        self.assertEqual(t["qat_full_gb"], 64.0)          # 16B/param
        self.assertEqual(t["qat_bytes_per_param"], 16.0)
        self.assertEqual(t["lora_trainable_params_approx"],
                         2 * 16 * 3072 * 32 * 2)
        self.assertLess(t["frozen_lora_total_gb_approx"], t["qat_full_gb"])
        self.assertGreater(t["qat_over_frozen_lora_ratio"], 10)
        self.assertEqual(training_memory("128B")["qat_full_gb"], 2048.0)

    def test_shards(self):
        self.assertEqual(shard_count(8.0, 8.0), 1)
        self.assertEqual(shard_count(8.01, 8.0), 2)
        s128 = shards("128B")["shards_by_host"]   # resident ~35.49GB
        self.assertEqual(s128["RPi5"], 3)         # ceil(35.49/16)
        self.assertEqual(s128["RK3588"], 2)       # ceil(35.49/32)
        self.assertEqual(s128["Orin"], 5)         # ceil(35.49/8)
        self.assertEqual(s128["RTX3060Ti"], 5)
        self.assertEqual(s128["M4"], 3)
        self.assertEqual(s128["M4Max"], 1)
        self.assertEqual(s128["M4Ultra"], 1)
        self.assertEqual(s128["Panther"], 1)
        self.assertTrue(all(v == 1 for v in shards("4B")["shards_by_host"].values()))
        with self.assertRaises(ValueError): shard_count(1.0, 0)
        with self.assertRaises(ValueError): roofline("nope", "4B")
        with self.assertRaises(ValueError): footprint("7B")

    def test_diversification_and_slice1(self):
        d = diversification_map()
        self.assertEqual(d["registry"],
                         {"slots": 28, "pin_live": 22, "land_slot": 26,
                          "sea_slot": 27, "goldend_slot": 28})
        self.assertEqual(d["land"]["layers"], ["L0", "L1"])
        self.assertIn("Touring", d["land"]["surface"])
        self.assertEqual(d["sea"]["layers"], ["L0", "L1-optional"])
        self.assertEqual(d["sea"]["surface"], "SeaCraft")
        self.assertEqual(d["sea"]["slot"], 27)
        self.assertIsNone(d["composite_landsea"]["slot"])
        self.assertEqual(d["composite_landsea"]["pin"], "probe-only")
        self.assertTrue(d["mcp"]["read_only"])
        self.assertEqual(d["mcp"]["write_tools"], [])
        self.assertIn("optional", d["kernel"]["c11"])
        c = slice1_correction()
        self.assertEqual(c["slice1_exact"], 0.5588)
        self.assertEqual(c["bar_base64"], 0.5007)
        self.assertEqual(c["pack86_sign_centroid"], 0.4908)
        self.assertTrue(c["pack86_sign_centroid_falsified_not_exact"])
        self.assertEqual(c["epochs_adopted"], 1)
        self.assertTrue(c["one_epoch_candidate"])
        self.assertFalse(c["routing_default"])

    def test_receipt_and_ecosystem65(self):
        r = inference()
        self.assertEqual(len(r["close"]), 16)
        self.assertEqual(len(r["close_256"]), 64)
        self.assertEqual(r["close"], r["close_256"][:16])
        self.assertEqual(r["receipt"]["close_256"], r["close_256"])
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertIn("scaling_roofline114", MODULE_MAP)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 142)  # stage115 mathforge_scale115
        self.assertEqual(a["modules_on_disk"], 142)

if __name__ == "__main__": unittest.main()
