# SPDX-License-Identifier: MIT
"""Standing tests for plane_interp127: dataset schematic registry,
Q15 RoPE parity + no-float source check, horizon abstention,
gaia/MS vectors, TPK1 container round-trip against the tritpack
compiler engine, dual-tag Flagstaff receipt verify + tamper.
"""
import copy
import os
import sys
import unittest

from goldend.core import pack_i2s_hex
from goldend.ecosystem import MODULE_MAP, audit
from goldend.plane_interp127 import (
    DATASETS, PLANES, angle_table_q15, context_agreement,
    dataset_registry, fixture_anchors, get_dataset,
    plane_interp127_status, q15_parity, register_dataset,
    rope_kernel_q15, rope_rotate_q15, run_plane_interpolation,
    validate_dataset_entry, verify_run)


class TestPlaneInterp127(unittest.TestCase):
    def test_dataset_registry_schematic_planes_trainable(self):
        reg = dataset_registry()
        self.assertEqual(reg["planes"], list(PLANES))
        self.assertEqual(len(reg["datasets"]), 6)
        self.assertEqual(reg["trainable"], ["corpus5445"])
        self.assertEqual(reg["anchor_eligible"], ["corpus5445"])
        wiki = get_dataset("wikitext_shards")
        self.assertEqual(wiki["schematic_name"],
                         "DS-VAULT-WIKITEXT-SHARDS-INCOMPLETE")
        self.assertFalse(wiki["trainable"])
        self.assertEqual(wiki["missing"], ["shard1"])
        candidate = get_dataset("DS-NOTES-CORPUS-6097-CANDIDATE")
        self.assertFalse(candidate["trainable"])
        self.assertFalse(candidate["anchor_eligible"])
        for e in DATASETS:
            self.assertIn(e["plane"], PLANES)
            self.assertFalse(e["synthetic"])
        self.assertEqual(len(reg["close_256"]), 64)
        self.assertEqual(len(reg["trit256_close"]), 82)

    def test_register_dataset_validation_fail_closed(self):
        base = {
            "schematic_name": "DS-MEDIA-SCENE-PROBE-COMPLETE",
            "name": "scene_probe", "plane": "media",
            "provenance": "probe", "purity": "file_derived_pure",
            "synthetic": False, "completeness": "complete",
            "records": 3, "trainable": True,
            "anchor_eligible": True, "notes": "probe entry",
        }
        new = register_dataset(base)
        self.assertEqual(len(new), 7)
        self.assertEqual(len(DATASETS), 6)  # canonical unmutated
        incomplete_trainable = dict(
            base, schematic_name="DS-MEDIA-SCENE-PROBE-INCOMPLETE",
            completeness="incomplete", trainable=True)
        with self.assertRaises(ValueError):
            validate_dataset_entry(incomplete_trainable)
        synthetic_pure = dict(base, synthetic=True)
        with self.assertRaises(ValueError):
            validate_dataset_entry(synthetic_pure)
        plane_mismatch = dict(
            base, schematic_name="DS-CAD-SCENE-PROBE-COMPLETE")
        with self.assertRaises(ValueError):
            validate_dataset_entry(plane_mismatch)
        with self.assertRaises(ValueError):
            register_dataset(dict(base, name="corpus5445"))

    def test_gaia_ms_vectors_exact(self):
        self.assertEqual(pack_i2s_hex([0, 1, -1, 0], "gaia"), "24")
        self.assertEqual(pack_i2s_hex([0, 1, -1, 0], "ms"), "49")
        result = run_plane_interpolation(
            fixture_anchors(seed=127), "notes", seed=127)
        for row in result["rows"]:
            self.assertEqual(
                pack_i2s_hex(row["trits"], "gaia"), row["i2s_hex"])
            self.assertEqual(
                pack_i2s_hex(row["trits"], "ms"),
                row["i2s_hex_ms_export_only"])

    def test_q15_parity_bounded_and_table_integer(self):
        vec = [((i * 37) % 11 - 5) / 5 for i in range(64)]
        err = q15_parity(vec, range(128))
        # Measured 2.1e-05 on this probe; bound carries headroom
        # without loosening to meaninglessness.
        self.assertLess(err, 1e-4)
        table = angle_table_q15(4)
        self.assertEqual(len(table), 4)
        self.assertEqual(len(table[0]), 32)
        for row in table:
            for c, s in row:
                self.assertIsInstance(c, int)
                self.assertIsInstance(s, int)
                self.assertLessEqual(abs(c), 32768)
                self.assertLessEqual(abs(s), 32768)
        self.assertEqual(rope_kernel_q15(0), 32768)
        self.assertEqual(rope_rotate_q15([1] + [0] * 63, 0)[0], 1.0)
        with self.assertRaises(ValueError):
            angle_table_q15(2, dim=32)

    def test_q15_segment_no_float_source(self):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "..", "goldend", "plane_interp127.py")
        with open(path) as f:
            src = f.read()
        segment = src.split("# Q15-BEGIN", 1)[1].split("# Q15-END", 1)[0]
        for token in ("float", "math.", "import math"):
            self.assertNotIn(token, segment)

    def test_interpolation_accepted_deterministic_weights(self):
        anchors = fixture_anchors(seed=127)
        r1 = run_plane_interpolation(anchors, "cad", seed=127)
        r2 = run_plane_interpolation(anchors, "cad", seed=127)
        self.assertEqual(r1["close_256"], r2["close_256"])
        self.assertEqual(r1["trit256_close"], r2["trit256_close"])
        self.assertEqual(r1["container_hex"], r2["container_hex"])
        self.assertEqual(r1["receipt"]["accepted_count"], 3)
        self.assertEqual(r1["receipt"]["abstention_count"], 0)
        for row in r1["rows"]:
            self.assertFalse(row["abstained"])
            self.assertEqual(row["plane"], "cad")
            self.assertEqual(
                sum(w["weight_permille"] for w in row["weights"]),
                1000)
            self.assertEqual(len(row["trits"]), 64)
        self.assertTrue(verify_run(r1))
        # Leave-one-out reconstruction is the only quality claim.
        rec = r1["reconstruction"]
        self.assertEqual(rec["scored"], 4)
        self.assertEqual(rec["ham_l1_total"], 36)
        self.assertEqual(rec["ham_l1_mean_milli"], 9000)

    def test_exact_node_reconstructs_anchor(self):
        anchors = fixture_anchors(seed=127)
        result = run_plane_interpolation(
            anchors, "notes", query_positions=[8], seed=127)
        row = result["rows"][0]
        self.assertEqual(row["trits"], anchors[1]["row"])
        weights = [w["weight_permille"] for w in row["weights"]]
        self.assertEqual(weights, [0, 1000, 0, 0])

    def test_horizon_abstention_reported_not_forced(self):
        anchors = [
            {"dataset": "corpus5445", "position": 0,
             "row": [1] * 64},
            {"dataset": "corpus5445", "position": 8,
             "row": [-1] * 64},
        ]
        self.assertLessEqual(
            context_agreement([a["row"] for a in anchors]), 0)
        result = run_plane_interpolation(
            anchors, "stock", query_positions=[4])
        row = result["rows"][0]
        self.assertTrue(row["abstained"])
        self.assertIsNone(row["plane"])
        self.assertEqual(row["intended_plane"], "stock")
        self.assertEqual(row["reason"],
                         "horizon_agreement_nonpositive")
        self.assertEqual(result["receipt"]["abstention_count"], 1)
        self.assertEqual(result["receipt"]["accepted_count"], 0)
        self.assertTrue(verify_run(result))

    def test_ineligible_dataset_anchor_rejected_then_override(self):
        anchors = fixture_anchors(seed=127, dataset="candidate6097")
        with self.assertRaises(ValueError):
            run_plane_interpolation(anchors, "notes", seed=127)
        result = run_plane_interpolation(
            anchors, "notes", seed=127, allow_ineligible=True)
        self.assertEqual(
            result["seal_body"]["ineligible_datasets_used"],
            ["candidate6097"])
        self.assertTrue(result["seal_body"]["allow_ineligible"])
        self.assertTrue(verify_run(result))

    def test_receipt_flagstaff_dual_tag_and_tamper(self):
        result = run_plane_interpolation(
            fixture_anchors(seed=127), "notes", seed=127)
        receipt = result["receipt"]
        self.assertEqual(receipt["votes_passed"], 6)
        self.assertTrue(all(receipt["votes"].values()))
        self.assertEqual(receipt["datasets"], ["corpus5445"])
        self.assertEqual(receipt["plane"], "notes")
        self.assertEqual(receipt["anchor_count"], 4)
        self.assertEqual(receipt["abstention_count"], 0)
        self.assertEqual(len(receipt["close_256"]), 64)
        self.assertEqual(receipt["close"],
                         receipt["close_256"][:16])
        self.assertEqual(len(receipt["trit256_close"]), 82)
        self.assertTrue(verify_run(result))
        tampered = copy.deepcopy(result)
        tampered["seal_body"]["anchor_count"] = 99
        self.assertFalse(verify_run(tampered))
        tampered = copy.deepcopy(result)
        tampered["receipt"]["abstention_count"] = 7
        self.assertFalse(verify_run(tampered))
        tampered = copy.deepcopy(result)
        blob = bytearray(bytes.fromhex(tampered["container_hex"]))
        blob[-40] ^= 1
        tampered["container_hex"] = bytes(blob).hex()
        self.assertFalse(verify_run(tampered))
        tampered = copy.deepcopy(result)
        tampered["rows"][0]["plane"] = "stock"
        self.assertFalse(verify_run(tampered))

    def test_container_roundtrip_compiler_engine(self):
        engine_root = os.path.expanduser(
            "~/workspace/juniorcloud/tritpack-compiler-engine")
        if not os.path.isdir(engine_root):
            self.skipTest("tritpack compiler tree absent")
        if engine_root not in sys.path:
            sys.path.insert(0, engine_root)
        from tritpack.engine import parse_container, verify_container
        from tritpack.trit256_score import score_container
        result = run_plane_interpolation(
            fixture_anchors(seed=127), "notes", seed=127)
        blob = bytes.fromhex(result["container_hex"])
        header, trits = parse_container(blob)
        self.assertEqual(header["format"], "i2s_gaia")
        self.assertEqual(header["n"], 3 * 64)
        expected = []
        for row in result["rows"]:
            expected.extend(row["trits"])
        self.assertEqual(trits, expected)
        self.assertTrue(verify_container(blob)["repack_exact"])
        compiler_score = score_container(
            blob, prev=result["receipt"]["prev_256"])
        self.assertEqual(compiler_score["trit256_close"],
                         result["container_score"]["trit256_close"])
        self.assertEqual(compiler_score["sha256"],
                         result["container_score"]["sha256"])
        self.assertEqual(compiler_score["trailer_sha256"],
                         result["container_score"]["trailer_sha256"])

    def test_status_ecosystem_registration(self):
        s = plane_interp127_status()
        self.assertEqual(s["rate"], 0.05)
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertFalse(any(
            v for k, v in s["flags"].items() if k != "svd_removed"))
        self.assertFalse(s["flags"]["train"])
        self.assertIn("plane_interp127", MODULE_MAP)
        self.assertEqual(len(MODULE_MAP), 149)
        self.assertEqual(s["ecosystem_modules"], 149)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 149)
        self.assertEqual(a["modules_on_disk"], 149)


if __name__ == "__main__":
    unittest.main()
