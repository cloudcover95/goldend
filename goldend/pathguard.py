# SPDX-License-Identifier: MIT
"""pathguard - path checks without shooting foot.
Stage296. Cloud: over-tight checks break legit
subpaths (ui/modern_pair desktop_server), silent
denies look like stalls, refactor tax allowlist
bump. Fix: strict single-file exact-read guard
on sensitive boundaries; non-sensitive trees use
canonical realpath prefix containment; every deny
logs exact path + reason + boundary, no silent
deny. Allowlist bump only for sensitive exact.
Pin protocol is just that: pin = exact sensitive,
tree = prefix. Inference aligned later to
architectures as ring caught; whole point of
LLM route trees. Not goldend; same applies.
Descriptive/paper, operator responsible. Pure
stdlib, JUNIOR_SVD=0, train=false, weights_absent.
Gaia 0x24 internal, MS 0x49 export only.
Gate-320 tie photon-held. Staged only, no git.
"""
from __future__ import annotations
import hashlib, json, os, tempfile

SCHEMA="juniorcloud-pathguard/1"
CLOSE_FORMULA_ID="sha256_canon_json_excl_wall_close16_alias_v1"
GATE=-320; DIM=64; JUNIOR_SVD=0
FLAGS={"mint":False,"socket":False,"fetch":False,
 "model_pull":False,"ue5_launch":False,"ml_kem":False,
 "train":False,"live":False,"weights_present":False,
 "server":False,"bind":False,"spawn":False,
 "automated_git":False,"advice":False,"executed":False,
 "silent_deny":False}
DESCRIPTOR={
 "pin_protocol":"pin_exact_sensitive_tree_prefix",
 "sensitive":"exact_read_allowlist_strict",
 "tree":"canonical_realpath_prefix",
 "deny":"log_exact_path_reason_boundary",
 "allowlist_bump":"sensitive_only",
 "route_tree":"inference_aligned_later_ring_caught",
 "goldend":False,"same_applies":True,
 "ui194":"modern_pair_subpath_passes"}

def _canon(p): return os.path.realpath(p)
def _inside(root,path):
    try: return os.path.commonpath([root,path])==root
    except ValueError: return False

class PathGuard:
    """Tree prefix + sensitive exact, loud denies."""
    def __init__(self,roots=None,sensitive=()):
        self.roots={k:_canon(v) for k,v in (roots or {}).items()}
        self.sensitive={_canon(p) for p in sensitive}
        self.deny_log=[]
    def _deny(self,path,reason,boundary):
        rec={"decision":"deny","path":str(path),
             "reason":reason,"boundary":boundary}
        self.deny_log.append(rec); return dict(rec)
    def check_tree(self,path,boundary="tree"):
        if not path or "\x00" in str(path):
            return self._deny(path,"empty_or_nul",boundary)
        if boundary not in self.roots:
            return self._deny(path,"unknown_boundary",boundary)
        root=self.roots[boundary]
        raw=str(path)
        joined=raw if os.path.isabs(raw) else os.path.join(root,raw)
        lexical=os.path.abspath(joined)
        canon=_canon(joined)
        if ".." in raw.replace("\\","/").split("/"):
            if not _inside(root,canon):
                return self._deny(raw,"traversal_outside_root",boundary)
        if _inside(root,lexical) and not _inside(root,canon):
            return self._deny(raw,"symlink_escape",boundary)
        if not _inside(root,canon):
            return self._deny(raw,"outside_root",boundary)
        return {"decision":"allow","path":raw,
                "reason":"ok_prefix","boundary":boundary,
                "relative":os.path.relpath(canon,root)}
    def check_sensitive(self,path,boundary="sensitive"):
        if not path or "\x00" in str(path):
            return self._deny(path,"empty_or_nul",boundary)
        canon=_canon(str(path))
        if canon in self.sensitive:
            return {"decision":"allow","path":str(path),
                    "reason":"sensitive_exact","boundary":boundary}
        return self._deny(path,"sensitive_not_allowlisted",boundary)
    def check(self,path,boundary="tree"):
        if boundary=="sensitive":
            return self.check_sensitive(path,boundary)
        return self.check_tree(path,boundary)

def junior_absmean_milli(vals):
    v=[abs(int(x)) for x in vals]; n=len(v)
    if n==0: return []
    s=sorted(v); cap=s[((n-1)*95)//100]
    capped=[min(x,cap) for x in v]; tot=sum(capped)
    if tot==0: return [0]*n
    return [(1 if x>0 else -1 if x<0 else 0)
            if 2*abs(int(x))*n>tot else 0 for x in vals]

def close_of(obj):
    raw=json.dumps(obj,sort_keys=True,separators=(",",":")).encode()
    return hashlib.sha256(raw).hexdigest()[:16]

def bench(n=400):
    with tempfile.TemporaryDirectory() as td:
        ui=os.path.join(td,"ui"); mp=os.path.join(ui,"modern_pair")
        os.makedirs(mp)
        open(os.path.join(mp,"app.js"),"w").write("x")
        secret=os.path.join(td,"secret.txt")
        open(secret,"w").write("s")
        os.symlink(secret,os.path.join(ui,"link.txt"))
        g=PathGuard({"tree":ui},sensitive=[secret])
        cases=[("modern_pair/app.js","tree"),
               ("../secret.txt","tree"),
               ("link.txt","tree"),
               ("modern_pair/../modern_pair/app.js","tree"),
               (secret,"sensitive"),
               (secret+"/child","sensitive"),
               ("nope/x.js","missing"),
               ("","tree")]
        allow=deny=0; reasons={}
        for i in range(n):
            p,b=cases[i%len(cases)]
            r=g.check(p,b)
            if r["decision"]=="allow": allow+=1
            else:
                deny+=1; reasons[r["reason"]]=reasons.get(r["reason"],0)+1
        out={"n":n,"allow":allow,"deny":deny,
             "deny_logged":len(g.deny_log),"reasons":reasons,
             "silent_deny":deny-len(g.deny_log),
             "descriptor":DESCRIPTOR,"flags":FLAGS}
        out["close"]=close_of(out); return out

if __name__=="__main__":
    print(json.dumps(bench(),sort_keys=True))
