#!/usr/bin/env python3
"""STARS Phase 1 packing, hysteresis, opaque-binary, and exact-filter tests."""
from __future__ import annotations

import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from goldend.stars.bitcos_codec import (  # noqa: E402
    HOOKS,
    gaia_code_to_ms_code,
    guard_text_routing,
    is_binary_opaque,
    ms_code_to_gaia_code,
    pack_base243,
    pack_bitcos,
    pack_i2s,
    select_layout,
    translate_gaia_to_ms,
    translate_ms_to_gaia,
    unpack_base243,
    unpack_bitcos,
    unpack_i2s,
)
from goldend.stars.trit_layout_router import (  # noqa: E402
    exact_energy_upper_bound,
    measure_zero_density,
    route_block,
    route_top1_exact,
    stars_status,
)


def _cases():
    lengths = list(range(0, 18)) + [64, 257]
    patterns = []
    for n in lengths:
        patterns.append([0] * n)
        patterns.append([1] * n)
        patterns.append([-1] * n)
        patterns.append([((i % 3) - 1) for i in range(n)])
        patterns.append([0 if i % 5 else (1 if i % 2 == 0 else -1) for i in range(n)])
        rng = random.Random(1000 + n)
        patterns.append([rng.choice((-1, 0, 1)) for _ in range(n)])
    return patterns


