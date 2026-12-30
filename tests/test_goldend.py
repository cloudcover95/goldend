import sys,pathlib,tempfile,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from goldend import *
from goldend.alignment_gate import check
class T(unittest.TestCase):
 def test_i2s(self):
  self.assertEqual(pack_i2s_hex([0,1,-1,0],"gaia"),"24")
  self.assertEqual(pack_i2s_hex([0,1,-1,0],"ms"),"49")
  self.assertEqual(pack_i2s_hex([0,1,-1,0,1,1,-1],"gaia"),"2425")
  self.assertEqual(unpack_trits(pack_trits([1,-1,0,1,0],"gaia"),5,"gaia"),[1,-1,0,1,0])
  self.assertEqual(translate_packed(bytes.fromhex("24"),4,"gaia","ms").hex(),"49")
 def test_absmean(self):
  r=junior_absmean([0,1,-1,0.01,-2,2]); self.assertEqual(r["n"],6); self.assertTrue(r["i2s_hex"])
 def test_receipt_chain(self):
  with tempfile.TemporaryDirectory() as td:
   p=pathlib.Path(td)/"l.jsonl"
   r1=evaluate_and_emit("receipt: goldend selftest genesis tick",pack=b"\x55\xaa",ledger_path=p)
   r2=evaluate_and_emit("receipt: goldend selftest chained tick",pack=b"\x01\x02",ledger_path=p)
   self.assertTrue(r1["ok"] and r2["row"]["prev"]==r1["close"])
   self.assertTrue(verify_chain([r1["row"],r2["row"]]))
   bad=evaluate_and_emit("receipt: tamper test note",ledger_path=p,invariants_override={"mint":True})
   self.assertFalse(bad["ok"])
 def test_gate(self): self.assertTrue(check()["aligned"])
if __name__=="__main__": unittest.main()
