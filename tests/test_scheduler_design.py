# SPDX-License-Identifier: MIT
import unittest
from goldend.scheduler_design import (LANES, stagger, audit_lane,
                                      audit_lanes, inference,
                                      alignment_block, channel_lane_plan)

GOOD = ("old registry25/no-sea text\n" + alignment_block())

class TestSchedulerDesign(unittest.TestCase):
    def test_22_lanes(self):
        self.assertEqual(len(LANES), 22)
        kinds = [k for _, k, _ in LANES.values()]
        self.assertEqual(kinds.count("original"), 11)
        self.assertEqual(kinds.count("builder"), 11)

    def test_stagger(self):
        s = stagger()
        self.assertEqual(s["daily_lanes"], 21)
        self.assertGreaterEqual(s["min_gap_min"], 25)
        self.assertEqual(sum(g["gap_min"] for g in s["gaps"]), 1440)

    def test_audit_lane_superseded_stale_ok(self):
        r = audit_lane("x", GOOD)
        self.assertTrue(r["ok"], r)
        self.assertGreaterEqual(r["stale_superseded_blocks"], 0)

    def test_audit_lane_missing_required_fails(self):
        r = audit_lane("x", "## Alignment old\nregistry28 only")
        self.assertFalse(r["ok"])
        self.assertIn("close_256", r["missing_required"])

    def test_audit_lanes_missing_flagged(self):
        a = audit_lanes({"land": GOOD})
        self.assertEqual(a["ok_lanes"], 1)
        self.assertEqual(len(a["missing_lanes"]), 21)

    def test_alignment_block_self_audits(self):
        b = alignment_block()
        self.assertIn("2026-12-27p", b)
        r = audit_lane("x", b)
        self.assertTrue(r["ok"], r)
    def test_channel_lane_plan_combined(self):
        plan = channel_lane_plan()
        self.assertTrue(plan["all_lanes_known"])
        self.assertEqual(set(plan["channels"]),
                         {"fetch","drive","memsys","omega","agi"})
        self.assertEqual(plan["channels"]["memsys"]["slot"], 5)
        self.assertEqual(plan["channels"]["agi"]["layout_examples"]["0.5"],
                         "bitcos")
        self.assertIn("memsys_clone", plan["gates_held"])
    def test_inference(self):
        r = inference()
        self.assertEqual(r["protocol"], "goldend-osai-omega/1")
        self.assertFalse(r["watts_measured"])
        self.assertEqual(len(r["close"]), 16)

if __name__ == "__main__":
    unittest.main()
