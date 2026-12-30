# SPDX-License-Identifier: MIT
import itertools
import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from goldend import scorer_modern128 as sm  # noqa: E402


def row(*vals):
    return list(vals) + [0] * (64 - len(vals))


class LegacyAuditTest(unittest.TestCase):
    def test_count_form_weights_exact(self):
        q = row(1, -1, 1, 0, -1)
        r = row(1, 1, -1, 1, 0)
        a, d, s, eq, er = sm.counts(q, r)
        self.assertEqual(sm.legacy_key(q, r), 11 * a - 29 * d - 9 * s)
        dot, ham = sm.dot_ham(q, r)
        self.assertEqual(sm.legacy_key(q, r), 11 * dot - 9 * ham)

    def test_flip_asymmetry_exact_form(self):
        q = row(1, -1, 0, 1)
        r = row(1, 1, 0, -1)
        a, d, s, _, _ = sm.counts(q, r)
        self.assertEqual(sm.legacy_flip_deviation(q, r),
                         -18 * (a + d + s))
        self.assertNotEqual(sm.legacy_flip_deviation(q, r), 0)

    def test_legacy_is_default(self):
        self.assertEqual(sm.DEFAULT_POLICY, "legacy")
        self.assertTrue(sm.status()["candidate_not_default"])


class TanimotoTest(unittest.TestCase):
    def test_flip_parity_exhaustive_dim4(self):
        vals = (-1, 0, 1)
        for q in itertools.product(vals, repeat=4):
            for r in itertools.product(vals, repeat=4):
                q, r = list(q), list(r)
                neg_r = [-v for v in r]
                neg_q = [-v for v in q]
                self.assertEqual(sm.tanimoto(q, neg_r),
                                 -sm.tanimoto(q, r))
                self.assertEqual(sm.tanimoto(neg_q, neg_r),
                                 sm.tanimoto(q, r))

    def test_identity_and_disjoint(self):
        q = row(1, -1, 0, 1)
        self.assertEqual(sm.tanimoto(q, q), Fraction(1, 1))
        self.assertEqual(sm.tanimoto(q, [-v for v in q]),
                         Fraction(-1, 1))
        disjoint = row(0, 0, 1, 0)
        self.assertEqual(sm.tanimoto(q, disjoint), Fraction(0, 1))
        self.assertEqual(sm.tanimoto(row(), row()), Fraction(0, 1))

    def test_exact_fraction(self):
        q = row(1, -1, 0, 1)
        r = row(1, 1, 0, -1)
        self.assertEqual(sm.tanimoto(q, r), Fraction(-1, 3))


class EnergyWindowTest(unittest.TestCase):
    def test_integer_threshold_matches_fraction(self):
        vals = (-1, 0, 1)
        for q in itertools.product(vals, repeat=4):
            for r in itertools.product(vals, repeat=4):
                q, r = list(q), list(r)
                for p, qq in ((1, 5), (1, 3), (2, 5), (1, 2)):
                    self.assertEqual(
                        sm.passes_threshold(q, r, p, qq),
                        abs(sm.tanimoto(q, r)) >= Fraction(p, qq))

    def test_zero_false_negatives_exhaustive_dim5(self):
        vals = (-1, 0, 1)
        rows = [list(t) for t in itertools.product(vals, repeat=5)]
        for p, qq in ((1, 5), (1, 3), (2, 5)):
            for q in rows:
                eq = sum(1 for v in q if v != 0)
                lo, hi = sm.energy_window(eq, p, qq)
                for r in rows:
                    if abs(sm.tanimoto(q, r)) >= Fraction(p, qq) \
                            and any(v != 0 for v in r):
                        er = sum(1 for v in r if v != 0)
                        self.assertTrue(lo <= er <= hi,
                                        (q, r, p, qq, lo, hi))

    def test_window_bounds_integer(self):
        self.assertEqual(sm.energy_window(39, 1, 5), (8, 195))
        self.assertEqual(sm.energy_window(40, 1, 2), (20, 80))


class RouteTest(unittest.TestCase):
    def setUp(self):
        self.q = row(1, -1, 0, 1, 1, -1)
        self.table = [(i, row(*[1 if j == i % 6 else 0
                                 for j in range(6)]))
                      for i in range(12)]
        self.table.append((99, list(self.q)))

    def test_all_policies_rank_exact_match_first(self):
        for policy in sm.POLICIES:
            out = sm.route(self.q, self.table, policy)
            self.assertFalse(out["abstained"], policy)
            self.assertEqual(out["ranked"][0]["row_id"], 99, policy)

    def test_abstention_reported_never_forced(self):
        empty = [(1, row()), (2, row())]
        for policy in ("tanimoto", "legacy_gate_tanimoto",
                       "energy_tanimoto"):
            out = sm.route(self.q, empty, policy)
            self.assertTrue(out["abstained"], policy)
            self.assertTrue(out["abstain_reason"], policy)

    def test_unknown_policy_rejected(self):
        with self.assertRaises(ValueError):
            sm.route(self.q, self.table, "cosine")

    def test_deterministic_tie_break(self):
        table = [(5, row(1)), (3, row(1)), (9, row(1))]
        out = sm.route(row(1), table, "tanimoto")
        self.assertEqual([r["row_id"] for r in out["ranked"]],
                         [3, 5, 9])


class SealTest(unittest.TestCase):
    def test_seal_verify_tamper(self):
        body = {"policy": "legacy", "queries": 3,
                "abstentions": 0, "at5_milli": {"legacy": 500}}
        sealed = sm.seal_route(body)
        self.assertTrue(sm.verify_seal(sealed))
        self.assertEqual(sealed["receipt"]["votes_passed"], 6)
        sealed2 = sm.seal_route(body)
        self.assertEqual(sealed["close_256"], sealed2["close_256"])
        tampered = dict(sealed)
        tampered["seal_body"] = dict(sealed["seal_body"],
                                     queries=4)
        self.assertFalse(sm.verify_seal(tampered))

    def test_no_float_in_sealed_body(self):
        sealed = sm.seal_route({"policy": "tanimoto",
                                "queries": 1, "abstentions": 0})

        def walk(x):
            if isinstance(x, float):
                return False
            if isinstance(x, dict):
                return all(walk(v) for v in x.values())
            if isinstance(x, (list, tuple)):
                return all(walk(v) for v in x)
            return True
        self.assertTrue(walk(sealed["seal_body"]))

    def test_status_read_only(self):
        st = sm.status()
        self.assertTrue(st["read_only"])
        self.assertEqual(st["write_tools"], [])
        self.assertEqual(st["legacy_gate"], -320)


if __name__ == "__main__":
    unittest.main()
