# SPDX-License-Identifier: MIT
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend.jepa import (sigreg, sigreg_grad, llm_jepa_loss, W158A8Predictor,
    choose_format, pack_weights, unpack_weights, bitcos_pack,
    bitcos_unpack, two_stage_retrieve, synthetic_reproduce,
    claim_audit, inference, _gauss_stream)

class T(unittest.TestCase):
    def test_sigreg_collapsed_gt_isotropic(self):
        iso = [_gauss_stream(f"iso{i}", 16) for i in range(128)]
        collapsed = [[0.5]*16 for _ in range(128)]
        a = sigreg(iso, 32, "s")["sigreg"]
        b = sigreg(collapsed, 32, "s")["sigreg"]
        self.assertLess(a, 0.02); self.assertGreater(b, 10*a)
        self.assertFalse(sigreg(iso, 8, "s")["svd"])
    def test_sigreg_grad_finite_diff_and_descent(self):
        emb = [[x*0.3 for x in _gauss_stream(f"g{i}", 8)] for i in range(16)]
        v, g = sigreg_grad(emb, 16, "s")
        self.assertAlmostEqual(v, sigreg(emb, 16, "s")["sigreg"], places=12)
        eps = 1e-5
        for i, k in ((0, 0), (3, 5), (15, 7)):
            ep = [r[:] for r in emb]; ep[i][k] += eps
            em = [r[:] for r in emb]; em[i][k] -= eps
            fd = (sigreg(ep, 16, "s")["sigreg"]
                  - sigreg(em, 16, "s")["sigreg"]) / (2*eps)
            self.assertAlmostEqual(fd, g[i][k], places=8)
        stepped = [[x - 16*g[i][k] for k, x in enumerate(row)]
                   for i, row in enumerate(emb)]
        self.assertLess(sigreg(stepped, 16, "s")["sigreg"], v)
    def test_llm_jepa_loss(self):
        r = llm_jepa_loss([1,0],[1,0], embeddings=[[1,0],[0,1]]*32)
        self.assertEqual(r["cosine_distance"], 0.0)
        self.assertAlmostEqual(r["loss"], 0.05*r["sigreg"])
        r2 = llm_jepa_loss([1,0],[-1,0])
        self.assertEqual(r2["cosine_distance"], 2.0)
    def test_w158a8_forward_integer_path(self):
        m = W158A8Predictor(16, 16)
        out = m.forward([0.1*i-0.8 for i in range(16)])
        self.assertEqual(len(out), 16)
        st = m.storage()
        self.assertEqual(st["params"], 256)
        self.assertLess(st["bytes"], st["fp16_bytes"]//4)
        self.assertEqual(st["a8_activation_bytes"], 16)
    def test_crossover_band(self):
        self.assertEqual(choose_format(0.375)["format"], "base243")
        self.assertEqual(choose_format(0.40)["format"], "bitcos")
        self.assertEqual(choose_format(0.40)["bitcos_bpw"], 1.6)
        self.assertEqual(choose_format(0.39)["format"], "base243")
        self.assertEqual(choose_format(0.39, prev="bitcos")["format"], "bitcos")
        self.assertEqual(choose_format(0.6)["bpw"], 1.4)
        with self.assertRaises(ValueError): choose_format(1.5)
    def test_codecs_roundtrip_both_formats(self):
        for z in (0.1, 0.5, 0.9):
            n = 1000; nz = int(n*z)
            t = [0]*nz + [1,-1]*((n-nz)//2)
            p = pack_weights(t)
            self.assertEqual(unpack_weights(p), t, z)
        t = [1,0,-1,0,1,1,-1,0,0,1]
        self.assertEqual(bitcos_unpack(bitcos_pack(t), len(t)), t)
    def test_two_stage_retrieve(self):
        corpus = [_gauss_stream(f"d{i}", 16) for i in range(64)]
        r = two_stage_retrieve(corpus[7], corpus, k=5)
        self.assertEqual(r["indices"][0], 7)
        self.assertEqual(r["shortlist"], 40)
    def test_synthetic_reproduce(self):
        s = synthetic_reproduce()
        self.assertGreater(s["mean_cosine_after"],
                           s["mean_cosine_before"] + 0.3)
        self.assertGreater(s["sigreg_collapsed"],
                           5*s["sigreg_isotropic_gaussian"])
        self.assertGreaterEqual(s["two_stage_recall_at_5"], 0.8)
    def test_claim_audit_stale_and_conditional(self):
        v = [c["verdict"] for c in claim_audit()]
        self.assertIn("unreadable_signin_wall", v)
        self.assertIn("stale_already_done_or_forbidden", v)
        self.assertIn("conditional", v)
    def test_inference_receipt_flags(self):
        r = inference()
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertFalse(any(v for k, v in r["receipt"]["flags"].items()
                             if k != "svd_removed"))
        self.assertEqual(inference()["close"], r["close"])
if __name__ == "__main__":
    unittest.main()
