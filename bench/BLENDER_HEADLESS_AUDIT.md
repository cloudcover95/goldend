# Blender Headless / Open-Source Plugin Audit — JuniorHome × JuniorCloud

Date: 2026-12-26 (EST). Host: x86_64 Linux VM, Python 3.12.3, **no Blender binary**
(`shutil.which("blender") = None`). No commits. Pack56 verified sent
close `45ba480eef97c85f`; this slice ships as pack57.

## Verdict

Strong staged/headless architecture, unproven render. The design correctly
splits a **stdlib host (no bpy)** that stages jobs anywhere from a **bpy worker**
that only runs inside a real Blender 4.2+ (`blender --background --python
headless_worker.py -- job.json`), with a stdlib OBJ fallback needing no Blender
at all. That is the right shape for the local full stack (45W, loopback,
no fetch, `ue5_launch=false`). What is missing is proof: no GLB, render, or
watts measurement exists on any target hardware yet, and the desktop panel
previously showed only a one-line Blender stub. Fixed this slice:
`GET /api/blender/status` + desktop `eng-blender` panel (dynamic sibling-repo
inventory, present/missing labelled, zero CDN, offline-labelled fallback).

## Inventory (108 files mention blender/bpy across repos+bench+goldend)

| Piece | Repo / plane / pin | Form | Headless |
|---|---|---|---|
| `juniorcloud_omega` v0.2.0 | JuniorHome, cad, pin:live | Real add-on: panel + import/export operators, `blender_manifest.toml`, MIT, Blender ≥4.2 | Operators callable `--background`; panel GUI-only. OBJ in/out `~/.juniorhome/omega`, scale clamp 0.35–1.0 |
| `ports/blender_omega.py` | JuniorHome | Stdlib OBJ writer + gaia handshake, bpy optional probe | Yes, no Blender needed |
| `frameforge_emit` v0.4.2 | FrameForge, media, gated slot 23 | Add-on **shell**: `register()/unregister()` no-ops | Real path is scripts below, not the add-on |
| `headless_emit.py` | FrameForge | bpy script, 4 fighter spheres → GLB | Yes `--background`; exits 2 if bpy missing |
| `jc_blender.py` host | JuniorOmega (cad, pin:live) + FrameForge copy | Stdlib, no bpy: 4 jobs, trit LOD −1/0/+1 (segments 8/16/32, subsurf 0/1/2), staged `job.json`+PLY+manifest when binary absent | Yes; spawns worker when binary found |
| `headless_worker.py` | JuniorOmega + FrameForge copy | bpy via `__import__`, PLY/GLB import or prim, shade, subsurf, GLB export | Yes `--background` |
| `metal_render.py` | JuniorOmega | Cycles METAL config + TDA shade, top-level `import bpy` | Weak: no guard/fallback |
| `core/blender_bridge.py` | AGI_SDK, os, pin:live | No bpy; emits host command | Yes (command only) |
| `goldend/frameforge.py` | goldend local | `blender_script()` deterministic bpy (40 lines) + `emit_obj()` stdlib fallback | Yes; OBJ path verified, script compile-checked only |

Jobs: `omega-lidar` (JuniorOmega, PLY→GLB), `llm-fieldcore` (JuniorLLM),
`agi-capsule` (AGI_SDK), `frameforge-display` (FrameForge), `terrain-obj`
(JuniorHome Omega, OBJ→OBJ). Sim state stays out of Blender (capsules/knockback
in Python) — correct boundary.

## Measured this slice

- Staged job on this VM: `jc_blender.py omega-lidar out -1` →
  `status=staged`, `job.json` 462B + `lidar.ply` 1109B + manifest 609B,
  LOD perf (segments 8, subsurf 0). CI never requires Blender: holds.
- All bpy scripts `py_compile` clean (add-ons, worker, emit, metal_render,
  goldend frameforge). Compile ≠ execution inside Blender.
- `emit_obj()` produces arena OBJ stdlib-only; `blender_script()` 40 lines.
- Desktop transient verify + panel tests: see pack57 report. Server killed.

## Hardware full-stack fit

| Target | Path | State |
|---|---|---|
| This VM x86_64 | stdlib host + staged jobs + OBJ fallback | Verified staged; GLB/render/watts unmeasured |
| MacBook Air M4 (Apple Silicon) | `metal_render.py` Cycles METAL; `find_blender` knows `/Applications/Blender.app/...` | Code present, unmeasured; deprecated `import_mesh.ply` / `vertex_colors` risk on Blender 4.x |
| Windows `njr_local` RTX 3060-class | env `BLENDER`/`JUNIORCLOUD_BLENDER` only | Gap: no Windows candidate path in `find_blender`; unmeasured |
| Raspberry Pi 5 / ARM64 edge | stdlib host + OBJ fallback | Staged-only; bpy/GLB unproven inside 45W envelope |
| iPad Pro M1 | No Blender runtime path | Consume GLB/OBJ only |

## Gaps (ranked)

1. **No executed GLB/render anywhere in evidence** — every `glb_claim=false`
   until a real `--background` run per target. Next: one M4 + one x86 run,
   timed, watts labelled measured/unmeasured.
2. `frameforge_emit` add-on is a no-op shell; tagline says "for Unreal"
   vs home-node `ue5_launch=false` — implement operators or relabel display-only.
3. `metal_render.py`: top-level bpy, no null-object guard, deprecated APIs,
   "SVD_TDA" naming vs trit-only TDA rule.
4. `jc_blender.run_job`: `subprocess.run` no timeout, no `--factory-startup`,
   no Blender version probe; duplicated host/worker in JuniorOmega vs
   FrameForge (docstring-only diff) = drift risk. Single-source in goldend.
5. Licence surface: Blender is GPL; add-on manifests declare `SPDX:MIT`.
   Confirm distribution terms before publishing add-ons (not legal advice).
6. Registry metadata (`catalog/repos.json`) carries no blender capability
   field; desktop now inventories it dynamically instead.

## Desktop integration (this slice)

- `GET /api/blender/status`: binary presence, arch, 5 jobs, trit LOD table,
  2 add-ons + 4 hosts with present/sha16, hardware matrix, gaps, flags false,
  external_assets 0, pack56 chain.
- Desktop `eng-blender` button + grid, live fetch, offline-labelled fallback,
  zero `https://`/CDN. Pack-chain stale 55 → 56 across server/html/tests.
