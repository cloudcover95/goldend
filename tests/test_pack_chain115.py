# SPDX-License-Identifier: MIT
import unittest
from goldend.pack_chain115 import verify_chain, blob_ref_plan, immutable_carryover, inference


def man(close, prev, files):
    return {"protocol": "goldend-osai-omega/1", "rate": 0.05, "flags": {},
            "seal": {"close": close[:16], "prev_close": prev[:16] if prev else "",
                     "close_256": close, "prev_close_256": prev},
            "files": [{"path": p, "sha256": s, "bytes": b} for p, s, b in files]}


A = "a" * 64
B = "b" * 64
M1 = man(A, "", [("x.py", "1" * 64, 100), ("dist/suite.tar.gz", "2" * 64, 900)])
M2 = man(B, A, [("x.py", "1" * 64, 100), ("dist/suite.tar.gz", "2" * 64, 900),
                ("y.py", "3" * 64, 50)])


class PackChain115(unittest.TestCase):
    def test_chain_full256(self):
        self.assertTrue(verify_chain([M1, M2])["ok"])
        bad = man(B, "c" * 64, M2["files"] and [("x.py", "1" * 64, 100)])
        self.assertFalse(verify_chain([M1, bad])["ok"])

    def test_blob_ref_plan(self):
        p = blob_ref_plan(M1, M2)
        self.assertEqual(p["blob_ref_files"], 2)
        self.assertEqual(p["blob_ref_raw_bytes"], 1000)
        self.assertEqual(p["payload_raw_bytes"], 50)
        self.assertTrue(p["self_contained_default"])
        self.assertEqual(p["blob_refs"][0]["prev_close_256"], A)
        self.assertEqual(p["nested_archive_raw_bytes"], 900)

    def test_carryover_and_inference(self):
        self.assertEqual(immutable_carryover([M1, M2])["files"], 2)
        r = inference([M1, M2])
        self.assertEqual(r["protocol"], "goldend-osai-omega/1")
        for k in ("mint", "socket", "fetch", "model_pull", "ue5_launch", "ml_kem"):
            self.assertFalse(r["flags"][k], k)
        self.assertTrue(r["flags"]["svd_removed"])
        self.assertFalse(r["watts_measured"])


if __name__ == "__main__":
    unittest.main()
