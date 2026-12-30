# SPDX-License-Identifier: MIT
import datetime, unittest
from goldend.convergence111 import *
from goldend.ecosystem import audit as eco
ETZ=ET
class T(unittest.TestCase):
 def test_codecs_prune(self):
  dense=[1,-1,1,0,-1,1,1,-1]*4; sparse=[0,0,0,1,0,0,-1,0]*4
  sf=StoneFieldStore(); a=sf.crystallize("d","fetch",dense); b=sf.crystallize("s","memsys",sparse)
  self.assertEqual((a["codec"],b["prev_close_256"]),("base243",a["close_256"]))
  r=sf.search(dense,12); self.assertEqual(r["filter_stats"]["pruned"],1)
  self.assertEqual([h["record_id"] for h in r["hits"]],["d"])
 def test_parse_gep_dual(self):
  self.assertFalse(parse_payload("m.gguf","x")["routed_to_text_index"])
  self.assertTrue(parse_payload("a.py","def f():\n return 1\n")["chunks"])
  c=[{"candidate_id":"b","parent_id":"r","policy_text":"x","quality":.9,"usage":.8,"coherence":.8,"recency":.9,"token_len":300,"asi":""},
     {"candidate_id":"c","parent_id":"r","policy_text":"y","quality":.89,"usage":.82,"coherence":.92,"recency":.95,"token_len":30,"asi":""}]
  self.assertEqual(pareto(c)[0]["candidate_id"],"c")
  d=dual_window_culling(); self.assertTrue(d["prefix_stable"]); self.assertEqual(d["response_signal"],"STOP_REDUNDANT_LOOP")
 def test_scheduler_mcp(self):
  rt=SchedulerRuntime(); slot=SLOTS[2]
  held=rt.dispatch(slot,now=datetime.datetime(2026,12,28,8,0,tzinfo=ETZ))
  self.assertEqual(held["admission"]["action"],"HOLD_QUANT_WINDOW_ET")
  order=[]
  rb=rt.dispatch(slot,steps=(("s1",lambda s:1,lambda s:order.append("s1")),("s2",lambda s:(_ for _ in ()).throw(RuntimeError()) ,None)),
                 now=datetime.datetime(2026,12,28,11,0,tzinfo=ETZ))
  self.assertEqual((rb["status"],order),("ROLLED_BACK",["s1"]))
  m=McpDraftBridge(); disc=m.handle({"id":1,"method":"server/discover","params":{}})
  self.assertIn("draft",disc["result"]["protocolVersion"])
  elic=m.handle({"id":2,"method":"tools/call","params":{"name":"scheduler_dispatch_task","arguments":{"slot_id":"omega_cad_manifest_gate","apply":True}}})
  # may be quant/thermal dependent on wall clock: either elicitation or task handle
  self.assertTrue(elic["result"].get("type")=="InputRequiredResult" or "task_handle" in elic["result"])
 def test_ecosystem65(self):
  a=eco(); self.assertTrue(a["aligned"],a); self.assertEqual(a["modules_mapped"], 139)
  self.assertTrue(inference()["audit_ok"])
if __name__=="__main__": unittest.main()
