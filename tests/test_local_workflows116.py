# SPDX-License-Identifier: MIT
import unittest
from goldend.local_workflows116 import *
from goldend.ecosystem import MODULE_MAP
from goldend.scheduler_design import LANES

class T(unittest.TestCase):
    def test_ecosystem85(self):
        self.assertEqual(status()["ecosystem_modules"], 96)
        self.assertEqual(len(MODULE_MAP), 139)
        self.assertEqual(status()["lanes"], 22)
    def test_all_lanes_dag(self):
        for lane in LANES:
            d = lane_dag(lane)
            self.assertEqual(d["order"], list(STAGES))
    def test_cycle_rejected(self):
        with self.assertRaises(ValueError):
            topo_sort([{"id": "a", "deps": ["b"]},
                       {"id": "b", "deps": ["a"]}])
    def test_pack_token_single(self):
        t = pack_builder_token(sorted(LANES))
        self.assertEqual(t["holder"], "pack-chain")
        self.assertEqual(len(t["stage_unpackaged"]), 21)
    def test_track_a_absent_no_silent_fallback(self):
        with self.assertRaises(TrackUnavailable):
            run_workflow(track="track_a")
        r = run_workflow(track="track_a", allow_track_c=True)
        self.assertTrue(r["model"]["route"]["degraded"])
        self.assertEqual(r["model"]["route"]["from"], "track_a")
    def test_track_b_gates(self):
        with self.assertRaises(TrackUnavailable):
            run_workflow(track="track_b",
                         model_callable=lambda c: [1.0] * 64)
        with self.assertRaises(ValueError):
            run_workflow(track="track_b",
                         model_callable=lambda c: [1.0] * 64,
                         operator_weights_present=True,
                         endpoint="http://0.0.0.0:8888/v1")
        r = run_workflow(track="track_b",
                         model_callable=lambda c: [1] * 64,
                         operator_weights_present=True)
        self.assertEqual(r["model"]["route"]["track"], "track_b")
    def test_callable_floats_and_trits(self):
        r = run_workflow(track="track_a",
                         model_callable=lambda c: [0.9, -0.8, 0.0] * 22)
        self.assertEqual(r["model"]["kind"], "floats_junior_absmean")
        with self.assertRaises(ValueError):
            run_workflow(track="track_a",
                         model_callable=lambda c: [float("nan")] * 64)
    def test_full_dag_flagstaff_receipt(self):
        r = run_workflow(track="track_c",
                         chunks=["goldend stars", "sea crab"])
        self.assertEqual(r["stages_run"], list(STAGES))
        self.assertEqual(r["flagstaff"]["passed"], 6)
        self.assertEqual(len(r["receipt"]["close_256"]), 64)
        self.assertTrue(r["dry_run"])
        self.assertFalse(r["juniorllm_overlay"]["present"])
        self.assertFalse(r["flags"]["model_pull"])
    def test_scorer_gate(self):
        self.assertTrue(scorer_key([0]*64, [0]*64)["passes"])
        self.assertEqual(scorer_key([1]*64, [-1]*64)["key"],
                         11 * -64 - 9 * 128)
    def test_swarm_and_rate(self):
        self.assertEqual(swarm_vote([1, 1, 0, -1])["verdict_trit"], 1)
        b = RateBucket(capacity=1.0)
        self.assertTrue(b.take(1.0)); self.assertFalse(b.take(1.0))
        self.assertTrue(b.take(1.0, ticks=20))
if __name__ == "__main__":
    unittest.main()
