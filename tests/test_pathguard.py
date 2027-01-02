import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__),".."))
try:
    from pathguard import PathGuard, bench, DESCRIPTOR
except ImportError:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__),"..","core"))
    from pathguard import PathGuard, bench, DESCRIPTOR

class T(unittest.TestCase):
    def setUp(self):
        self.td=tempfile.TemporaryDirectory()
        self.ui=os.path.join(self.td.name,"ui")
        os.makedirs(os.path.join(self.ui,"modern_pair"))
        open(os.path.join(self.ui,"modern_pair","app.js"),"w").write("x")
        self.secret=os.path.join(self.td.name,"secret.txt")
        open(self.secret,"w").write("s")
        os.symlink(self.secret, os.path.join(self.ui,"link.txt"))
        self.g=PathGuard({"tree":self.ui},sensitive=[self.secret])
    def tearDown(self): self.td.cleanup()
    def test_modern_pair_subpath_passes(self):
        r=self.g.check("modern_pair/app.js")
        self.assertEqual(r["decision"],"allow")
        self.assertEqual(r["relative"],"modern_pair/app.js")
    def test_traversal_deny_logged(self):
        r=self.g.check("../secret.txt")
        self.assertEqual(r["decision"],"deny")
        self.assertEqual(r["reason"],"traversal_outside_root")
        self.assertEqual(self.g.deny_log[-1]["path"],"../secret.txt")
        self.assertEqual(self.g.deny_log[-1]["boundary"],"tree")
    def test_symlink_escape_deny_logged(self):
        r=self.g.check("link.txt")
        self.assertEqual(r["reason"],"symlink_escape")
        self.assertEqual(len(self.g.deny_log),1)
    def test_sibling_prefix_trick_denied(self):
        evil=self.ui+"_evil"; os.makedirs(evil)
        r=self.g.check(os.path.join(evil,"x.js"))
        self.assertEqual(r["decision"],"deny")
    def test_sensitive_exact_only(self):
        self.assertEqual(self.g.check(self.secret,"sensitive")["decision"],"allow")
        r=self.g.check(self.secret+"/child","sensitive")
        self.assertEqual(r["reason"],"sensitive_not_allowlisted")
    def test_unknown_boundary_loud(self):
        r=self.g.check("modern_pair/app.js","nope")
        self.assertEqual(r["reason"],"unknown_boundary")
    def test_no_silent_deny_bench(self):
        b=bench(400)
        self.assertEqual(b["silent_deny"],0)
        self.assertEqual(b["deny"],b["deny_logged"])
        self.assertEqual(b["allow"]+b["deny"],400)
    def test_descriptor(self):
        self.assertEqual(DESCRIPTOR["allowlist_bump"],"sensitive_only")
        self.assertFalse(DESCRIPTOR["goldend"])
        self.assertTrue(DESCRIPTOR["same_applies"])
if __name__=="__main__": unittest.main()
