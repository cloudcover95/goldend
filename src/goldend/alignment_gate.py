# SPDX-License-Identifier: MIT
"""Standalone alignment gate: protocol/rate/flags/loopback/I2S vectors. rc0 aligned."""
import json,sys
from .core import PROTOCOL,RATE,BIND,FLAGS,pack_i2s_hex,canonical_close,flagstaff_votes
def check():
 checks={"protocol":PROTOCOL=="goldend-osai-omega/1","rate":RATE==0.05,"bind":BIND=="127.0.0.1","flags_false":all(FLAGS[k] is False for k in ("mint","socket","fetch","model_pull","ue5_launch","train","ml_kem")),"gaia_i2s_24":pack_i2s_hex([0,1,-1,0],"gaia")=="24","ms_i2s_49":pack_i2s_hex([0,1,-1,0],"ms")=="49","flagstaff6":all(flagstaff_votes("alignment gate structured note","0"*16,b"").values())}
 return {"protocol":PROTOCOL,"rate":RATE,"aligned":all(checks.values()),"checks":checks}
if __name__=="__main__":
 r=check(); print(json.dumps(r,indent=1)); sys.exit(0 if r["aligned"] else 1)
