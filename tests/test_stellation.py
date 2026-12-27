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
