# SPDX-License-Identifier: MIT
import hashlib, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend import overlay121 as ov


def _entry(root, name, data, kind="weights"):
    p = Path(root) / name; p.write_bytes(data)
    return {"kind": kind, "path": name,
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data)}


class TestOverlay121(unittest.TestCase):
    def test_absent_default_and_no_mcp_writes(self):
        c = ov.OverlayControl()
        st = c.admin_status()
        self.assertEqual(st["state"], "absent")
        self.assertEqual(ov.status()["mcp_write_tools"], [])
        self.assertTrue(all(not t["write"]
                            for t in ov.mcp_tools()))

    def test_manifest_validation(self):
        with self.assertRaises(ValueError):
            ov.declare_manifest([{"kind": "bogus",
                                  "path": "x", "sha256": None}])
        with self.assertRaises(ValueError):
            ov.declare_manifest([{"kind": "weights",
                                  "path": "x",
                                  "sha256": "short"}])
        m = ov.declare_manifest([{"kind": "weights",
                                  "path": "w.bin",
                                  "sha256": None}])
        self.assertFalse(m["mountable"])

    def test_verify_mount_and_tamper_reject(self):
        with tempfile.TemporaryDirectory() as td:
            e = _entry(td, "w.bin", b"weights")
            c = ov.OverlayControl()
            c.declare([e])
            r = c.verify(td)
            self.assertEqual(c.verified["state"], "mounted")
            Path(td, "w.bin").write_bytes(b"tampered")
            c.verify(td)
            self.assertEqual(c.verified["state"], "rejected")

    def test_mount_requires_flagstaff_and_verified(self):
        with tempfile.TemporaryDirectory() as td:
            e = _entry(td, "w.bin", b"weights")
            c = ov.OverlayControl(); c.declare([e])
            votes = {v: True for v in ov.MOUNT_VOTES}
            votes["operator_present"] = False
            self.assertEqual(c.mount(votes, td)["state"],
                             "mount_refused")
            votes["operator_present"] = True
            self.assertEqual(c.mount(votes, td)["state"],
                             "mounted")

    def test_portal_registration_needs_loader(self):
        class H:
            def __init__(self): self.reg = {}
            def register_backend(self, k, fn): self.reg[k] = fn
        with tempfile.TemporaryDirectory() as td:
            e = _entry(td, "w.bin", b"weights")
            c = ov.OverlayControl(); c.declare([e]); c.verify(td)
            h = H()
            self.assertEqual(c.register_with_portal(h),
                             "mounted_unloaded")
            self.assertEqual(
                c.register_with_portal(h, loader=lambda x: x),
                "track_a_registered")
            self.assertIn("gemma", h.reg)
        c2 = ov.OverlayControl()
        self.assertEqual(c2.register_with_portal(H(),
                                                 loader=lambda x: x),
                         "absent")


if __name__ == "__main__":
    unittest.main()
