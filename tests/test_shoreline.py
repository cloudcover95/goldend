# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
sys.path.insert(0, os.path.join(
    os.path.dirname(__file__), ".."))
import shoreline as s


class T(unittest.TestCase):
    def test_trees(self):
        self.assertEqual(len(s.TREES), 7)

    def test_nodes_edges(self):
        self.assertEqual(len(s.rows()), 98)
        self.assertEqual(len(s.edges()), 91)

    def test_registry(self):
        reg = [r for r in s.rows()
               if r["tree"] == "registry"]
        self.assertEqual(len(reg), 30)
        states = {r["node"]: r["state"] for r in reg}
        self.assertEqual(
            states["slot26:JuniorLand"], "pin:live")
        self.assertEqual(
            states["slot23:FrameForge"], "pin:gated")
        self.assertEqual(
            states["slot25:JuniorSolana"], "archived")
        self.assertEqual(
            states["slotNone:JuniorLandSea"],
            "pin:probe-only")

    def test_dim64_rows(self):
        for r in s.rows():
            self.assertEqual(len(r["trits"]), 64)
            self.assertEqual(r["present_mask"], 63)
            self.assertEqual(len(r["packed"]), 32)

    def test_gaia_ms(self):
        self.assertEqual(s.pack([0, 1, -1, 0]),
                         bytes([0x24]))
        self.assertEqual(s.pack([0, 1, -1, 0], "ms"),
                         bytes([0x49]))

    def test_code3_refused(self):
        with self.assertRaises(ValueError):
            s.unpack(bytes([0x03]), 4)

    def test_absmean_tie_zero(self):
        q = s.junior_absmean([625, 1500, 1500, 1500])
        # 2*625*4 == sum_capped 5000, tie -> 0
        self.assertEqual(q["trits"][0], 0)
        self.assertEqual(q["trits"][1:], [1, 1, 1])

    def test_classify(self):
        self.assertEqual(s.classify(0), "etched")
        self.assertEqual(s.classify(-320), "photon")
        self.assertEqual(s.classify(-321), "passed")
        self.assertEqual(s.classify(500, margin=0),
                         "photon")
        self.assertEqual(
            s.classify(500, present=False), "held")

    def test_run_counts(self):
        rec = s.run()
        self.assertEqual(rec["denominator"], 784)
        self.assertEqual(sum(rec["counts"].values()),
                         784)
        self.assertGreater(rec["counts"]["etched"], 0)
        self.assertGreater(rec["counts"]["passed"], 0)

    def test_top1_self_etched(self):
        for q in s.run()["per_query"]:
            self.assertEqual(q["top1"], q["query"])
            self.assertEqual(q["top1_state"], "etched")
            self.assertGreater(q["margin"], 0)

    def test_weights_absent_labelled(self):
        rec = s.run()
        self.assertTrue(rec["weights_absent"])
        self.assertFalse(rec["trained"])
        self.assertFalse(rec["model_claim"])
        self.assertEqual(rec["inference_kind"],
                         "route_tree")
        self.assertFalse(rec["flags"]["train"])
        self.assertFalse(rec["flags"]["weights_present"])

    def test_bytes_stated(self):
        rec = s.run()
        self.assertEqual(rec["float_bytes"], 98 * 256)
        self.assertEqual(rec["trit_bytes"], 98 * 16)

    def test_split_close_ids(self):
        rec = s.run()
        self.assertEqual(rec["schema"],
                         "juniorllm-inference-run/1")
        self.assertEqual(rec["split_id"],
                         "shoreline278_route_trees_v1")
        self.assertEqual(rec["gate"], -320)
        self.assertEqual(rec["horizon_mz"], 2000)

    def test_destination_unpicked(self):
        rec = s.run()
        self.assertEqual(len(rec["destined"]), 2)
        self.assertFalse(rec["destination_picked"])

    def test_dispatch_refused(self):
        for op in ("train", "live", "write", "vin"):
            with self.assertRaises(ValueError):
                s.dispatch(op)

    def test_dispatch_personal_refused(self):
        with self.assertRaises(ValueError):
            s.dispatch("rows", {"owner_name": "x"})

    def test_mcp_read_only(self):
        for t in s.mcp_tools():
            self.assertTrue(t["read_only"])
            self.assertFalse(t["socket"])
            self.assertFalse(t["server"])

    def test_bench_rerun_exact(self):
        self.assertEqual(s.bench()["close"],
                         s.bench()["close"])
        self.assertEqual(s.bench()["land277_etched"], 0)


if __name__ == "__main__":
    unittest.main()
