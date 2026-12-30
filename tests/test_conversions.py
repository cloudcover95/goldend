# SPDX-License-Identifier: MIT
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend.conversions import (check_mesh, convert_mesh, convert_data,
    mesh_roundtrip_report, classify_path, inventory, conversions_status,
    emit_glb, parse_glb)

MESH = {"name": "t", "vertices": [[0,0,0],[1,0,0],[1,1,0],[0,1,1],[0.5,0.5,2]],
        "faces": [[0,1,2,3],[0,1,4],[1,2,4]]}

class TestConversions(unittest.TestCase):
    def test_mesh_roundtrips_exact(self):
        r = mesh_roundtrip_report(MESH)
        for fmt in ("obj","stl","ply"):
            self.assertTrue(r[fmt]["exact"], fmt)
            self.assertEqual(r[fmt]["max_vertex_dev"], 0.0, fmt)
        for fmt in ("gltf","glb","stl_binary"):  # float32: measured, not exact-claimed
            self.assertFalse(r[fmt]["exact"], fmt)
            self.assertLess(r[fmt]["max_vertex_dev"], 1e-6, fmt)
        self.assertTrue(r["bpy_compile_ok"])
        self.assertFalse(r["glb_render_claim"])

    def test_convert_chain_obj_glb_obj(self):
        from goldend.conversions import emit_obj, parse_obj
        back = parse_obj(convert_mesh(emit_glb(MESH), "glb", "obj"))
        self.assertEqual(back["vertices"], check_mesh(MESH)["vertices"])
        self.assertEqual(len(back["faces"]), 4)  # quad triangulated

    def test_glb_magic_and_reject(self):
        self.assertEqual(emit_glb(MESH)[:4], b"glTF")
        with self.assertRaises(ValueError): parse_glb(b"nope" * 8)

    def test_rejected_not_repaired(self):
        with self.assertRaises(ValueError):
            check_mesh({"vertices": [[0,0,float("nan")]], "faces": [[0,0,0]]})
        with self.assertRaises(ValueError):
            check_mesh({"vertices": [[0,0,0]], "faces": [[0,1,2]]})
        with self.assertRaises(ValueError):
            convert_mesh("x", "obj", "step")
        with self.assertRaises(ValueError):
            classify_path("01_Legal/x.py")

    def test_data_routes(self):
        self.assertEqual(convert_data('[{"a":1}]', "json", "jsonl"),
                         '{"a": 1}\n')
        self.assertIn('"a": 1', convert_data('{"a":1}', "json", "toml")
                      .replace("a = 1", '"a": 1'))
        self.assertEqual(convert_data("a = 1\n", "toml", "jsonl"),
                         '{"a": 1}\n')
        csv_out = convert_data('[{"a":1,"b":2}]', "json", "csv")
        self.assertEqual(convert_data(csv_out, "csv", "jsonl"),
                         '{"a": "1", "b": "2"}\n')
        with self.assertRaises(ValueError):
            convert_data("x", "yaml", "json")

    def test_classify_and_inventory(self):
        self.assertEqual(classify_path("kernel/ui/desktop_server.py")["tier"],
                         "production")
        self.assertEqual(classify_path("scripts/advance_x_seal.py")["tier"],
                         "seal_sprawl_passive")
        self.assertEqual(classify_path("cad/deck_shell.scad")["kind"], "cad")
        root = Path(__file__).resolve().parents[2] / "repos" / "JuniorHome"
        if root.is_dir():
            inv = inventory(root)
            self.assertGreater(inv["files_total"], 3000)
            self.assertGreater(inv["production_files"], 1000)
            self.assertEqual(inv["production_unrouted"], [])
            self.assertGreater(inv["import_edges"], 100)
            self.assertIn("cad/deck_shell.scad", inv["cad_files"])
            self.assertFalse(inv["reference_video"]["read"])

    def test_status(self):
        s = conversions_status()
        self.assertEqual(s["receipt"]["votes_passed"], 6)
        self.assertFalse(any(v for k, v in s["flags"].items()
                             if k != "svd_removed"))
        self.assertFalse(s["blender"]["glb_render_claim"])

if __name__ == "__main__":
    unittest.main()
