import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from goldend.name_audit120 import CLASSES, name_audit120_status

class TestNameAudit120(unittest.TestCase):
    def test_four_classes(self):
        self.assertEqual(len(CLASSES), 4)
        self.assertEqual(name_audit120_status()["classes"]["C_external_labels"], 4)

    def test_open_items_named(self):
        self.assertEqual(len(name_audit120_status()["open_items"]), 4)

if __name__ == "__main__":
    unittest.main()
