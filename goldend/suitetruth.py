# SPDX-License-Identifier: MIT
"""suitetruth299 - goldend suite truth, staged only, no git.
Measured here 2027-01-02 from goldend repo root:
python3 -m unittest discover -s tests
Ran 723, failures 1, errors 0, skipped 1, passed 721.
Sole failure: test_sha_tag126 ledger parity, sealed 33
rows vs 38 collected bodies. Drift bodies are packs
123, 124, 124-duplicate, 125, 126 over sealed packs
95-122 plus 5 non-pack bodies. Genesis now anchors
pack126 close 71efeb86eaf08440, sealed tip stays
0979e260a91e702e. Jepa pipe cwd: fix261 staged, not
landed; from outside goldend root that file runs 17
with 1 error, from root it passes inside the 723.
Canonical ledger rebuild is its own slice on Cloud
word, never flipped silently. Weights absent,
train=false, sealed flags false, loopback rate 0.05.
Descriptive/paper, operator responsible."""
from __future__ import annotations
import hashlib, json
SCHEMA="juniorcloud-goldend-suitetruth/1"; SLOT=28; DIM=64
HEAD="180344c6"; LOOPBACK="127.0.0.1"; RATE_MILLI=50
FLAGS={"mint":False,"socket":False,"fetch":False,
 "model_pull":False,"ue5_launch":False,"ml_kem":False,
 "train":False,"weights_present":False,"server":False,
 "bind":False,"spawn":False,"automated_git":False,
 "advice":False,"executed":False,"silent_deny":False,
 "git":False,"push":False,"promoted":False,
 "ledger_flipped":False,"rebuild_done":False}
SUITE={"ran":723,"passed":721,"failures":1,"errors":0,
 "skipped":1,"cwd":"goldend repo root",
 "command":"python3 -m unittest discover -s tests",
 "fail_test":"test_sha_tag126.TestLedgerParity."
             "test_parity_with_canonical_ledger126",
 "fail_detail":"33 != 38 sealed rows vs bodies",
 "prior261":{"ran":723,"failures":1,"errors":1,
             "skipped":1}}
LEDGER={"sealed_rows":33,"sealed_pack_rows":28,
 "sealed_nonpack_rows":5,"bodies":38,"pack_bodies":33,
 "nonpack_bodies":5,"drift":5,
 "drift_packs":[123,124,124,125,126],
 "duplicate_pack124_rows":2,
 "sealed_pack_span":[95,122],
 "sealed_tip16":"0979e260a91e702e",
 "genesis_now16":"71efeb86eaf08440",
 "genesis_pack":126,"parity_ok":False}
JEPA={"fix_staged":"bench/patches261/"
        "test_jepa_pipe128_cwd.patch",
 "fix_landed":False,"relative_path_line":113,
 "outside_root":{"ran":17,"errors":1},
 "from_root":"passes inside suite 723"}
REBUILD=(
 "own slice on Cloud word, never silent flip",
 "dedupe duplicate pack124 deployment row first",
 "archive sealed 33-row ledger before rebuild",
 "genesis re-anchors pack126 close_256",
 "seal 37 deduped bodies, sha256 record + trit256",
 "update tip pin in test_sha_tag126 with rebuild",
 "verify both chains, rerun suite from root",
 "report new tip and count before any promotion",
)
def truth():
    return {"schema":SCHEMA,"slot":SLOT,"dim":DIM,
     "head":HEAD,"repo":"goldend","suite":dict(SUITE),
     "ledger":dict(LEDGER),"jepa_pipe":dict(JEPA),
     "rebuild_proposal":list(REBUILD),
     "rebuild_done":False,"ledger_flipped":False,
     "weights_absent":True,"train":False,
     "loopback":LOOPBACK,"rate_milli":RATE_MILLI,
     "promoted":False,"flags":dict(FLAGS),"git":False}
def bench(n=400):
    # Synthetic rows split by measured suite shares,
    # integer milli: pass 721/723, fail 1, skip 1.
    passed=(n*721)//723; failed=(n*1)//723
    held=n-passed-failed
    rec=dict(truth(),n=n,etched=passed,passed=0,
             held=held,failed_rows=failed,
             denominator=n,silent_deny=0)
    b=json.dumps(rec,sort_keys=True,
        separators=(",",":")).encode()
    rec["close"]=hashlib.sha256(b).hexdigest()[:16]
    return rec
if __name__=="__main__":
    print(json.dumps(bench(),sort_keys=True))
