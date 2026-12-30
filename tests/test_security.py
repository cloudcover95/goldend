# SPDX-License-Identifier: MIT
import hashlib, unittest
from goldend.core import gaia_receipt, verify_chain, verify_row, canonical_close_256
from goldend.security import (PROFILES, truncation_risk, hmac_sign, hmac_verify,
                              verify_close_256, classify_surface,
                              archive_member_violations, security_status)

KEY = bytes(range(32))

class TestSecurity(unittest.TestCase):
    def test_close256_alias_and_chain(self):
        r1 = gaia_receipt("receipt: security one | rate=0.05", pack_hex="24")
        r2 = gaia_receipt("receipt: security two | rate=0.05", prev=r1["close"],
                          prev_256=r1["close_256"], pack_hex="49")
        self.assertEqual(len(r1["close_256"]), 64)
        self.assertEqual(r1["close"], r1["close_256"][:16])
        self.assertTrue(verify_chain([r1, r2]))
        bad = dict(r2, close_256="0" * 64)
        self.assertFalse(verify_row(bad))          # alias alone never suffices
        bad2 = dict(r2, prev_256="f" * 64)
        self.assertFalse(verify_chain([r1, bad2]))  # full256 link enforced
        legacy = {k: v for k, v in r1.items() if k not in ("close_256", "prev_256")}
        self.assertTrue(verify_row(legacy))         # legacy local rows still verify

    def test_hmac_constant_time_surface(self):
        t = hmac_sign(b"bundle-bytes", KEY)
        self.assertTrue(hmac_verify(b"bundle-bytes", KEY, t["tag"]))
        self.assertFalse(hmac_verify(b"evil-bytes", KEY, t["tag"]))
        self.assertFalse(hmac_verify(b"bundle-bytes", KEY, "zz"))
        self.assertFalse(hmac_verify(b"bundle-bytes", b"short", t["tag"]))
        with self.assertRaises(ValueError):
            hmac_sign(b"x", KEY, key_source="i2s")
        with self.assertRaises(ValueError):
            hmac_sign(b"x", b"\x00" * 32)

    def test_verify_close_256(self):
        full = canonical_close_256("0" * 16, "24", "receipt: note here ok")
        self.assertTrue(verify_close_256("0" * 16, "24", "receipt: note here ok", full))
        self.assertFalse(verify_close_256("0" * 16, "24", "receipt: note here ok", full[:16]))

    def test_truncation_math(self):
        r64, r256 = truncation_risk(64), truncation_risk(256)
        self.assertEqual(r64["birthday_bound_log2"], 32.0)
        self.assertAlmostEqual(r64["hashes_for_50pct_collision"], 5.0569e9, delta=1e6)
        self.assertEqual(r64["verdict"], "local_tamper_display_only")
        self.assertEqual(r256["verdict"], "full_strength")

    def test_classify(self):
        self.assertTrue(classify_surface()["ok"])
        fleet = classify_surface(crosses_boundary=True, auth_close_bits=64,
                                 auth_method="parity")
        self.assertEqual(fleet["profile"], "fleet_bundle"); self.assertFalse(fleet["ok"])
        self.assertTrue(classify_surface(crosses_boundary=True,
                                         auth_method="hmac_sha256")["ok"])
        secret = classify_surface(parity_on_secret=True, ternary_as_key=True)
        self.assertEqual(len(secret["violations"]), 2)
        self.assertFalse(classify_surface(bind="0.0.0.0")["ok"])

    def test_archive_member_violations(self):
        clean = archive_member_violations(
            [{"name": "a/b.py", "mode": 0o644}, "README.md"])
        self.assertTrue(clean["ok"]); self.assertEqual(clean["checked"], 2)
        bad = archive_member_violations(
            [{"name": "../x.py"}, {"name": "/abs.py"},
             {"name": "l.py", "kind": "symlink", "linkname": "/etc/passwd"},
             {"name": "s.bin", "mode": 0o4755},
             {"name": "d.py"}, {"name": "d.py"}])
        self.assertFalse(bad["ok"])
        cats = {v.split(":")[0] for v in bad["violations"]}
        self.assertTrue({"parent_traversal", "absolute_path", "link_member",
                         "setuid_setgid_mode", "duplicate_name"} <= cats)

    def test_status_flags(self):
        s = security_status()
        self.assertEqual(set(s["profiles"]), set(PROFILES))
        self.assertFalse(s["flags"]["socket"]); self.assertFalse(s["flags"]["ml_kem"])
        self.assertFalse(s["watts_measured"])

if __name__ == "__main__":
    unittest.main()
