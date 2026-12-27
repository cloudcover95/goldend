import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from goldend.live_rails import *
class T(unittest.TestCase):
 def test_all_ok_deterministic(self):
  a=inference(); b=inference(); self.assertTrue(a["ok"]); self.assertEqual(a,b)
  self.assertEqual(a["live_main"][:8],"227d21aa")
 def test_gates_reject_not_repair(self):
  self.assertFalse(sov_pio(domain="equity")["ok"])
  self.assertEqual(sov_pio((10,0,0),0,(0,1.0))["packet"],HALT_PACKET)
  self.assertFalse(universal_asset(1,1,1,generator=lambda c:[0,1,0])["ok"])
  self.assertFalse(compute_bus({"area":"external_cloud"})["ok"])
  self.assertFalse(compute_bus({"private":True,"consent":False})["ok"])
  self.assertFalse(compute_bus({"area":"stock","hhmm":"08:00","action":"trade"})["ok"])
 def test_bus_ring_flush(self):
  bus=SovereignBus(ring_cap=8)
  for i in range(10): bus.submit([i,-i,1])
  f=bus.flush(); self.assertEqual((f["flushed"],f["submitted"],f["parquet"]),(8,10,False))
 def test_model_agnostic(self):
  self.assertTrue(inference(generator=lambda c:[0.1,-0.2,0.0])["ok"])
  self.assertTrue(inference(generator=lambda c:[0,0,0])["ok"])
if __name__=="__main__": unittest.main()
