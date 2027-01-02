import os,sys,unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","core"))
import readme as m
class T(unittest.TestCase):
    def test_order(self):
        self.assertEqual(m.inventory()["order"],
          ["switch263","pathguard296",
           "fullstack297","readme298"])
        self.assertEqual(m.inventory()["repo"],"goldend")
        self.assertEqual(m.inventory()["head"],"180344c6")
    def test_totals(self):
        i=m.inventory()
        self.assertEqual((i["files"],i["bytes"],i["tests"]),
                         (9,41347,32))
        self.assertFalse(i["git"])
        self.assertTrue(i["weights_absent"])
        self.assertFalse(i["train"])
    def test_flags(self):
        self.assertTrue(all(v is False for v in m.FLAGS.values()))
        i=m.inventory()
        self.assertEqual(i["loopback"],"127.0.0.1")
        self.assertEqual(i["rate_milli"],50)
        self.assertEqual(i["live"],["lean_trit","shoreline",
          "swarm","research","master"])
    def test_bench(self):
        r=m.bench(); self.assertEqual(r["denominator"],400)
        self.assertEqual(r["etched"]+r["passed"]+r["held"],400)
        self.assertEqual(r["silent_deny"],0)
        self.assertEqual(m.bench()["close"],r["close"])
if __name__=="__main__": unittest.main()
