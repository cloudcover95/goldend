# SPDX-License-Identifier: MIT
import hashlib
import pathlib
import random
import tempfile
import unittest

from goldend.ecosystem import MODULE_MAP, audit
from goldend.jepa_pipe128 import (
    DIM, LAMBDA_MILLI, JepaPipe, WeightsMount, bench_fixture,
    fixture_sequence, inference, jepa_pipe128_status,
    lambda_config, mcp_tools, run_pipe, verify_run)


def fixture_mount():
    m = WeightsMount(seed=128)
    m.use_fixture()
    return m


class TestJepaPipe128(unittest.TestCase):
    def test_ecosystem_registered(self):
        self.assertIn("jepa_pipe128", MODULE_MAP)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 146)
        self.assertEqual(len(MODULE_MAP), 146)

    def test_lambda_config_identity(self):
        cfg = lambda_config()
        self.assertEqual(cfg["lambda_milli"], 500)
        self.assertEqual(LAMBDA_MILLI, 500)
        self.assertEqual(cfg["nominal_count"], 3)
        self.assertTrue(all(v["verdict"] == "NOMINAL"
                            for v in cfg["gate121_verdicts"]))
        self.assertEqual(cfg["default_flip"],
                         "operator_call_never_silent")

    def test_absent_weights_never_faked(self):
        m = WeightsMount()
        self.assertEqual(m.status()["weights_state"], "absent")
        seq = fixture_sequence()
        out = JepaPipe().run_sequence(seq["context"],
                                      seq["targets"])
        self.assertEqual(out["summary"]["abstentions"],
                         out["summary"]["horizon"])
        self.assertTrue(all(s["reason"] == "weights_absent"
                            for s in out["steps"]))

    def test_fixture_pipe_scores_and_seals(self):
        seq = fixture_sequence(shape="land")
        result = run_pipe(seq["context"], seq["targets"],
                          action_rows=seq["actions"],
                          mount=fixture_mount(), seed=128)
        self.assertTrue(verify_run(result))
        self.assertEqual(result["receipt"]["votes_passed"], 6)
        s = result["run"]["summary"]
        self.assertEqual(s["scored_steps"], 6)
        self.assertIsNotNone(s["cos_pred_mean_milli"])
        self.assertIsNotNone(
            s["cos_delta_vs_persistence_milli"])
        self.assertEqual(result["seal_body"]["weights_state"],
                         "fixture")
        self.assertFalse(result["seal_body"]["train"])

    def test_deterministic_rerun_exact(self):
        seq = fixture_sequence(shape="sea")
        a = run_pipe(seq["context"], seq["targets"],
                     action_rows=seq["actions"],
                     mount=fixture_mount(), seed=128)
        b = run_pipe(seq["context"], seq["targets"],
                     action_rows=seq["actions"],
                     mount=fixture_mount(), seed=128)
        self.assertEqual(a["close_256"], b["close_256"])
        self.assertEqual(a["trit256_close"], b["trit256_close"])

    def test_tamper_fails(self):
        seq = fixture_sequence()
        result = run_pipe(seq["context"], seq["targets"],
                          mount=fixture_mount(), seed=128)
        result["seal_body"]["abstentions"] += 1
        self.assertFalse(verify_run(result))

    def test_horizon_abstention(self):
        ctx = [[1] * DIM, [-1] * DIM, [1, -1] * 32,
               [-1, 1] * 32]
        out = JepaPipe(mount=fixture_mount()).predict(ctx)
        self.assertTrue(out["abstained"])
        self.assertEqual(out["reason"],
                         "context_below_horizon_gate")

    def test_action_conditioning_changes_prediction(self):
        seq = fixture_sequence()
        pipe = JepaPipe(mount=fixture_mount())
        plain = pipe.predict(seq["context"])
        acted = pipe.predict(seq["context"],
                             action_row=seq["actions"][0])
        self.assertFalse(plain["abstained"])
        self.assertTrue(acted["action_conditioned"])
        self.assertNotEqual(plain["pred_latent"],
                            acted["pred_latent"])

    def test_train_attempt_rejected_fail_closed(self):
        m = WeightsMount()
        with self.assertRaises(ValueError):
            m.set_train(True)
        with self.assertRaises(ValueError):
            m.configure(train=True)
        self.assertFalse(m.set_train(False))

    def test_no_acquisition_symbols_in_source(self):
        src = pathlib.Path(
            "goldend/jepa_pipe128.py").read_text().lower()
        for symbol in ("socket", "fetch", "urllib", "requests",
                       "download", "pull", "http"):
            self.assertNotIn(symbol, src, symbol)

    def _weights_file(self, root, data=b"open-weights-probe"):
        p = pathlib.Path(root) / "weights.bin"
        p.write_bytes(data)
        return [{"kind": "weights", "path": "weights.bin",
                 "sha256": hashlib.sha256(data).hexdigest(),
                 "bytes": len(data)}]

    def test_mount_verified_with_loader(self):
        with tempfile.TemporaryDirectory() as root:
            entries = self._weights_file(root)
            rng = random.Random(7)
            loader = lambda r, e: (
                [[rng.uniform(-1, 1) for _ in range(DIM)]
                 for _ in range(DIM)],
                [[rng.uniform(-.5, .5) for _ in range(DIM)]
                 for _ in range(DIM)])
            m = WeightsMount()
            st = m.mount(entries, root, loader=loader)
            self.assertEqual(st["weights_state"], "mounted")
            seq = fixture_sequence()
            out = JepaPipe(mount=m).run_sequence(
                seq["context"], seq["targets"])
            self.assertEqual(out["weights_state"], "mounted")

    def test_mount_unloaded_without_loader(self):
        with tempfile.TemporaryDirectory() as root:
            m = WeightsMount()
            st = m.mount(self._weights_file(root), root)
            self.assertEqual(st["weights_state"],
                             "mounted_unloaded")

    def test_mount_bad_hash_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            entries = self._weights_file(root)
            entries[0]["sha256"] = "0" * 64
            m = WeightsMount()
            st = m.mount(entries, root,
                         loader=lambda r, e: ([], []))
            self.assertEqual(st["weights_state"], "rejected")

    def test_mount_missing_manifest_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            m = WeightsMount()
            st = m.mount([{"kind": "config", "path": "c.json",
                           "sha256": "a" * 64, "bytes": 1}],
                         root)
            self.assertEqual(st["weights_state"], "rejected")
            with self.assertRaises(ValueError):
                WeightsMount().mount(
                    [{"kind": "weights", "path": "w.bin",
                      "sha256": "short", "bytes": 1}], root)

    def test_bench_fixture_labelled(self):
        bench = bench_fixture()
        for shape in ("land", "sea"):
            self.assertTrue(bench[shape]["synthetic"])
            self.assertTrue(bench[shape]["verified"])
            self.assertEqual(bench[shape]["weights_state"],
                             "fixture")

    def test_status_read_only_mcp(self):
        st = jepa_pipe128_status()
        self.assertEqual(st["weights"]["weights_state"], "absent")
        self.assertEqual(st["mcp_write_tools"], [])
        self.assertTrue(all(not t["write"] for t in mcp_tools()))
        self.assertFalse(st["flags"]["train"])

    def test_inference_surface(self):
        out = inference()
        self.assertTrue(out["verified"])
        self.assertEqual(out["ecosystem_modules"], 146)


if __name__ == "__main__":
    unittest.main()
