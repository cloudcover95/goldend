# SPDX-License-Identifier: MIT
import math,random,unittest
from goldend.ecosystem import MODULE_MAP
from goldend.inference_training117 import *
class TestInferenceTraining117(unittest.TestCase):
    def test_status96(self):
        s=inference_training117_status();self.assertEqual(s["ecosystem_modules"],96)
        self.assertEqual(len(MODULE_MAP), 141);self.assertFalse(s["silent_default"])
    def test_features_sign_magnitude_separate(self):
        p=[100+i*0.2+math.sin(i/4) for i in range(80)]
        fv=feature_vector(p);self.assertEqual(len(fv["trits"]),9)
        self.assertIn(fv["sign_channel"],(-1,0,1))
        self.assertTrue(0<=fv["magnitude_channel"]<=1)
    def test_jsonl_dedupe_empty(self):
        rows=[dataset_row("a","x"),dataset_row("a","x"),dataset_row(" ","y")]
        out=to_jsonl(rows);self.assertEqual(out.count("\n"),1)
    def test_heldout(self):
        random.seed(117);samples=[]
        for i in range(200):
            label=i%2;base=[1]*9 if label else [-1]*9
            samples.append(([t if random.random()>0.2 else 0 for t in base],label))
        ev=heldout_eval(samples);self.assertGreater(ev["accuracy_covered"],0.9)
        self.assertGreater(ev["coverage"],0.9)
    def test_predict_abstain_tie(self):
        cent={0:[1,0],1:[1,0]};self.assertTrue(predict([1,0],cent)["abstain"])
if __name__=="__main__":unittest.main()
