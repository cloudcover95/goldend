import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]))
from goldend.indexing import build_index,top3_fold,pack_trits
import random
class T(unittest.TestCase):
 def test_strat(self):
  inv={"A":{"runtime":"os","pin_status":"pin:live"}}
  recs=[{"path":f"repos/A/f{i}.py","domain":"kernel_engines","domain_score":1-i/1000,
         "i2s_hex":pack_trits([random.Random(i*64+j).choice([-1,0,1]) for j in range(64)])} for i in range(80)]
  idx=build_index(recs,inv)
  self.assertLessEqual(idx["planes"]["os"]["cap_used"],64)
  self.assertGreater(idx["planes"]["os"]["min_pair_ham_selected"],20)
 def test_fold(self): self.assertEqual(top3_fold([[1,0,-1,1]]*3)["members"][0],"stell-06-comp-5-octa")
 def test_fold_trit_majority_sign_abc(self):
  f=top3_fold([[1,1,-1,0],[0,1,0,0],[1,-1,1,0]])  # sign(a+b-c)=[0,1,-1,0]
  self.assertEqual(f["fold"],"sign(a+b-c)"); self.assertEqual(f["i2s_hex"],"24")
  self.assertEqual(top3_fold([[1,0,-1,1]]*3)["i2s_hex"],"61")  # gaia [1,0,-1,1]
if __name__=="__main__": unittest.main()
