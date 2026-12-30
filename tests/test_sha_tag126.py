# SPDX-License-Identifier: MIT
"""Standing regression tests for the sha_tag126 unified tag form.

Covers: legacy variants verify their own chains; cross-verification
fails (the divergence, locked in as a test); unified close_256 /
alias16 / arc_key_16 seal and verify; parity with canonical_ledger126
on identical bodies; alias never accepted as chain identity;
wall-clock fields rejected fail-closed. Bench-side twin:
bench/test_sha_tag126.py. Stdlib only.
"""
import os
import sys
import unittest

from goldend import sha_tag126 as tag
from goldend.ecosystem import MODULE_MAP, audit

GENESIS = "bcca06152086b41872d8da5e2665ac41c7f0c31b3bc3bfcb56201a98187a3a96"
PREV16 = "0" * 16
PACK_HEX = "241249"
PACK_BYTES = bytes.fromhex(PACK_HEX)
PACK_ARGS = {"a_bytes": PACK_BYTES, "a_str": PACK_HEX, "b": PACK_HEX,
             "c": PACK_HEX, "d": PACK_HEX}

# The canonical ledger of record lives in the bench tree; the parity
# test runs where that source exists and skips in a standalone
# goldend checkout rather than failing.
BENCH_DIR = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "bench"))
LEDGER_AVAILABLE = os.path.exists(
    os.path.join(BENCH_DIR, "canonical_ledger126.py"))


def seal_legacy_chain(variant, steps=3):
    fn = tag.LEGACY_VARIANTS[variant]
    rows, prev = [], PREV16
    for i in range(steps):
        note = f"test step={i}"
        close = fn(prev, PACK_ARGS[variant], note)
        rows.append((prev, close, note))
        prev = close
    return rows


def verify_legacy_chain(variant, rows):
    fn = tag.LEGACY_VARIANTS[variant]
    prev = PREV16
    for row_prev, close, note in rows:
        if row_prev != prev or fn(prev, PACK_ARGS[variant], note) != close:
            return False
        prev = close
    return True


class TestLegacyVariants(unittest.TestCase):
    def test_each_variant_verifies_own_chain(self):
        for variant in tag.LEGACY_VARIANTS:
            with self.subTest(variant=variant):
                self.assertTrue(
                    verify_legacy_chain(variant, seal_legacy_chain(variant)))

    def test_cross_verification_fails(self):
        # The divergence as a standing regression: a chain sealed under
        # one canonical_close construction fails under every other,
        # except a_bytes<->d on valid hex (same preimage by accident
        # of the hex decode, not by specification).
        for seal_variant in tag.LEGACY_VARIANTS:
            rows = seal_legacy_chain(seal_variant)
            for verify_variant in tag.LEGACY_VARIANTS:
                if seal_variant == verify_variant:
                    continue
                with self.subTest(seal=seal_variant, verify=verify_variant):
                    result = verify_legacy_chain(verify_variant, rows)
                    if {seal_variant, verify_variant} == {"a_bytes", "d"}:
                        self.assertTrue(result)
                    else:
                        self.assertFalse(result)

    def test_identical_inputs_distinct_closes(self):
        closes = {
            "a_bytes": tag.legacy_close_a_bytes(PREV16, PACK_BYTES, "n"),
            "a_str": tag.legacy_close_a_str(PREV16, PACK_HEX, "n"),
            "b": tag.legacy_close_b(PREV16, PACK_HEX, "n"),
            "c": tag.legacy_close_c(PREV16, PACK_HEX, "n"),
            "d": tag.legacy_close_d(PREV16, PACK_HEX, "n"),
        }
        self.assertEqual(closes["a_bytes"], closes["d"])
        self.assertEqual(len(set(closes.values())), 4)

    def test_variant_d_fallback_diverges(self):
        # Non-hex pack: gaia_bus silently falls back to string bytes,
        # landing on the a_str construction.
        self.assertEqual(tag.legacy_close_d(PREV16, "not-hex!", "n"),
                         tag.legacy_close_a_str(PREV16, "not-hex!", "n"))
        self.assertNotEqual(tag.legacy_close_d(PREV16, "not-hex!", "n"),
                            tag.legacy_close_b(PREV16, "not-hex!", "n"))


