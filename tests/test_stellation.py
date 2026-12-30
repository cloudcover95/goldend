import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]))
from goldend.stellation import comparative_matrix,int_score,STELLATIONS,TOP3_TRIAD
class T(unittest.TestCase):
 def test_matrix(self):
  r=comparative_matrix()
  self.assertEqual(len(STELLATIONS),10); self.assertEqual(r["matrix"]["web3node"]["ham_mean"],22.8)
  self.assertEqual(r["matrix"]["web3node"]["top3_consensus"]["i2s_hex"],"86240aa289922295")
  self.assertEqual(r["matrix"]["stock"]["top3_consensus"]["mean_agreement"],0.5521)
 def test_int_affine(self):
  # float scorer = int/2560+0.725 exact
  self.assertAlmostEqual(int_score(0,0)/2560+0.725,0.725)
  s=comparative_matrix()["identities"]["stell-06-comp-5-octa"]["scorer"]
  self.assertAlmostEqual(s["route_int_score"]/2560+0.725,0.7,places=9)
if __name__=="__main__": unittest.main()

class FilterT(unittest.TestCase):
 def test_views_fold_route(self):
  from goldend.stellation import (stellation_views,fold_views,filter_route,
   linear_golden_wave,signal_wave,planes_from_trits,view_keys,N_DIM)
  from goldend.core import junior_absmean
  wave=linear_golden_wave(signal_wave("web3node"))
  views=stellation_views(wave)
  self.assertEqual(len(views),10)
  for v in views.values():
   self.assertEqual(len(v["trits"]),N_DIM)
   self.assertTrue(all(t in (-1,0,1) for t in v["trits"]))
   self.assertIn(v["layout"],("bitcos","base243"))
  top3=fold_views(views,TOP3_TRIAD)
  self.assertEqual(top3["members"],list(TOP3_TRIAD))
  cents={"web3node":junior_absmean(wave)["trits"],
         "stock":junior_absmean(linear_golden_wave(signal_wave("stock")))["trits"],
         "landsea":junior_absmean(linear_golden_wave(signal_wave("landsea")))["trits"]}
  r=filter_route(wave,cents,gate_key=-320)
  self.assertTrue(r["prune"]["exact_vs_brute"])
  self.assertEqual(r["prune"]["pairs"],30)
  self.assertEqual(r["best_of_10"]["key"],
   max(r["strategies"][s]["key"] for s in views))
  self.assertEqual(r["receipt"]["votes_passed"],6)
  # key identity vs list dot/ham
  trits=views["stell-01-convex-icosa"]["trits"]
  ks=view_keys(trits,cents)
  for name,ct in cents.items():
   dot=sum(a*b for a,b in zip(trits,ct))
   ham=sum(abs(a-b) for a,b in zip(trits,ct))  # plane ham == L1
   self.assertEqual(ks[name],11*dot-9*ham)
 def test_rejected_not_repaired(self):
  from goldend.stellation import stellation_views,filter_route,planes_from_trits
  with self.assertRaises(ValueError): stellation_views([0.0]*31)
  with self.assertRaises(ValueError): stellation_views([float("nan")]*32)
  with self.assertRaises(ValueError): planes_from_trits([2,0,1])
  with self.assertRaises(ValueError):
   filter_route([0.0]*32,{"x":[0]*31})

class Dim64ViewspaceT(unittest.TestCase):
 def test_dim64_view_and_centroids(self):
  from goldend.stellation import (stellation_view_dim,viewspace_centroids,
   stellation_views,linear_golden_wave,signal_wave)
  wave64=[float((i%3)-1) for i in range(64)]
  v=stellation_view_dim(wave64,"stell-02-great-icosa")
  self.assertEqual((v["dim"],len(v["trits"])),(64,64))
  self.assertTrue(all(t in (-1,0,1) for t in v["trits"]))
  # dim32 parity with stellation_views
  w32=linear_golden_wave(signal_wave("web3node"))
  self.assertEqual(stellation_view_dim(w32,"stell-01-convex-icosa")["trits"],
   stellation_views(w32)["stell-01-convex-icosa"]["trits"])
  cents=viewspace_centroids({"a":[wave64,wave64],"b":[[-x for x in wave64]]},
   "stell-02-great-icosa",weights_by_name={"a":[0.25,1.0],"b":[1.0]})
  self.assertEqual(len(cents["a"]),64)
  with self.assertRaises(ValueError): stellation_view_dim([0.0]*63,"stell-02-great-icosa")
  with self.assertRaises(ValueError): stellation_view_dim(wave64,"stell-99")
  with self.assertRaises(ValueError):
   viewspace_centroids({"a":[wave64]},"stell-02-great-icosa",
    weights_by_name={"a":[-1.0]})
