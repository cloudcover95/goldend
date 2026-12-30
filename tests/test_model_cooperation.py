# SPDX-License-Identifier: MIT
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend.model_cooperation import (arithmetic, kv_admission,
    plan_cooperation, status)

class ModelCooperation(unittest.TestCase):
    def test_arithmetic(self):
        a = arithmetic()
        self.assertEqual(a["exl3_vs_base243_bpw_ratio"], 1.825)
        self.assertAlmostEqual(a["kv_pool_gib_check"], 2.6221, places=3)
        self.assertAlmostEqual(a["decode_scaling_efficiency_c4"], 0.4894, places=3)
    def test_kv_admission_pages(self):
        r = kv_admission(360384, 32768)
        self.assertEqual(r["verdict"], "admit")
        self.assertEqual(kv_admission(1048576, 32768, pool_tokens=786432)["verdict"],
                         "refuse_exceeds_pool")
        q = kv_admission(393152, 0, active_reserved_pages=5000)
        self.assertEqual(q["verdict"], "queue_until_active_finishes")
    def test_wildcard_endpoint_rejected(self):
        with self.assertRaises(ValueError):
            plan_cooperation(endpoint="http://0.0.0.0:8888/v1")
    def test_unencrypted_session_disk_rejected(self):
        with self.assertRaises(ValueError):
            plan_cooperation(session_disk="nvme_unencrypted")
    def test_track_b_gated_no_cross_fallback(self):
        closed = plan_cooperation(prompt_tokens=100000)
        self.assertEqual(closed["lane"], "track_c_deterministic_fallback")
        self.assertFalse(closed["daemon_contacted"])
        self.assertFalse(closed["model_pulled"])
        open_ = plan_cooperation(prompt_tokens=100000,
                                 operator_weights_present=True)
        self.assertEqual(open_["lane"], "track_b_external_local")
    def test_short_stays_sovereign_and_status(self):
        self.assertEqual(plan_cooperation()["lane"], "track_a_inhouse_or_c")
        s = status()
        self.assertEqual(s["registry"] if "registry" in s else s["jh"]["registry"]["slots"], 28)
        self.assertFalse(any(s["flags"].values()))
        self.assertIsNone(s["external"]["author_measured_external"]["watts"])

if __name__ == "__main__":
    unittest.main()