class TestUnifiedForm(unittest.TestCase):
    def test_seal_and_verify_chain(self):
        entries, prev = [], GENESIS
        for i in range(4):
            entry = tag.seal_entry(prev, {"kind": "test", "seq": i})
            entries.append(entry)
            prev = entry["close_256"]
        ok, tip = tag.verify_chain(entries, GENESIS)
        self.assertTrue(ok)
        self.assertEqual(tip, entries[-1]["close_256"])

    def test_tampered_body_fails(self):
        entry = tag.seal_entry(GENESIS, {"kind": "test", "seq": 0})
        entry["body"] = {"kind": "test", "seq": 1}
        ok, idx = tag.verify_chain([entry], GENESIS)
        self.assertFalse(ok)
        self.assertEqual(idx, 0)

    def test_alias_is_close_prefix(self):
        entry = tag.seal_entry(GENESIS, {"kind": "test"})
        self.assertEqual(entry["alias16"], entry["close_256"][:16])
        self.assertEqual(tag.alias16(entry["close_256"]), entry["alias16"])
        self.assertEqual(len(entry["close_256"]), 64)

    def test_alias_never_accepted_as_chain_identity(self):
        entry = tag.seal_entry(GENESIS, {"kind": "test"})
        with self.assertRaises(ValueError):
            tag.close_256(entry["alias16"], {"kind": "next"})
        with self.assertRaises(ValueError):
            tag.seal_entry(entry["alias16"], {"kind": "next"})
        with self.assertRaises(ValueError):
            tag.verify_chain([entry], entry["alias16"])
        with self.assertRaises(ValueError):
            tag.alias16(entry["alias16"])

    def test_arc_key_distinct_from_chain_identity(self):
        body = {"kind": "test", "value": 7}
        first = tag.seal_entry(GENESIS, body)
        other_genesis = "a" * 64
        second = tag.seal_entry(other_genesis, body)
        # Same content, same arc key; different position, different close.
        self.assertEqual(first["arc_key_16"], second["arc_key_16"])
        self.assertNotEqual(first["close_256"], second["close_256"])
        self.assertNotEqual(first["arc_key_16"], first["alias16"])

    def test_wall_clock_rejected_fail_closed(self):
        for body in ({"ts": 123}, {"kind": "x", "wall_s": 1.5},
                     {"nested": {"landed_at": "2026-12-30"}},
                     {"rows": [{"timestamp": 1}]}):
            with self.subTest(body=body):
                with self.assertRaises(ValueError):
                    tag.seal_entry(GENESIS, body)
                with self.assertRaises(ValueError):
                    tag.arc_key_16(body)

    def test_deterministic_rerun(self):
        body = {"kind": "test", "b": 2, "a": 1}
        self.assertEqual(tag.close_256(GENESIS, body),
                         tag.close_256(GENESIS, {"a": 1, "b": 2, "kind": "test"}))


class TestLedgerParity(unittest.TestCase):
    @unittest.skipUnless(LEDGER_AVAILABLE,
                         "bench canonical_ledger126 not present")
    def test_parity_with_canonical_ledger126(self):
        sys.path.insert(0, BENCH_DIR)
        try:
            import canonical_ledger126 as ledger
        finally:
            sys.path.remove(BENCH_DIR)
        genesis, bodies = ledger.collect_entries()
        entries, prev = [], genesis
        for body in bodies:
            entry = tag.seal_entry(prev, body)
            entries.append(entry)
            prev = entry["close_256"]
        ok, tip = tag.verify_chain(entries, genesis)
        self.assertTrue(ok)
        # The sealed ledger file of record: same tip, per-entry closes.
        import json
        with open(ledger.OUT) as f:
            rows = [json.loads(l) for l in f if l.strip()]
        self.assertEqual(len(rows), len(entries))
        for row, entry in zip(rows, entries):
            self.assertEqual(row["close_256"], entry["close_256"])
            self.assertEqual(row["prev_256"], entry["prev_256"])
        self.assertEqual(tip[:16], "8a302ea4b38dd4ef")


class TestRegistration(unittest.TestCase):
    def test_registered_in_ecosystem(self):
        self.assertIn("sha_tag126", MODULE_MAP)
        self.assertEqual(MODULE_MAP["sha_tag126"][:2], ("JuniorOS", "os"))
        self.assertEqual(len(MODULE_MAP), 148)
        a = audit()
        self.assertTrue(a["aligned"], a)
        self.assertEqual(a["modules_mapped"], 148)


if __name__ == "__main__":
    unittest.main()
