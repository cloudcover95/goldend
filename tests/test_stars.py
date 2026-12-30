# SPDX-License-Identifier: MIT
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend.stars import (pack_layout, unpack_layout, choose_layout,
    prune_scan, star_variant, variant_drift, verify_bundle,
    stars_status, VARIANTS)
from goldend.stellation import signal_wave
from goldend.core import pack_trits

class TestStars(unittest.TestCase):
    def test_layout_roundtrips_all(self):
        for trits in ([0,1,-1,0]*25, [0]*90+[1,-1]*5, [1]*64,
                      [0]*64, [1,-1]*32):
            for fmt in ("i2s_gaia","i2s_ms","base243","bitcos","csr_ternary"):
                p = pack_layout(trits, fmt=fmt)
                self.assertEqual(unpack_layout(p), list(trits), fmt)
    def test_router_regimes(self):
        self.assertEqual(choose_layout(0.3,"hot")["format"],"i2s_gaia")
        self.assertEqual(choose_layout(0.3)["format"],"base243")
        self.assertEqual(choose_layout(0.5)["format"],"bitcos")
        self.assertEqual(choose_layout(0.9)["format"],"csr_ternary")
        self.assertEqual(choose_layout(0.38,prev="bitcos")["format"],"bitcos")
    def test_gaia_ms_vectors(self):
        self.assertEqual(pack_trits([0,1,-1,0],"gaia").hex(),"24")
        self.assertEqual(pack_trits([0,1,-1,0],"ms").hex(),"49")
    def test_prune_exact_no_fn(self):
        import random
        rng=random.Random(7)
        rows=[[rng.choice((-1,0,1)) for _ in range(64)] for _ in range(300)]
        q=rows[0]
        for theta in (-10,0,5,15,25):
            r=prune_scan(q,rows,theta)
            kept={k["idx"] for k in r["kept"]}
            for i,row in enumerate(rows):
                if sum(a*b for a,b in zip(q,row))>=theta:
                    self.assertIn(i,kept)
            self.assertEqual(r["pruned"]+len(kept),300)
    def test_variants_deterministic_teacher(self):
        w=signal_wave("web3node")
        for v in VARIANTS:
            a,b=star_variant(v,w),star_variant(v,w)
            self.assertEqual(a["trits"],b["trits"])
        self.assertTrue(star_variant("star-var-floatmat",w)["teacher_only"])
        self.assertFalse(star_variant("star-base-linear",w)["teacher_only"])
        d=variant_drift(w); self.assertEqual(d["star-base-linear"]["ham_vs_base"],0)
    def test_rejected_not_repaired(self):
        with self.assertRaises(ValueError): pack_layout([2,0,1])
        with self.assertRaises(ValueError): star_variant("star-base-linear",[float("nan")]*32)
        with self.assertRaises(ValueError): star_variant("nope",[0.0]*32)
    def test_bundle_gate(self):
        self.assertFalse(verify_bundle({"close":"a"*16})["ok"])
        self.assertFalse(verify_bundle({"close_256":"a"*64})["ok"])
        self.assertTrue(verify_bundle({"close_256":"a"*64},trusted=True)["ok"])
        self.assertTrue(verify_bundle({"close_256":"a"*64,"hmac_sha256":"b"*64})["ok"])
    def test_status_registry28(self):
        s=stars_status()
        self.assertEqual(s["registry"]["slots"],28)
        self.assertEqual(s["registry"]["promotion"]["27"],"JuniorSea")
        self.assertFalse(any(s["flags"].values()))
        self.assertEqual(s["receipt"]["votes_passed"],6)
if __name__=="__main__": unittest.main()
