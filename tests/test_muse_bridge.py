# SPDX-License-Identifier: MIT
# Protocol: goldend-osai-omega/1
from __future__ import annotations

import hashlib
import unittest

from goldend.muse_bridge import (
    MUSE_4B_PROFILE,
    RUNTIME_TARGET_MATRIX,
    SIBLING_SLOTS,
    DomainSpanBridge,
    audit_loopback_cors_ast,
    fieldcore_trigram_vector,
    run_muse_4b_sandbox_step,
    selftest,
    sha256_unit_vector,
    verify_sibling_receipt,
)
from goldend.protocol import PROTOCOL_ID, RATE, canonical_close
from goldend.trit_pack import winsor_p95_absmean_pack


class TestMuseBridge(unittest.TestCase):
    def test_4b_profile_and_runtime_matrix_honesty(self) -> None:
        self.assertEqual(MUSE_4B_PROFILE["protocol"], PROTOCOL_ID)
        self.assertEqual(MUSE_4B_PROFILE["tile_budget_bytes"], 32_768)
        self.assertEqual(MUSE_4B_PROFILE["kv_tokens_per_32kb_tile_i2s"], 1)
        self.assertFalse(MUSE_4B_PROFILE["model_pull"])
        self.assertEqual(MUSE_4B_PROFILE["execution_plane"], "user-space")
        self.assertFalse(RUNTIME_TARGET_MATRIX["linux_c11_neon"]["watts_measured"])
        self.assertFalse(RUNTIME_TARGET_MATRIX["metal_mlx_darwin"]["watts_measured"])
        self.assertFalse(RUNTIME_TARGET_MATRIX["mcp_stdio_loopback"]["cors_wildcard_allowed"])

    def test_muse_4b_sandbox_deterministic_and_improves(self) -> None:
        a = run_muse_4b_sandbox_step(domain="span", ste_steps=4)
        b = run_muse_4b_sandbox_step(domain="span", ste_steps=4)
        self.assertEqual(a["close"], b["close"])
        self.assertEqual(a["i2s_hex"], b["i2s_hex"])
        self.assertTrue(a["ste_improved"])
        self.assertTrue(all(v is False for v in a["flags"].values()))

    def test_verify_all_three_sibling_receipt_families(self) -> None:
        # 1. fieldcore_i2s (web3node / JuniorSOL / JuniorPython-Suite / JuniorOmega)
        pk = winsor_p95_absmean_pack(fieldcore_trigram_vector("web3node gaia_receipt"), mode="gaia")
        note1 = f"web3node.gaia_receipt gaia_receipt i2s={pk['i2s_hex']}"
        r1 = {
            "protocol": PROTOCOL_ID, "rate": RATE, "bind_host": "127.0.0.1",
            "prev": "0" * 16, "note": note1, "pack_hex": pk["i2s_hex"],
            "close": canonical_close("0" * 16, bytes.fromhex(pk["i2s_hex"]), note1),
        }
        self.assertTrue(verify_sibling_receipt(r1, "fieldcore_i2s")["ok"])

        # 2. stock_rate_close (JuniorStock / JuniorQuant / stocksnode)
        note2 = "stocksnode selftest"
        c2 = hashlib.sha256(("0" * 16).encode() + note2.encode() + b"0.05").hexdigest()[:16]
        r2 = {"protocol": PROTOCOL_ID, "rate": RATE, "bind": "127.0.0.1", "prev": "0" * 16, "note": note2, "close": c2}
        self.assertTrue(verify_sibling_receipt(r2, "stock_rate_close")["ok"])

        # 3. sha256_vec_i2s (JuniorPoker / JuniorMemSys-Suite)
        pk3 = winsor_p95_absmean_pack(sha256_unit_vector("JuniorPoker"), mode="gaia")
        note3 = f"JuniorPoker gaia_receipt i2s={pk3['i2s_hex']}"
        r3 = {
            "protocol": PROTOCOL_ID, "rate": RATE, "bind_host": "127.0.0.1",
            "prev": "0" * 16, "note": note3, "pack": {"i2s_hex": pk3["i2s_hex"]},
            "close": canonical_close("0" * 16, bytes.fromhex(pk3["i2s_hex"]), note3),
        }
        self.assertTrue(verify_sibling_receipt(r3, "sha256_vec_i2s")["ok"])

        # Reject non-loopback host
        r_bad = dict(r1, bind_host="0.0.0.0")
        self.assertFalse(verify_sibling_receipt(r_bad, "fieldcore_i2s")["ok"])

    def test_cors_ast_audit(self) -> None:
        good_src = (
            'LOOPBACK_ORIGINS = ["http://127.0.0.1:8080", "http://localhost:8080"]\n'
            'app.add_middleware(CORSMiddleware, allow_origins=LOOPBACK_ORIGINS, allow_methods=["GET"])\n'
        )
        bad_src = (
            'LOOPBACK_ORIGINS = ["https://example.com"]\n'
            'app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_headers=["*"])\n'
        )
        self.assertTrue(audit_loopback_cors_ast(good_src)["ok"])
        bad_res = audit_loopback_cors_ast(bad_src)
        self.assertFalse(bad_res["ok"])
        self.assertIn("wildcard_cors:allow_origins", bad_res["violations"])
        self.assertIn("non_loopback_origin:https://example.com", bad_res["violations"])

    def test_domain_span_and_selftest(self) -> None:
        self.assertEqual(len(SIBLING_SLOTS), 9)
        bridge = DomainSpanBridge()
        self.assertEqual(bridge.slots_for_kingdom("Land"), ["JuniorMemSys-Suite", "JuniorOmega", "JuniorPython-Suite"])
        res = selftest()
        self.assertTrue(res["ok"])
        self.assertEqual(res["selftest"], "PASS")


if __name__ == "__main__":
    unittest.main()
