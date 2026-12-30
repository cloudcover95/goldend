# SPDX-License-Identifier: MIT
"""Standing tests for rope_ternary_embed128: schematic table +
synthetic labelling, gaia/MS vectors, Q15 relative-position
bound, requantize drift, two-stage inference + horizon
abstention, crash-safe capability probe contract, dual-tag
Flagstaff seal verify + tamper, ecosystem registration.
"""
import copy
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from goldend.core import pack_i2s_hex
from goldend.ecosystem import MODULE_MAP, audit
from goldend.rope_ternary_embed128 import (
    DIM, build_table, capability_probe, fixture_table, infer,
    parity_exact, project_row, q15_rotation_error,
    relative_score_bound, rope_ternary_embed128_status,
    run_projection, score_q15, serve_projection, verify_run)


def _rng_row(seed):
    rng = random.Random(seed)
    return [rng.choice((-1, 0, 1)) for _ in range(DIM)]


class TestRopeTernaryEmbed128(unittest.TestCase):
    def test_gaia_ms_vectors(self):
        self.assertEqual(pack_i2s_hex([0, 1, -1, 0], "gaia"), "24")
        self.assertEqual(pack_i2s_hex([0, 1, -1, 0], "ms"), "49")
        table = build_table([{
            "row_id": "v", "position": 0, "label": "vec",
            "synthetic": True, "trits": [0, 1, -1, 0] + [0] * 60}])
        self.assertTrue(
            table["rows"][0]["i2s_hex"].startswith("24"))
        self.assertTrue(
            table["rows"][0]["i2s_hex_ms_export_only"]
            .startswith("49"))

    def test_table_schematic_and_sources(self):
        table = fixture_table(seed=128, count=6)
        self.assertEqual(table["schematic_name"],
                         "DS-NOTES-CORPUS-5445-CANONICAL")
        self.assertEqual(table["plane"], "notes")
        self.assertTrue(table["anchor_eligible"])
        self.assertEqual(table["synthetic_count"], 6)
        floats = build_table([{
            "row_id": "f", "position": 0, "label": None,
            "synthetic": False,
            "values": [0.9, -0.9] + [0.01] * 62}])
        self.assertEqual(floats["rows"][0]["source"],
                         "float_gamma_quant")
        self.assertEqual(floats["rows"][0]["trits"][:2], [1, -1])
        hexed = build_table([{
            "row_id": "h", "position": 0, "label": None,
            "synthetic": False,
            "i2s_hex": pack_i2s_hex(_rng_row(3), "gaia")}])
        self.assertEqual(hexed["rows"][0]["source"],
                         "prequantized_i2s_gaia")

    def test_synthetic_mixing_fail_closed(self):
        rows = [
            {"row_id": "a", "position": 0, "label": None,
             "synthetic": True, "trits": _rng_row(1)},
            {"row_id": "b", "position": 1, "label": None,
             "synthetic": False, "trits": _rng_row(2)}]
        with self.assertRaises(ValueError):
            build_table(rows)
        mixed = build_table(rows, allow_mixed=True)
        self.assertTrue(mixed["allow_mixed"])
        self.assertEqual(mixed["synthetic_count"], 1)
        with self.assertRaises(ValueError):
            build_table([{"row_id": "c", "position": 0,
                          "label": None, "trits": _rng_row(1)}])
        with self.assertRaises(ValueError):
            build_table(rows[:1] + rows[:1])

    def test_relative_position_bound(self):
        for seed in (1, 2, 3):
            q, k = _rng_row(seed), _rng_row(seed + 100)
            base = score_q15(q, 3, k, 10)
            bound = relative_score_bound(q, k)
            for shift in (1, 5, 17, 64, 200):
                dev = abs(score_q15(q, 3 + shift, k, 10 + shift)
                          - base)
                self.assertLessEqual(dev, bound)

    def test_q15_rotation_error_bounded(self):
        err = q15_rotation_error(_rng_row(7), range(0, 128))
        self.assertLess(err, 1e-4)

    def test_project_identity_and_drift(self):
        row = _rng_row(11)
        proj, drift = project_row(row, 0)
        self.assertEqual(proj, row)
        self.assertEqual(drift, 0)
        for pos in (1, 8, 64):
            proj, drift = project_row(row, pos)
            self.assertEqual(len(proj), DIM)
            self.assertTrue(all(t in (-1, 0, 1) for t in proj))
            self.assertEqual(
                drift, sum(abs(a - b) for a, b in zip(proj, row)))

    def test_infer_two_stage_deterministic(self):
        table = fixture_table(seed=128)
        q = table["rows"][0]["trits"]
        r1 = infer(q, 0, table)
        r2 = infer(q, 0, table)
        self.assertEqual(r1, r2)
        self.assertFalse(r1["abstained"])
        self.assertGreaterEqual(r1["stage1_passed"], 5)
        self.assertEqual(r1["results"][0]["row_id"], "fixture-000")
        self.assertTrue(all(x["label"] == "alpha"
                            for x in r1["results"]))
        blind = infer(q, 0, table, positioned=False)
        self.assertFalse(blind["abstained"])
        self.assertEqual(blind["results"][0]["row_id"],
                         "fixture-000")

    def test_horizon_abstention(self):
        table = fixture_table(seed=128)
        zero = infer([0] * DIM, 0, table)
        self.assertTrue(zero["abstained"])
        self.assertEqual(zero["reason"], "zero_query_energy")
        # Opposite of every fixture row at position 0: no positive
        # agreement survives the horizon.
        anti = build_table([{
            "row_id": f"a{i}", "position": 0, "label": "x",
            "synthetic": True, "trits": [1] * DIM}
            for i in range(3)])
        r = infer([-1] * DIM, 0, anti)
        self.assertTrue(r["abstained"])
        self.assertIn(r["reason"], ("no_stage1_gate_pass",
                                    "horizon_agreement_nonpositive"))
        self.assertEqual(r["results"], [])

    def test_capability_probe_labels_no_crash(self):
        probes = capability_probe()
        self.assertEqual([p["candidate"] for p in probes],
                         ["c11_trit_kernel", "neon", "metal_mlx"])
        for p in probes:
            self.assertIn("method", p)
            if not p["present"]:
                self.assertTrue(p["label"].startswith("SKIPPED_"))
        with self.assertRaises(ValueError):
            capability_probe(("bogus",))

    def test_serve_projection_contract(self):
        row = _rng_row(5)
        ref, _ = project_row(row, 4)
        plain = serve_projection(row, 4)
        self.assertEqual(plain["served_by"], "python_reference")
        self.assertEqual(plain["projected"], ref)
        # Absent native candidate: labelled skip, canonical result.
        absent = [p for p in capability_probe() if not p["present"]]
        if absent:
            rec = serve_projection(
                row, 4, prefer_native=absent[0]["candidate"])
            self.assertEqual(rec["served_by"], "python_reference")
            self.assertTrue(
                rec["native_label"].startswith("SKIPPED_"))
            self.assertEqual(rec["projected"], ref)

    def test_parity_exact_gate(self):
        probes = [(_rng_row(1), 0), (_rng_row(2), 7)]
        self.assertTrue(parity_exact(
            lambda trits, pos: project_row(trits, pos)[0], probes))
        self.assertFalse(parity_exact(
            lambda trits, pos: [0] * DIM, probes))
        self.assertFalse(parity_exact(
            lambda trits, pos: 1 / 0, probes))

    def test_seal_verify_tamper_deterministic(self):
        table = fixture_table(seed=128)
        q = table["rows"][0]["trits"]
        r1 = run_projection(q, 0, table, seed=128)
        r2 = run_projection(q, 0, table, seed=128)
        self.assertEqual(r1["close_256"], r2["close_256"])
        self.assertEqual(r1["trit256_close"], r2["trit256_close"])
        self.assertEqual(r1["receipt"]["votes_passed"], 6)
        self.assertTrue(verify_run(r1))
        bad = copy.deepcopy(r1)
        bad["seal_body"]["stage1_passed"] += 1
        self.assertFalse(verify_run(bad))
        bad2 = copy.deepcopy(r1)
        bad2["seal_body"]["results"][0]["gate_key"] += 1
        self.assertFalse(verify_run(bad2))

    def test_status_and_ecosystem(self):
        s = rope_ternary_embed128_status()
        self.assertEqual(s["stage"], 128)
        self.assertFalse(s["flags"]["train"])
        self.assertFalse(s["watts_measured"])
        self.assertEqual(len(MODULE_MAP), 148)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 148)
        self.assertEqual(a["modules_on_disk"], 148)


if __name__ == "__main__":
    unittest.main()
