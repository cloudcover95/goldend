# SPDX-License-Identifier: MIT
import unittest
from goldend.drive_deploy115 import reconcile, inference

LOCAL = [
    {"pack": 113, "file": "113-milestone-hold.zip", "bytes": 100,
     "md5": "a" * 32, "sha256": "1" * 64},
    {"pack": 114, "file": "114-milestone-hold.zip", "bytes": 200,
     "md5": "b" * 32, "sha256": "2" * 64},
]
DRIVE = [
    {"name": "113-milestone-hold.zip", "size": "100",
     "md5Checksum": "a" * 32, "id": "x", "webViewLink": "u"},
    {"name": "114-milestone-hold.zip", "size": "200",
     "md5Checksum": "b" * 32, "id": "y", "webViewLink": "v"},
]
CHAT = [{"pack": 113, "channel": "chat", "confirmed_by": "Cloud"}]


class DriveDeploy115(unittest.TestCase):
    def test_verified_but_unconfirmed_blocks_next(self):
        r = reconcile(LOCAL, DRIVE, CHAT, [{"pack": 114}])
        self.assertEqual(r["verified_in_drive"], 2)
        self.assertEqual(r["highest_state"], "verified_in_drive")
        self.assertFalse(r["highest_chat_confirmed"])
        self.assertTrue(r["next_pack_blocked"])
        self.assertIsNone(r["upload_next"])

    def test_missing_highest_is_upload_next(self):
        r = reconcile(LOCAL, DRIVE[:1], CHAT, [])
        self.assertEqual(r["missing_in_drive"], [114])
        self.assertEqual(r["upload_next"]["file"],
                         "114-milestone-hold.zip")

    def test_mismatch_is_conflict_never_overwrite(self):
        bad = [dict(DRIVE[0]), dict(DRIVE[1], md5Checksum="c" * 32)]
        r = reconcile(LOCAL, bad, CHAT, [{"pack": 114}])
        self.assertEqual(r["conflicts"][0]["state"], "md5_mismatch")
        self.assertEqual(r["ledger_unverified"], [114])
        self.assertIsNone(r["upload_next"])

    def test_inference_flags(self):
        r = inference(LOCAL, DRIVE, CHAT)
        self.assertEqual(r["protocol"], "goldend-osai-omega/1")
        for k in ("mint", "socket", "fetch", "model_pull",
                  "ue5_launch", "ml_kem"):
            self.assertFalse(r["flags"][k], k)
        self.assertTrue(r["flags"]["svd_removed"])
        self.assertFalse(r["watts_measured"])


if __name__ == "__main__":
    unittest.main()
