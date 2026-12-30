# SPDX-License-Identifier: MIT
import unittest
from goldend.kinship16 import (AXES, variant_axes, kin_degree, kinship_pin,
    embed_text, run_variant, kinship16, kinship16_text, generate_kinship, inference,
    select_variants, fold_variants, route_prior, route_prior_text)
from goldend.core import junior_absmean
class T(unittest.TestCase):
    def test_axes_16_unique(self):
        seen={tuple(variant_axes(i)[a] for a in AXES) for i in range(16)}
        self.assertEqual(len(seen),16)
        with self.assertRaises(ValueError): variant_axes(16)
    def test_kin_degree(self):
        self.assertEqual(kin_degree(0,0)["relation"],"self")
        self.assertEqual(kin_degree(0,1)["relation"],"sibling")
        self.assertEqual(kin_degree(0,15)["relation"],"antipode")
        self.assertEqual(len(kinship_pin("x")),16)
    def test_deterministic_poll(self):
        a=kinship16_text("juniorllm web3node blackbox"); b=kinship16_text("juniorllm web3node blackbox")
        self.assertEqual(a["receipt"]["close"],b["receipt"]["close"])
        self.assertEqual(sum(a["tally"].values()),16)
        self.assertFalse(a["binding"]); self.assertFalse(a["custodial"])
        self.assertEqual(len(a["top3"]),3); self.assertEqual(len(a["fold_trits"]),64)
    def test_filters_key_exact(self):
        v=run_variant(embed_text("land sea"),8)
        self.assertEqual(v["key"],11*v["dot"]-9*v["ham_centroid"])
        self.assertEqual(v["gate_pass"],v["key"]>=-320)
    def test_legal_gate_rejected_not_repaired(self):
        self.assertFalse(kinship16([float("nan")]*8)["accepted"])
        self.assertFalse(generate_kinship(lambda c:[float("inf")])["accepted"])
        self.assertTrue(generate_kinship(lambda c:embed_text("ok"))["accepted"])
    def test_inference_flags(self):
        r=inference(); self.assertTrue(r["accepted"])
        self.assertEqual(r["receipt"]["votes_passed"],6)
        self.assertFalse(r["receipt"]["flags"]["model_pull"])
    def test_select_variants_filters(self):
        r=kinship16_text("juniorllm web3node blackbox kinship")
        gate=select_variants(r["variants"],gate_only=True)
        self.assertTrue(all(v["gate_pass"] for v in gate))
        self.assertEqual(len(gate),r["gate_pass_count"])
        route1=select_variants(r["variants"],axis="route",axis_value=1)
        self.assertEqual(len(route1),8)
        self.assertTrue(all(v["axes"]["route"]==1 for v in route1))
        keys=[v["key"] for v in route1]; self.assertEqual(keys,sorted(keys,reverse=True))
        with self.assertRaises(ValueError): select_variants(r["variants"],axis="nope")
    def test_fold_variants_parity(self):
        r=kinship16_text("land sea touring seacraft")
        f=fold_variants(r["variants"])
        self.assertEqual(f["members"],r["top3"])
        self.assertEqual(f["fold_trits"],r["fold_trits"])
        self.assertEqual(f["fold_i2s_hex"],r["fold_i2s_hex"])
        self.assertEqual(fold_variants([])["members"],[])
    def test_route_prior(self):
        cents={"landsea":junior_absmean(embed_text("landsea versus tournament JuniorLandTouring SeaCraft"))["trits"],
               "web3":junior_absmean(embed_text("web3node deck_port mce_node inference"))["trits"]}
        a=route_prior_text("landsea versus tournament SeaCraft coord_handoff",cents)
        b=route_prior_text("landsea versus tournament SeaCraft coord_handoff",cents)
        self.assertTrue(a["accepted"]); self.assertFalse(a["binding"])
        self.assertEqual(a["receipt"]["close"],b["receipt"]["close"])
        self.assertIn(a["fold_route"],cents); self.assertIn(a["baseline_route"],cents)
        self.assertEqual(set(a["fold_keys"]),set(cents))
        self.assertFalse(route_prior([float("nan")]*64,cents)["accepted"])
        with self.assertRaises(ValueError): route_prior([0.0]*64,{"x":[0]*8})
if __name__=="__main__": unittest.main()
