import unittest
from goldend.pyto_network119 import MEASURED, status
from goldend.ecosystem import MODULE_MAP
class T(unittest.TestCase):
    def test_alias(self):
        self.assertEqual(MEASURED["network_target"],"nwnode://domain-Network")
        self.assertFalse(MEASURED["network_contents_in_drive"])
        self.assertTrue(MEASURED["v01_keys_placeholder"])
    def test_status(self):
        s=status(); self.assertEqual(len(MODULE_MAP), 148)
        self.assertFalse(s["flags"]["fetch"]); self.assertFalse(s["flags"]["socket"])
if __name__=="__main__": unittest.main()
