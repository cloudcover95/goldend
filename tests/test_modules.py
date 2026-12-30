import sys, unittest
sys.path.insert(0,"/home/hatch/workspace/juniorcloud/goldend")
from goldend.fieldcore import tick, winsor_pack, N, CAP
from goldend.stonefield import StoneField
from goldend.koirig import Craft, steer_trit
from goldend.harness import run_slice
from goldend.rails import loopback_ok, PLANES
from goldend.converters import gaia_to_ms, ms_to_gaia
from goldend.pipelines import run_pipeline
from goldend.packers import pack_trits_dual
from goldend.filters import winsor_clip, gamma_filter, drift_stop
from goldend.temporals import Temporal
from goldend.actives import quant_locked, run_flow, parse_hhmm
class T(unittest.TestCase):
 def test_fieldcore(self):
  self.assertEqual((N,CAP),(32,64)); t=tick([1,-1,0.1]*20); self.assertEqual(t["n"],32); self.assertTrue(t["gaia_close"])
 def test_stonefield(self):
  s=StoneField(); self.assertEqual([s.cycle(0) for _ in range(3)],[1,-1,0]); p=s.seed_wave(); self.assertEqual(p["pos"]+p["neg"]+p["zero"],96)
 def test_koirig(self):
  self.assertEqual(steer_trit("KeyA"),1); c=Craft("land")
  for _ in range(60): c.step(1,1)
  self.assertGreater(c.yaw,0); self.assertLess(c.pose()["forward"][0],0)
 def test_harness_rails(self):
  self.assertTrue(run_slice("x",lambda:42)["ok"]); self.assertTrue(loopback_ok("127.0.0.1")); self.assertFalse(loopback_ok("0.0.0.0")); self.assertEqual(sum(PLANES.values()),28)
 def test_convert_pack(self):
  self.assertEqual(gaia_to_ms("24",4),"49"); self.assertEqual(ms_to_gaia("49",4),"24"); self.assertEqual(pack_trits_dual([0,1,-1,0]),{"gaia":"24","ms":"49"})
 def test_pipeline_filter(self):
  self.assertTrue(run_pipeline([[1,-1,0,2]]*3)["chain_valid"]); self.assertEqual(gamma_filter([1,-1,0],1),[1,-1,0]); self.assertFalse(drift_stop([1,2],[1,2])["stop"])
 def test_temporal_active(self):
  t=Temporal(); self.assertEqual(t.step("a",lambda:7),7)
  self.assertTrue(quant_locked("07:30",True)); self.assertFalse(run_flow("f","mcp_tool_call","07:30",True)["ok"])
  with self.assertRaises(ValueError): parse_hhmm("25:99")
if __name__=="__main__": unittest.main()
