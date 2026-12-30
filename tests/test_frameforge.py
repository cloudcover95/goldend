# SPDX-License-Identifier: MIT
import importlib.util, json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend.frameforge import (BLASTZONES, PLATFORMS, Floor, arena,
    blender_script, dash_speed, emit_obj, fighter_step, hitstop_frames,
    in_bounds, inference, knockback, ko_edge, legal_check, solve_arc, sweep)
from goldend.core import verify_row

REPOS = Path.home() / "workspace/juniorcloud/repos"

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m
    spec.loader.exec_module(m)
    return m

class FrameForge(unittest.TestCase):
    def test_arena_legal(self):
        self.assertTrue(legal_check()["legal"])
        self.assertEqual(BLASTZONES, {"left": -232.0, "right": 232.0,
                                      "top": 212.0, "bottom": -128.0})
        self.assertTrue(in_bounds(0, 0)); self.assertFalse(in_bounds(232, 0))
        self.assertEqual(ko_edge(-300, 0), "left")
        self.assertEqual(ko_edge(0, -200), "bottom")
        self.assertIsNone(ko_edge(0, 0))

    def test_parity_legal_profile_json(self):
        p = REPOS / "FrameForge/data/stages/_legal_profile.json"
        if not p.exists(): self.skipTest("FrameForge absent")
        ref = json.loads(p.read_text())
        self.assertEqual({k: float(v) for k, v in ref["blastzones"].items()},
                         BLASTZONES)
        for rp, gp in zip(ref["platforms"], PLATFORMS):
            for k in ("id", "x", "y", "w", "h", "solid"):
                self.assertEqual(float(rp[k]) if k in "xywh" else rp[k],
                                 gp[k], (rp["id"], k))
        for stage in ("hearth", "alpine", "bloomreach", "emberfall"):
            s = json.loads((REPOS / f"FrameForge/data/stages/{stage}.json")
                           .read_text())
            self.assertEqual(s["platforms"], ref["platforms"], stage)

    def test_nonrigid_soft_floor(self):
        soft = Floor(PLATFORMS[1]); rigid = Floor(PLATFORMS[0])
        self.assertFalse(soft.rigid); self.assertTrue(rigid.rigid)
        self.assertTrue(soft.lands(-54, 30, 28, -1.0))       # falling onto
        self.assertFalse(soft.lands(-54, 26, 30, 1.0))       # rising through
        self.assertFalse(soft.lands(-54, 30, 28, -1.0, down_trit=-1))  # drop
        self.assertFalse(soft.lands(0, 30, 28, -1.0))        # off span
        for _ in range(600): soft.step(load=113.0)
        self.assertAlmostEqual(soft.deflection, 1.0, places=3)  # sag, recovers
        for _ in range(600): soft.step(load=0.0)
        self.assertAlmostEqual(soft.deflection, 0.0, places=3)
        self.assertEqual(rigid.step(load=999.0), 0.0)

    def test_physics_parity_engine2d(self):
        eng = REPOS / "FrameForge2D/engine"
        if not eng.exists(): self.skipTest("FrameForge2D absent")
        ja = load("jump_arc_2d", eng / "jump_arc_2d.py")
        ref = ja.solve_arc(96.0, 24.0); mine = solve_arc(96.0, 24.0)
        self.assertEqual(mine["gravity"], ref.gravity)
        self.assertEqual(mine["velocity"], ref.velocity)
        dc = load("dash_curve_2d", eng / "dash_curve_2d.py").DashCurve(10, 4, 0.8)
        for f in (0, 1, 7, 30):
            self.assertEqual(dash_speed(10, 4, 0.8, f), dc.speed_at(f))
        hs = load("hitstop_2d", eng / "hitstop_2d.py")
        for d in (0, 5, 12.5, 100):
            self.assertEqual(hitstop_frames(d), hs.hitstop_frames(d))
        kb = load("knockback_decay_2d", eng / "knockback_decay_2d.py")
        self.assertEqual(knockback(10, 3), kb.simulate(10, 3))
        self.assertEqual(knockback(10, 0, wall_x=30), kb.simulate(10, 0, wall_x=30))
        sw = load("swept_aabb_2d", eng / "swept_aabb_2d.py")
        for args in (((0,0,1,1),(3,0,1,1),(4,0)), ((0,5,1,1),(0,0,1,1),(0,-8)),
                     ((0,0,1,1),(3,5,1,1),(4,0))):
            self.assertEqual(sweep(*args), sw.sweep(*args))

    def test_fighter_step_and_ko(self):
        s = {"x": 0.0, "y": 40.0, "vx": 0.0, "vy": 0.0, "grounded": False,
             "jumps_left": 2, "tick": 0}
        floors = [Floor(p) for p in PLATFORMS]
        for _ in range(300): s = fighter_step(s, floors=floors)
        self.assertTrue(s["grounded"]); self.assertEqual(s["floor"], "main")
        self.assertAlmostEqual(s["y"], 4.5)  # main top y0+h9/2
        s2 = fighter_step({**s, "x": 231.9, "grounded": False}, move_trit=1)
        self.assertEqual(s2["ko"], "right")
        with self.assertRaises(ValueError):
            fighter_step(s, move_trit=2)

    def test_blender_and_obj_generation(self):
        script = blender_script("hearth")
        compile(script, "frameforge_arena.py", "exec")  # syntax valid, no bpy run
        for token in ("Ff_main_rigid", "Ff_plat_l_soft_nonrigid",
                      "Ff_blastzones", "Ff_Forge", "export_scene.gltf"):
            self.assertIn(token, script)
        self.assertEqual(script, blender_script("hearth"))  # deterministic
        obj = emit_obj()
        self.assertEqual(obj.count("\nv "), 32)  # 4 boxes x 8 verts
        self.assertEqual(obj.count("\nf "), 24)
        self.assertEqual(obj, emit_obj())

    def test_inference_receipt(self):
        r = inference()
        self.assertTrue(r["legal"]["legal"])
        self.assertIsNotNone(r["landed_tick"])
        self.assertIsNone(r["final"]["ko"])
        self.assertTrue(verify_row(r["receipt"]))
        self.assertEqual(r["receipt"]["votes_passed"], 6)
        self.assertFalse(any(v for k, v in r["receipt"]["flags"].items()
                             if k != "svd_removed"))
        self.assertEqual(r, inference())  # deterministic

