# SPDX-License-Identifier: MIT
import unittest

from goldend import desktop_ui116 as d


class DesktopUi116Test(unittest.TestCase):
    def test_parity_and_zero_cdn(self):
        m = d.MEASURED
        self.assertEqual((m["pages"], m["external_assets"],
                          m["mit_pages"]), (15, 0, 15))
        self.assertEqual(m["server_routes"], m["ui_api_refs"])
        self.assertEqual(m["server_not_ui"], [])
        self.assertEqual(m["ui_not_server"], [])

    def test_status_flags_registry(self):
        s = d.desktop_ui116_status()
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertEqual(s["bind"], "127.0.0.1")
        self.assertEqual(s["ecosystem_modules"], 78)
        self.assertEqual(s["registry"]["pin_live"], 22)
        self.assertTrue(s["verdict"]["ui_cache_thread_safe"])
        self.assertFalse(s["verdict"]["resident_8765"])
        self.assertEqual(d.inference()["receipt"]["prev"], "0" * 16)


if __name__ == "__main__":
    unittest.main()
