# SPDX-License-Identifier: MIT
"""JuniorPython-Suite internalized: WorkflowEngine/Step parity,
DataPipeline protected-manifold guard (01_Legal/02_Assets), BaseTool
contract. Parquet/PyArrow/PySide6 dropped: in-memory cache + JSONL
strings, labelled. Model-agnostic runner callable, download locked."""
from __future__ import annotations
import json
from pathlib import Path
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output
FORBIDDEN=("01_Legal","02_Assets")
SUITE_PROTOCOL={"protocol":PROTOCOL,"rate":RATE,"bind":BIND,"flags":dict(FLAGS),
 "slot":20,"plane":"os","parquet":False,
 "generator":"callable(context)->floats|trits, model_pull=false"}
class WorkflowStep:
 def __init__(self,name,func,bitnet_runner=None):
  self.name=name; self.func=func; self.bitnet_runner=bitnet_runner
 def run(self,inputs):
  if self.bitnet_runner:
   return self.func(self.bitnet_runner.run_inference(inputs))
  return self.func(inputs)
class WorkflowEngine:
 def __init__(self,bitnet_runner=None):
  self.steps=[]; self.bitnet_runner=bitnet_runner; self.results=[]
 def add_step(self,name,func):
  self.steps.append(WorkflowStep(name,func,self.bitnet_runner))
 def run_workflow(self,initial_inputs):
  current=initial_inputs; self.results=[]
  for step in self.steps:
   result=step.run(current)
   self.results.append({"step":step.name,"result":result}); current=result
  return self.results
 def get_ui_state(self):
  return {"steps":[s.name for s in self.steps],"results":self.results}
def enforce_security(path):
 abs_path=str(Path(path).absolute())
 if any(f in abs_path for f in FORBIDDEN):
  raise PermissionError(f"[SECURITY] Pipeline access denied to protected manifold: {path}")
 return True
class DataPipeline:
 """In-memory stand-in: cache_tensor stores rows, append_log returns
 JSONL line; no parquet, no disk writes by default."""
 def __init__(self,cache_dir=".jp_cache"):
  enforce_security(cache_dir); self.cache_dir=cache_dir; self._cache={}
 def cache_tensor(self,data,filename):
  enforce_security(f"{self.cache_dir}/{filename}")
  if data: self._cache[filename]=[dict(r) for r in data]
 def load_tensor(self,filename):
  enforce_security(f"{self.cache_dir}/{filename}")
  return self._cache.get(filename)
 def append_log(self,stream_id,payload):
  enforce_security(f"{self.cache_dir}/{stream_id}")
  return json.dumps(payload)+"\n"
class BaseTool:
 app_context=None
 @classmethod
 def get_name(cls): raise NotImplementedError("Tool must define a name.")
 def setup_ui(self): raise NotImplementedError("Tool must construct its UI tensor here.")
 def set_context(self,context): self.app_context=context
def inference(prev="0"*16):
 eng=WorkflowEngine()
 eng.add_step("inc",lambda d:{"v":d["v"]+1})
 eng.add_step("dbl",lambda d:{"v":d["v"]*2})
 res=eng.run_workflow({"v":20})
 pipe=DataPipeline(); pipe.cache_tensor([{"v":42}],"demo")
 trits=[1,1,0,1]; pack=pack_i2s_hex(trits)
 note=f"pythonsuite workflow v={res[-1]['result']['v']} parquet=false local=true"
 return {"results":res,"ui_state":eng.get_ui_state(),
  "cached":pipe.load_tensor("demo"),"i2s_hex":pack,
  "receipt":gaia_receipt(note,prev,pack)}
def generate_workflow(generator,prev="0"*16):
 """4 trits (run,cache,download,cloud); download/cloud +1 never legal."""
 if not callable(generator): raise ValueError("generator must be a local callable")
 q=quantize_generator_output(generator({"protocol":SUITE_PROTOCOL}),n=4)
 t=q["trits"]; legal=t[2]!=1 and t[3]!=1
 note=f"pythonsuite generate trits={t} legal={legal} download=false cloud=false"
 return {"accepted":legal,"trits":t,"i2s_hex":q["i2s_hex"],
  "receipt":gaia_receipt(note,prev,q["i2s_hex"])}
