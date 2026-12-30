import unittest
from goldend.packaging import package_status, receipt, VERSION, _candidate_roots
class T(unittest.TestCase):
 def test_ready(self):
  s=package_status(); self.assertEqual(s["status"],"ready"); self.assertEqual(s["version"],VERSION)
  self.assertTrue(s["zero_base_deps"]); self.assertEqual(s["registry"]["sea_slot"],27)
  self.assertFalse(s["daemon_started"]); self.assertEqual(s["network_calls"],0)
 def test_candidate_roots_cover_sandbox_layout(self):
  cands=[str(c) for c in _candidate_roots()]
  self.assertIn("/repos/JuniorHome",cands)
  self.assertTrue(any(c.endswith("repos/JuniorHome") for c in cands))
 def test_receipt(self):
  r=receipt(); self.assertEqual(r["protocol"],"goldend-osai-omega/1"); self.assertEqual(r["rate"],0.05)
if __name__=="__main__": unittest.main()