if __name__ == "__main__":
    unittest.main()

class GeneratorInterface(unittest.TestCase):
    def test_any_local_generator_plugs_in(self):
        from goldend.frameforge import generate_arena, quantize_generator_output
        # float generator (any local model), trit generator, constant generator
        r1 = generate_arena(lambda ctx: [0.9, -0.8, 0.1, 0.0, 2.0, -2.0, 0.5, -0.5])
        r2 = generate_arena(lambda ctx: [1, 0, -1, 0, 1, 1, -1, -1])
        r3 = generate_arena(lambda ctx: [0.0] * 8)
        for r in (r1, r2, r3):
            self.assertTrue(r["accepted"], r["legal"])
            self.assertFalse(r["schema"]["model_pull"])
            self.assertFalse(r["schema"]["vendor_lock"])
            self.assertEqual(len(r["trits"]), 8)
            self.assertTrue(verify_row(r["receipt"]))
        self.assertEqual(r3["arena"]["platforms"][1]["x"], -54.0)  # zero = stock
        self.assertEqual(quantize_generator_output([5.0])["trits"],
                         [1] + [0] * 7)
        with self.assertRaises(ValueError):
            generate_arena("not-callable")
        with self.assertRaises(ValueError):
            generate_arena(lambda ctx: [])

    def test_nonfinite_generator_rejected_not_repaired(self):
        # NaN/inf used to quantize to all-zero trits and be accepted.
        from goldend.frameforge import generate_arena, quantize_generator_output
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                quantize_generator_output([bad] * 8)
            with self.assertRaises(ValueError):
                generate_arena(lambda ctx, b=bad: [b] * 8)
            with self.assertRaises(ValueError):  # one bad value poisons all
                quantize_generator_output([1.0, 0.0, bad])

    def test_soft_floor_load_is_contact_only(self):
        # Sharing plat_l's column from below (even past the bottom
        # blastzone) must not deflect the non-rigid floor.
        floors = [Floor(p) for p in PLATFORMS]
        s = {"x": -54.0, "y": -50.0, "vx": 0.0, "vy": 0.0,
             "grounded": False, "jumps_left": 2, "tick": 0}
        for _ in range(120):
            s = fighter_step(s, floors=floors)
        self.assertEqual(s["ko"], "bottom")
        self.assertAlmostEqual(floors[1].deflection, 0.0, places=9)
        # Grounded contact still sags to the roster target and recovers
        # after jumping off.
        floors = [Floor(p) for p in PLATFORMS]
        s = {"x": -54.0, "y": 60.0, "vx": 0.0, "vy": 0.0,
             "grounded": False, "jumps_left": 2, "tick": 0}
        for _ in range(120):
            s = fighter_step(s, floors=floors)
        self.assertTrue(s["grounded"]); self.assertEqual(s["floor"], "plat_l")
        self.assertAlmostEqual(floors[1].deflection, 1.0, delta=0.02)  # spring settling
        s = fighter_step(s, jump_trit=1, floors=floors)
        for _ in range(600):
            s = fighter_step(s, move_trit=1, floors=floors)
            if s["ko"]:
                break
        self.assertAlmostEqual(floors[1].deflection, 0.0, places=2)

