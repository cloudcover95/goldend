import unittest
from goldend.benchmark112 import reconcile, CLAIMS
class T(unittest.TestCase):
 def test_reconcile(self):
  r=reconcile(); self.assertEqual(r["local_gate_rc"],0); self.assertFalse(r["watts_measured"])
  self.assertEqual(CLAIMS["gate_64_of_64_11s"]["verdict"],"external_unmeasured")
  self.assertIn("299/299",r["goldend_tests"])
if __name__=="__main__": unittest.main()
