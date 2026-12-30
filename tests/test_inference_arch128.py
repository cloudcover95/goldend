# SPDX-License-Identifier: MIT
import json
import unittest

from goldend import inference_arch128 as ia
from goldend.ecosystem import MODULE_MAP


class TestInferenceArch128(unittest.TestCase):
    def test_registered_ecosystem150(self):
        self.assertIn("inference_arch128", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 150)

    def test_graph_acyclic_typed_edges(self):
        g = ia.validate_graph()
        self.assertTrue(g["ok"], g)
        self.assertEqual(g["cycle"], [])
        self.assertTrue(
            ia.validate_order(g["topological_order"])["ok"])
        kinds = {kind for _, kind, _ in ia.EDGES}
        self.assertEqual(kinds, set(ia.EDGE_KINDS))

    def test_cycle_detected(self):
        nodes = {"a": dict(ia.NODES["gamma_quant"]),
                 "b": dict(ia.NODES["gamma_quant"])}
        g = ia.validate_graph(
            nodes, (("a", "feeds", "b"), ("b", "feeds", "a")))
        self.assertFalse(g["ok"])
        self.assertEqual(g["cycle"], ["a", "b"])

    def test_node_contracts_train_false_labels(self):
        for name, spec in ia.NODES.items():
            self.assertFalse(spec["train"], name)
            self.assertFalse(spec["model_pull"], name)
            self.assertIn(spec["status"], ia.NODE_STATUSES)
            self.assertIn(spec["weights_state"],
                          ia.WEIGHTS_STATES)
        self.assertEqual(
            ia.NODES["jepa_pipe128"]["weights_state"], "absent")
        self.assertEqual(
            ia.NODES["scorer_modern128"]["status"], "candidate")

    def test_run_record_from_pipe_receipt(self):
        rec = ia.run_record_from_receipt(
            "jepa_pipe128",
            {"abstained": True,
             "abstention_reason": "weights_absent",
             "weights_state": "absent",
             "cos_vs_persistence_milli": -119},
            query_shape={"dim": 64, "context_rows": 8},
            policy_id="legacy_gate320_default",
            survivors={"gate": 1323, "ranked": 5},
            hardware_label="x86_python_reference",
            latency_us=6257,
            baseline_label="hashlib_sha256_rounded_us",
            baseline_us=1)
        self.assertTrue(ia.validate_run_record(rec)["ok"])
        line = ia.emit_run_record_jsonl(rec)
        self.assertTrue(line.endswith("\n"))
        self.assertEqual(json.loads(line), rec)

    def test_run_record_rejects_unsafe(self):
        rec = ia.run_record_from_receipt(
            "scorer_modern128", {},
            query_shape={"dim": 64},
            policy_id="legacy_gate320_default", survivors=5,
            hardware_label="x86_python_reference",
            latency_us=45500,
            baseline_label="legacy_fraction_ranking",
            baseline_us=45500)
        self.assertFalse(ia.validate_run_record(
            dict(rec, timestamp=0))["ok"])
        self.assertFalse(ia.validate_run_record(
            dict(rec, cos_vs_persistence_milli=0.5))["ok"])
        missing = {k: v for k, v in rec.items()
                   if k != "evidence"}
        self.assertFalse(ia.validate_run_record(missing)["ok"])
        self.assertFalse(ia.validate_run_record(
            dict(rec, train=True))["ok"])

    def test_bench_and_seal_deterministic(self):
        b = ia.bench()
        self.assertTrue(b["graph_ok"])
        self.assertTrue(b["order_ok"])
        self.assertTrue(b["sample_record_ok"])
        self.assertTrue(b["rejects_all"])
        self.assertTrue(b["cycle_detected"])
        prev = "ac7d4b33df8e23d1de66868bbe72460f42533f886634b19f" \
               "180486cd1b48f075"
        s1, body = ia.seal_architecture(prev)
        s2, _ = ia.seal_architecture(prev)
        self.assertEqual(s1, s2)
        self.assertEqual(sorted(s1), sorted(ia.CLOSE_SHAPE))
        self.assertEqual(body["ecosystem_modules"], 150)
        self.assertFalse(body["train"])

    def test_status_read_only(self):
        s = ia.status()
        self.assertTrue(s["read_only"])
        self.assertEqual(s["write_tools"], [])
        self.assertFalse(s["train"])


if __name__ == "__main__":
    unittest.main()