class RosterBoundsBundle(unittest.TestCase):
    def test_roster_parity_and_bounds(self):
        from goldend.frameforge import FIGHTERS, bounds_audit
        self.assertEqual(sorted(FIGHTERS), ["forge", "quill", "relay", "vesper"])
        for fid, at in FIGHTERS.items():
            p = REPOS / f"FrameForge/data/fighters/{fid}.json"
            if p.exists():
                ref = json.loads(p.read_text())["attributes"]
                for k, v in at.items():
                    self.assertEqual(ref[k], v, (fid, k))
        r = bounds_audit(); self.assertTrue(r["ok"], r["failures"])
        self.assertTrue(r["legal"])
        bad = bounds_audit({"x": {**FIGHTERS["forge"], "weight": 999}})
        self.assertFalse(bad["ok"])

    def test_apex_and_recovery_margin(self):
        from goldend.frameforge import FIGHTERS, jump_apex, recovery_margin
        for fid, at in FIGHTERS.items():
            apex, frames, closed = jump_apex(at)
            self.assertGreater(apex, 0); self.assertGreater(frames, 0)
            self.assertLess(abs(apex - closed), at["jump_v"], fid)  # discrete<1 tick
            self.assertGreater(recovery_margin(at), 0, fid)  # jumps cannot top-KO

    def test_camera_frame_bounds(self):
        from goldend.frameforge import camera_frame, BLASTZONES
        c = camera_frame([(-200, 0), (200, 100)])
        self.assertTrue(c["all_visible"])
        self.assertGreaterEqual(c["x"], BLASTZONES["left"])
        self.assertLessEqual(c["x"] + c["view_w"], BLASTZONES["right"] + 1e-9)
        c2 = camera_frame([(0, 0)])
        self.assertTrue(c2["all_visible"])
        with self.assertRaises(ValueError):
            camera_frame([])

    def test_generation_bundle_adroit(self):
        from goldend.frameforge import generation_bundle
        b = generation_bundle("emberfall", ("vesper", "relay"))
        self.assertEqual(sorted(b["files"]),
                         ["README.txt", "arena.json", "arena.obj",
                          "frameforge_arena.py"])
        compile(b["files"]["frameforge_arena.py"], "a.py", "exec")
        self.assertIn("Ff_Vesper", b["files"]["frameforge_arena.py"])
        self.assertTrue(b["audit"]["ok"]); self.assertEqual(b["bind"], "127.0.0.1")
        self.assertFalse(any(v for k, v in b["flags"].items()
                             if k != "svd_removed"))
        self.assertTrue(verify_row(b["receipt"]))
        self.assertEqual(b["sha256"], generation_bundle(
            "emberfall", ("vesper", "relay"))["sha256"])  # deterministic
        with self.assertRaises(ValueError):
            generation_bundle(fighters=("nobody",))

