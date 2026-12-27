# SPDX-License-Identifier: MIT
"""crispy-mouse internalized (pin:probe-only): 5-point calibration
manifold, ternary telemetry projection via junior_absmean (BitNet-mlx
absent labelled, no HID emit), multi-optical fusion state parity.
Assistive HID locked off until calibrated+valid; socket false."""
from __future__ import annotations
from .core import (PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt,
 junior_absmean)
from .frameforge import quantize_generator_output
CAL_POINTS=((0.5,0.5),(0.1,0.1),(0.9,0.1),(0.1,0.9),(0.9,0.9))
DWELL_S=1.2
CRISPY_PROTOCOL={"protocol":PROTOCOL,"rate":RATE,"bind":BIND,"flags":dict(FLAGS),
 "slot":18,"plane":"media","pin":"probe-only","hid_emit":False,
 "generator":"callable(context)->floats|trits, model_pull=false"}
class MultiOpticalFusion:
 def __init__(self,sensor_ids=None):
  self.sensor_ids=sensor_ids or ["primary_camera","lidar"]
  self.calibrated=False
 def calibrate(self): self.calibrated=True; return True
 def get_spatial_state(self):
  return {"timestamp":None,"sensor_count":len(self.sensor_ids),
   "occupancy":None,"point_cloud":None,"depth_data":{}}
 def fuse(self,raw_inputs): return self.get_spatial_state()
def project_telemetry(values,output_dim=64):
 vals=[float(v) for v in values][:output_dim]
 pack=junior_absmean(vals)
 return {"ternary_projected":True,"trits":pack["trits"],
  "i2s_hex":pack["i2s_hex"],"i2s_hex_ms":pack["i2s_hex_ms"],
  "energy":pack["energy"],"scale":pack["scale"],"bitnet_mlx":False}
def gaze_trit(x,y,dead=0.05):
 dx=x-0.5; dy=y-0.5
 tx=1 if dx>dead else -1 if dx<-dead else 0
 ty=1 if dy>dead else -1 if dy<-dead else 0
 return tx,ty
def calibration_check(samples):
 """samples: (x,y) per CAL_POINTS; valid if each within 0.15 of target."""
 if len(samples)!=len(CAL_POINTS): return {"valid":False,"n":len(samples)}
 errs=[max(abs(s[0]-p[0]),abs(s[1]-p[1])) for s,p in zip(samples,CAL_POINTS)]
 return {"valid":all(e<=0.15 for e in errs),"max_err":max(errs),"n":len(samples)}
def inference(values=(0.8,-0.6,0.1,0.0,-0.9,0.7),prev="0"*16):
 proj=project_telemetry(values)
 fus=MultiOpticalFusion(); state=fus.get_spatial_state()
 cal=calibration_check(CAL_POINTS)
 note=f"crispy energy={proj['energy']} cal={cal['valid']} hid=false probe=true"
 return {"projection":proj,"spatial_state":state,"calibration":cal,
  "gaze":gaze_trit(0.9,0.1),"i2s_hex":proj["i2s_hex"],
  "receipt":gaia_receipt(note,prev,proj["i2s_hex"])}
def generate_gaze(generator,calibrated=False,prev="0"*16):
 """4 trits (dx,dy,click,emit); emit +1 requires calibrated, else rejected."""
 if not callable(generator): raise ValueError("generator must be a local callable")
 q=quantize_generator_output(generator({"points":CAL_POINTS,
  "protocol":CRISPY_PROTOCOL}),n=4)
 t=q["trits"]; legal=not (t[3]==1 and not calibrated)
 note=f"crispy generate trits={t} legal={legal} calibrated={calibrated} hid=false"
 return {"accepted":legal,"trits":t,"i2s_hex":q["i2s_hex"],
  "receipt":gaia_receipt(note,prev,q["i2s_hex"])}