class StarsPackingTests(unittest.TestCase):
    def test_roundtrip_three_formats(self):
        for trits in _cases():
            self.assertEqual(unpack_bitcos(pack_bitcos(trits)), list(trits))
            self.assertEqual(unpack_base243(pack_base243(trits)), list(trits))
            for mode in ("gaia", "ms"):
                packed = pack_i2s(trits, mode=mode)
                self.assertEqual(unpack_i2s(packed), list(trits))

    def test_bitcos_effective_bpw(self):
        for trits in _cases():
            packed = pack_bitcos(trits)
            n = len(trits)
            nz = packed["nonzero_count"]
            z = 0.0 if n == 0 else (n - nz) / n
            self.assertEqual(packed["zero_density"], z)
            self.assertEqual(packed["effective_bpw"], 2.0 - z)
            if n:
                self.assertAlmostEqual((n + nz) / n, 2.0 - z)

    def test_rejects_out_of_range_trit(self):
        for bad in ([2], [-2], [0.0], [True], [1, 0, 3]):
            with self.assertRaises(ValueError):
                pack_bitcos(bad)
            with self.assertRaises(ValueError):
                pack_i2s(bad)
            with self.assertRaises(ValueError):
                pack_base243(bad)

    def test_base243_little_endian_formula(self):
        trits = [1, 0, -1, 1, 0]
        expect = sum((t + 1) * (3 ** i) for i, t in enumerate(trits))
        packed = pack_base243(trits)
        self.assertEqual(packed["data"][0], expect)
        self.assertLessEqual(expect, 242)

    def test_gaia_ms_translation(self):
        # gaia 00=0 -> ms 01; gaia 01=+1 -> ms 10; gaia 10=-1 -> ms 00
        self.assertEqual(gaia_code_to_ms_code(0), 1)
        self.assertEqual(gaia_code_to_ms_code(1), 2)
        self.assertEqual(gaia_code_to_ms_code(2), 0)
        self.assertEqual(ms_code_to_gaia_code(0), 2)
        self.assertEqual(ms_code_to_gaia_code(1), 0)
        self.assertEqual(ms_code_to_gaia_code(2), 1)
        for code in (0, 1, 2):
            self.assertEqual(ms_code_to_gaia_code(gaia_code_to_ms_code(code)), code)
            self.assertEqual(gaia_code_to_ms_code(ms_code_to_gaia_code(code)), code)
        for bad in (3, -1, 4):
            with self.assertRaises(ValueError):
                gaia_code_to_ms_code(bad)
            with self.assertRaises(ValueError):
                ms_code_to_gaia_code(bad)
        for trits in _cases():
            gaia = pack_i2s(trits, mode="gaia")["data"]
            ms = translate_gaia_to_ms(gaia, len(trits))
            self.assertEqual(unpack_i2s({"mode": "ms", "length": len(trits), "data": ms}), list(trits))
            back = translate_ms_to_gaia(ms, len(trits))
            self.assertEqual(back, gaia)
            self.assertEqual(translate_gaia_to_ms(translate_ms_to_gaia(ms, len(trits)), len(trits)), ms)

    def test_invalid_i2s_code_rejected(self):
        with self.assertRaises(ValueError):
            unpack_i2s({"mode": "gaia", "length": 1, "data": bytes([0b11])})
        with self.assertRaises(ValueError):
            translate_gaia_to_ms(bytes([0b11]), 1)

    def test_hysteresis_band(self):
        self.assertEqual(select_layout(0.374999), "base243")
        self.assertEqual(select_layout(0.0), "base243")
        self.assertEqual(select_layout(0.375), "I2_S")
        self.assertEqual(select_layout(0.39), "I2_S")
        self.assertEqual(select_layout(0.40), "I2_S")
        self.assertEqual(select_layout(0.4000001), "BITCOS")
        self.assertEqual(select_layout(1.0), "BITCOS")
        for prev in ("BITCOS", "base243", "I2_S"):
            self.assertEqual(select_layout(0.375, prev), prev)
            self.assertEqual(select_layout(0.39, prev), prev)
            self.assertEqual(select_layout(0.40, prev), prev)
            # Outside the band, previous layout does not override the rule.
            self.assertEqual(select_layout(0.20, prev), "base243")
            self.assertEqual(select_layout(0.80, prev), "BITCOS")

    def test_route_block_dispatch_and_density(self):
        sparse = [0] * 70 + [1, -1] * 15  # z = 0.70
        dense = [1, -1, 0, 1] * 25  # z = 0.25
        band = [0] * 39 + [1] * 61  # z = 0.39
        self.assertAlmostEqual(measure_zero_density(sparse), 0.70)
        self.assertEqual(route_block(sparse)["layout"], "BITCOS")
        self.assertEqual(route_block(dense)["layout"], "base243")
        self.assertEqual(route_block(band)["layout"], "I2_S")
        self.assertEqual(route_block(band, previous_layout="BITCOS")["layout"], "BITCOS")
        self.assertTrue(route_block(sparse)["roundtrip_exact"])

    def test_binary_opaque_blocks_text_routing(self):
        blocked = [
            "records.int8",
            "model.gguf",
            "weights.bin",
            "Records.INT8",
            "/tmp/Model.GGUF",
            "dir/weights.BIN",
        ]
        for name in blocked:
            self.assertTrue(is_binary_opaque(name), name)
            guard = guard_text_routing(name)
            self.assertTrue(guard["binary_opaque"])
            self.assertFalse(guard["enter_text_routing"])
            routed = route_block([1, 0, -1], source_path=name)
            self.assertFalse(routed["ok"])
            self.assertFalse(routed["enter_text_routing"])
            self.assertIsNone(routed["packed"])
        for name in ("notes.txt", "readme.md", "layout.json"):
            self.assertFalse(is_binary_opaque(name))
            self.assertTrue(guard_text_routing(name)["enter_text_routing"])
            self.assertTrue(route_block([1, 0, -1, 0], source_path=name)["ok"])

    def test_exact_energy_filter_prunes_without_false_negatives(self):
        dim = 32
        # Strong match first so later sparse candidates can be pruned.
        query = [1, -1, 1, -1] * 8
        self.assertEqual(len(query), dim)
        candidates = [list(query)]
        rng = random.Random(7)
        for i in range(40):
            row = [0] * dim
            # Sparse: at most 2 nonzeros, so bound <= 2.
            for _ in range(rng.randint(0, 2)):
                row[rng.randrange(dim)] = rng.choice((-1, 1))
            candidates.append(row)
        # A few dense distractors.
        for i in range(8):
            candidates.append([rng.choice((-1, 0, 1)) for _ in range(dim)])

        result = route_top1_exact(query, candidates)
        stats = result["filter_stats"]
        self.assertGreater(stats["pruned"], 0)
        self.assertEqual(stats["bound_rule"], "<q, r> <= min(E_q, E_r)")
        self.assertTrue(stats["zero_false_negatives_guaranteed"])
        self.assertEqual(stats["evaluated"] + stats["pruned"], stats["candidates"])

        def brute(q, rows):
            best_i = None
            best_s = None
            for i, row in enumerate(rows):
                score = sum(a * b for a, b in zip(q, row))
                if best_s is None or score > best_s:
                    best_s = score
                    best_i = i
            return best_i, best_s

        bi, bs = brute(query, candidates)
        self.assertEqual(result["best_index"], bi)
        self.assertEqual(result["best_score"], bs)

        # Bound itself is never below the true dot.
        eq = sum(1 for v in query if v != 0)
        for row in candidates:
            er = sum(1 for v in row if v != 0)
            dot = sum(a * b for a, b in zip(query, row))
            self.assertLessEqual(dot, exact_energy_upper_bound(eq, er))

        for seed in range(60):
            rr = random.Random(seed)
            q = [rr.choice((-1, 0, 1)) for _ in range(24)]
            rows = []
            for j in range(30):
                if j % 3 == 0:
                    rows.append([0 if rr.random() < 0.85 else rr.choice((-1, 1)) for _ in range(24)])
                else:
                    rows.append([rr.choice((-1, 0, 1)) for _ in range(24)])
            got = route_top1_exact(q, rows)
            exp_i, exp_s = brute(q, rows)
            self.assertEqual(got["best_index"], exp_i, seed)
            self.assertEqual(got["best_score"], exp_s, seed)

            tied = route_top1_exact(q, rows, return_ties=True)
            best = exp_s
            expect_ties = [
                i for i, row in enumerate(rows)
                if sum(a * b for a, b in zip(q, row)) == best
            ]
            self.assertEqual(tied["ties"], expect_ties, seed)
            self.assertEqual(tied["best_index"], exp_i, seed)

    def test_standing_metadata(self):
        status = stars_status()
        self.assertEqual(status["protocol"], "goldend-osai-omega/1")
        self.assertEqual(status["rate"], 0.05)
        self.assertIs(status["model_pull"], False)
        self.assertEqual(status["bind"], "127.0.0.1")
        self.assertEqual(status["JUNIOR_SVD"], 0)
        self.assertIs(status["watts_measured"], False)
        self.assertIs(status["m4_claimed"], False)
        self.assertIs(status["home_is_linux_kernel_tree"], False)
        self.assertEqual(status["c_kernel_owner"], "goldend")
        self.assertIs(status["land_is_c_kernel"], False)
        self.assertIs(status["sea_is_c_kernel"], False)
        self.assertIs(status["sea_pin_added"], False)
        flags = status["safety_flags"]
        self.assertEqual(
            set(flags),
            {"mint", "socket", "fetch", "layer_one", "model_pull", "ue5_launch", "ml_kem", "train"},
        )
        self.assertTrue(all(v is False for v in flags.values()))
        self.assertEqual(HOOKS["tier"], "T0_python_stdlib")
        self.assertEqual(HOOKS["c11_neon_hook"], "optional_not_loaded")
        self.assertIs(HOOKS["watts_measured"], False)
        self.assertIs(HOOKS["m4_claimed"], False)


if __name__ == "__main__":
    unittest.main()
