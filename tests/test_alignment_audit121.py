# SPDX-License-Identifier: MIT
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend import alignment_audit121 as aa


class TestAlignmentAudit121(unittest.TestCase):
    def test_live_tree_aligned(self):
        r = aa.run_audit()
        bad = [c for c in r["checks"] if not c["ok"]]
        self.assertEqual(bad, [], r)
        self.assertTrue(r["aligned"])

    def test_suite_check_with_mirror(self):
        mirror = (Path(__file__).resolve().parents[2]
                  / "juniorhome_ui_pair" / "ui" / "modern_pair")
        if mirror.is_dir():
            r = aa.run_audit(ui_mirror=mirror)
            suite = [c for c in r["checks"]
                     if c["check"] == "suite"]
            self.assertTrue(suite and suite[0]["ok"], r)

    def test_status(self):
        s = aa.status()
        self.assertEqual(s["ecosystem_modules"], 133)
        self.assertIn("ropes", s["checks"])


if __name__ == "__main__":
    unittest.main()
