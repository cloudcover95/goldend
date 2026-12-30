import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from goldend.juniorosai_base120 import BASES, PORTS, disposition

class TestJuniorosaiBase120(unittest.TestCase):
    def test_six_names_disposed(self):
        self.assertEqual(len(BASES), 6)
        self.assertEqual(disposition("juniorstonefield")[0], "component")
        self.assertEqual(disposition("osai")[0], "base_core")

    def test_ports_discipline(self):
        self.assertEqual(PORTS["F16"], "comparison_only")
        self.assertEqual(PORTS["F64"], "audit_reference_only")
        self.assertEqual(PORTS["dim"], 64)

if __name__ == "__main__":
    unittest.main()
