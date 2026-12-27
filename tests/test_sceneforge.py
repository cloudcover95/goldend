# SPDX-License-Identifier: MIT
"""Generative FrameForge scenes: GIS import, StoneField filter parity,
JuniorDrive scaling, headless Blender/OBJ mesh parity. Not core game."""
import json, math, unittest
from goldend import sceneforge as sf
from goldend.core import FLAGS

class SceneForge(unittest.TestCase):
    def test_gis_import_geojson_forms(self):
        g = sf.import_gis_geojson(sf.sample_gis())
        self.assertEqual((g["features"], len(g["vertices"])), (96, 96))
        self.assertFalse(g["fetch"])
        line = {"type": "Feature", "geometry": {"type": "LineString",
                "coordinates": [[-86.6, 39.1, 210], [-86.5, 39.2, 230]]},
                "properties": {"name": "trail"}}
        g2 = sf.import_gis_geojson(json.dumps(
            {"type": "FeatureCollection", "features": [line]}))
        self.assertEqual([v["elevation_m"] for v in g2["vertices"]], [210, 230])
        with self.assertRaises(ValueError):
            sf.import_gis_geojson({"type": "FeatureCollection", "features": [
                {"type": "Feature", "geometry": {"type": "Point",
                 "coordinates": [999, 0]}, "properties": {}}]})
        with self.assertRaises(PermissionError):
            sf.load_gis_file("x/01_Legal/gis.geojson")

    def test_stonefield_filter_parity_exact(self):
        s = sf.build_scene(sf.sample_gis())
        self.assertTrue(s["accepted"], s["legal"])
        self.assertEqual(s["stonefield"]["covered_cells"], 96)
        self.assertEqual(s["stonefield"]["coverage"], 1.0)
        self.assertTrue(s["filter"]["parity_exact"])
        self.assertEqual(s["filter"]["core_i2s_hex"],
                         s["filter"]["drive_i2s_hex"])
        self.assertEqual(len(s["filter"]["core_i2s_hex"]), 48)  # 96 trits = 24B

    def test_drive_scaling_lod(self):
        cells = sf.stonefield_sample(sf.import_gis_geojson(
            sf.sample_gis()))["cells"]
        expect = {-1: ((6, 4), 24, 30), 0: ((12, 8), 96, 154),
                  1: ((24, 16), 384, 690)}
        for lod, (grid, verts, faces) in expect.items():
            sc = sf.drive_scaling(cells, lod, "C")
            self.assertEqual((tuple(sc["grid"]), sc["mesh_vertices"],
                              sc["mesh_faces"]), (grid, verts, faces))
            self.assertEqual((sc["q_threshold"], sc["z_safe"]), (0.85, 2.5))
        with self.assertRaises(ValueError):
            sf.drive_scaling(cells, 2)

    def test_mesh_parity_obj_bpy(self):
        s = sf.build_scene(sf.sample_gis(), lod_trit=1)
        p = s["mesh_parity"]
        self.assertTrue(p["parity_exact"] and p["obj_vertices_exact"]
                        and p["obj_faces_exact"] and p["bpy_vertices_exact"]
                        and p["bpy_faces_exact"] and p["bpy_compile_ok"])
        self.assertFalse(p["glb_claim"])
        # deterministic: same GIS -> same mesh hash + receipt pack
        s2 = sf.build_scene(sf.sample_gis(), lod_trit=1)
        self.assertEqual(s["mesh"]["mesh_sha256"], s2["mesh"]["mesh_sha256"])
        self.assertEqual(s["i2s_hex"], s2["i2s_hex"])

    def test_generate_scene_legal_gate(self):
        ok = sf.generate_scene(lambda ctx: [0.1 * math.sin(i) for i in range(96)],
                               sf.sample_gis())
        self.assertTrue(ok["filter_parity"]); self.assertIsNotNone(ok["mesh"])
        wild = sf.generate_scene(lambda ctx: [(-1) ** i * 100 for i in range(96)],
                                 sf.sample_gis(), step_m=500.0)
        self.assertFalse(wild["accepted"]); self.assertIsNone(wild["mesh"])

    def test_bundle_and_inference(self):
        b = sf.scene_bundle(sf.sample_gis())
        self.assertEqual(sorted(b["files"]),
                         ["README.txt", "frameforge_scene.py", "scene.json",
                          "scene.obj"])
        self.assertIn("Not the core game", b["files"]["README.txt"])
        self.assertTrue(all(v is False for k, v in b["flags"].items()
                            if k != "svd_removed"))
        inf = sf.inference()
        self.assertTrue(inf["accepted"] and inf["filter_parity"]
                        and inf["mesh_parity"])
        self.assertFalse(inf["core_game"])
        self.assertEqual((inf["mesh_vertices"], inf["mesh_faces"]), (96, 154))

    def test_bundle_agi_generator(self):
        b = sf.scene_bundle(sf.sample_gis(), generator="agi", lod_trit=1)
        self.assertEqual(b["model"]["source"], "junioragi-composition-local")
        self.assertEqual(b["scene"]["scaling"]["mesh_vertices"], 384)
        self.assertIn("junioragi-composition-local", b["files"]["scene.json"])
        self.assertIn("mesh_sha256", b["files"]["scene.obj"])
        with self.assertRaises(ValueError):
            sf.scene_bundle(sf.sample_gis(), step_m=500.0,
                            generator=lambda ctx: [(-1) ** i for i in range(96)])

if __name__ == "__main__":
    unittest.main()

class AgiInjection(unittest.TestCase):
    def test_default_junioragi_injection(self):
        out = sf.inject_agi_model(sf.sample_gis())
        self.assertTrue(out["accepted"], out["legal"])
        self.assertEqual(out["model"]["source"], "junioragi-composition-local")
        self.assertFalse(out["model"]["model_pull"])
        self.assertEqual(out["model"]["trained_in_house"]["params"], 426624)
        self.assertFalse(out["model"]["trained_in_house"]["is_4b"])
        self.assertEqual(len(out["model"]["agi"]["stage_closes"]), 5)
        again = sf.inject_agi_model(sf.sample_gis())
        self.assertEqual(out["i2s_hex"], again["i2s_hex"])  # deterministic

    def test_injected_callable_model_agnostic(self):
        out = sf.inject_agi_model(sf.sample_gis(),
                                  generator=lambda ctx: [0.0] * 96)
        self.assertTrue(out["accepted"])
        self.assertEqual(out["model"]["source"], "injected-local-callable")
        bad = sf.inject_agi_model(sf.sample_gis(), step_m=500.0,
                                  generator=lambda ctx: [(-1) ** i for i in range(96)])
        self.assertFalse(bad["accepted"]); self.assertIsNone(bad["mesh"])