class MovesetBoundsBundle(unittest.TestCase):
    def test_moveset_parity_json(self):
        from goldend.frameforge import MOVESETS
        self.assertEqual(sorted(MOVESETS), ["forge", "quill", "relay", "vesper"])
        for fid, moves in MOVESETS.items():
            self.assertEqual(len(moves), 7, fid)
            self.assertTrue(moves[-1]["id"].startswith("ult_"), fid)
            self.assertTrue(4.1 <= moves[-1]["max_launch"] <= 5.2, fid)
            p = REPOS / f"FrameForge/data/movesets/{fid}.json"
            if p.exists():
                ref = json.loads(p.read_text())
                self.assertEqual(ref["fighter_id"], fid)
                self.assertEqual([dict(m) for m in moves], ref["moves"], fid)

    def test_kb_kill_percent_parity(self):
        from goldend.frameforge import kb_value, kill_percent, move, sakurai_angle
        # math_kb sample in tests_inline: knockback(80,12,75,90,30)=126.84
        mv = {"id": "x", "dmg": 12, "kbg": 90, "bkb": 30, "ang": 361}
        self.assertAlmostEqual(kb_value(68, mv, 75), 126.84, delta=0.05)
        self.assertEqual(sakurai_angle(10, 361), 0.0)
        self.assertEqual(sakurai_angle(100, 361), 44.0)
        self.assertEqual(sakurai_angle(100, 40), 40.0)
        smash = move("forge", "smash")
        self.assertEqual(kill_percent(smash, "vesper"), 48.5)   # w75
        self.assertEqual(kill_percent(smash, "forge"), 62.0)    # w113 heavier
        self.assertEqual(kill_percent(move("forge", "ult_core_collapse"),
                                      "vesper"), 21.0)
        self.assertIsNone(kill_percent(move("forge", "jab"), "forge"))

    def test_arena_launch_ko_bounds(self):
        from goldend.frameforge import arena_ko_percent, launch_ko, move
        smash = move("forge", "smash")
        r = launch_ko(smash, "vesper", 100)
        self.assertEqual((r["outcome"], r["frame"]), ("bottom", 62))
        self.assertAlmostEqual(r["kb"], 223.34, delta=0.01)
        self.assertEqual(launch_ko(smash, "vesper", 0)["outcome"],
                         "landed:main")
        # heavier forge: higher kb kill% but lower arena KO% (gravity
        # 0.13 vs vesper 0.23 -> longer airborne past ledge, bottom KO)
        self.assertEqual(arena_ko_percent(smash, "vesper")["percent"], 90)
        self.assertEqual(arena_ko_percent(smash, "forge")["percent"], 80)
        self.assertEqual(arena_ko_percent(
            move("forge", "ult_core_collapse"), "vesper")["percent"], 53)
        self.assertIsNone(arena_ko_percent(move("forge", "jab"), "vesper"))

    def test_soft_sag_roster_and_spawn_bounds(self):
        from goldend.frameforge import soft_floor_sag, spawn_bounds
        expect = {"vesper": 0.6637, "quill": 0.7699,
                  "relay": 0.8850, "forge": 1.0}
        for fid, sag in expect.items():
            r = soft_floor_sag(fid)
            self.assertAlmostEqual(r["sag"], sag, places=3, msg=fid)
            self.assertAlmostEqual(r["recovered"], 0.0, places=3, msg=fid)
            self.assertEqual(r["rigid_deflection"], 0.0, fid)
        b = spawn_bounds()
        self.assertTrue(all(s["in_bounds"] for s in b["spawns"] + b["ledges"]))
        self.assertEqual(b["ledge_to_side_blast"], 148.0)
        self.assertEqual(b["spawns"][0]["to_bottom"], 140.0)

    def test_write_bundle_to_disk_adroit(self):
        import tempfile
        from goldend.frameforge import write_generation_bundle
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "bundle"
            r = write_generation_bundle(out, "alpine", ("forge", "vesper"))
            self.assertEqual(r["files"], ["README.txt", "arena.json",
                "arena.obj", "bounds_report.json", "frameforge_arena.py",
                "movesets.json"])
            for name in r["files"]:
                self.assertTrue((out / name).exists(), name)
            compile((out / "frameforge_arena.py").read_text(), "a.py", "exec")
            rep = json.loads((out / "bounds_report.json").read_text())
            self.assertTrue(rep["legal"]["legal"]); self.assertTrue(rep["audit"]["ok"])
            self.assertFalse(any(v for k, v in r["flags"].items()
                                 if k != "svd_removed"))
            self.assertEqual(r["bind"], "127.0.0.1")
            self.assertTrue(verify_row(r["receipt"]))
            with self.assertRaises(FileExistsError):  # no silent clobber
                write_generation_bundle(out, "alpine", ("forge", "vesper"))
            r2 = write_generation_bundle(out, "alpine", ("forge", "vesper"),
                                         overwrite=True)
            self.assertEqual(r["sha256"], r2["sha256"])  # deterministic
