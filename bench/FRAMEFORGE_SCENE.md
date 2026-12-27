# FrameForge generative scene — not core game

Generative FrameForge is the end-user scene surface. The core game
(arena/fighters/blastzones, `goldend/frameforge.py`) is separate.
Scene code: `goldend/sceneforge.py`, desktop `GET /api/frameforge/scene`
+ `eng-scene` panel, zero CDN/external, offline-labelled fallback.

## Pipeline (all local, flags false, no fetch/model_pull/ue5)
1. GIS import: GeoJSON FeatureCollection/Feature/geometry as exported
   by a GIS API, imported from a local file/dict by the end user.
   Point/LineString/Polygon (+Multi*), elevation from
   properties.elevation|height|ele or coordinate z. Lon/lat range,
   finite, feature/vertex caps validated; `01_Legal`/`02_Assets`
   refused. No network fetch by construction.
2. StoneField: vertices binned 12x8=96 cells over bbox, mean elevation
   per cell, coverage labelled (empty cells never invented).
3. Filter parity: `junior_absmean` (Winsor-P95, thr=0.5*scale) vs
   JuniorDrive `winsor_p95_i2s` (gamma=mean min(|v|,cap), thr=0.5*gamma)
   on mean-centred elevation anomaly — same filter, gaia I2_S hex
   bit-exact, gate requires it.
4. JuniorDrive scaling: LOD trit -1/0/+1 -> mesh 6x4/12x8/24x16
   (24/96/384 verts, 30/154/690 faces), deterministic bilinear resample;
   Drive branch A/B/C q_threshold/z_safe, slope collision-horizon gate,
   structural_score. Resolution only; filter/bbox unchanged.
5. Mesh parity: one canonical vertex/face list; OBJ re-parse exact,
   headless Blender bpy script embeds the same list + mesh_sha256,
   compile-checked. Blender binary absent on this host: GLB not claimed.
6. AGI local model injection: `inject_agi_model()` — default JuniorAGI
   composition (AGI_SDK route -> Omega -> Stock maths -> blackbox ->
   web3node, stage closes seed the generator; composition surface, not
   a neural-inference claim). Any local callable plugs in
   (model-agnostic, vendor_lock=false). Trained in-house artifact is the
   formation-6 STE+JEPA proxy: 426,624 params, ppl 42.66, const
   lambda=0.75, seal c31bb1dec2e27aa0, is_4b=false. Output enters only
   as junior_absmean trits through the legal gate
   (filter/mesh parity, coverage>=0.25, max_slope<=2.0, Drive horizon
   clear, flags false); illegal proposals rejected, never repaired.

## Measured (synthetic GIS fixture, labelled not real GIS data)
- 96 features, coverage 1.0, filter parity exact, mesh parity exact
- LOD0 mesh 96 verts / 154 faces, mesh_sha256 0a7b8f433a3fd9e0...
- max_slope LOD -1/0/+1: 0.963217 / 1.206883 / 1.206883, horizon clear
- AGI injection accepted, deterministic i2s, 5 stage closes
- goldend tests 153/153 (sceneforge 8), desktop panel tests 11/11,
  alignment rc0, ecosystem 43 mapped / 0 unmapped
- pack chain desktop/module fallbacks updated 60 -> 61 verified
  e591c9670259e381; goldend desktop manifest 28 modules close
  915b2a07a6589298

## Honest limits
- No real GIS dataset imported yet; fixture is synthetic lattice.
- No Blender binary here: bpy script compile-checked only, no GLB/render.
- Trained proxy is 426K params, not 4B; AGI default generator is
  hash-seeded composition, not checkpoint neural inference.

## Desktop GIS import (pack63 slice)
- `POST /api/frameforge/scene` (loopback guard, 128KiB body cap):
  end user imports own GIS GeoJSON (file picker or paste in desktop,
  zero CDN), chooses LOD -1/0/+1, Drive branch A/B/C, model
  none|agi; returns legal checks + bundle files
  (frameforge_scene.py/scene.obj/scene.json/README.txt) with sha256,
  downloaded locally via Blob. Rejection = accepted=false, no bundle,
  never repaired; invalid GeoJSON/LOD = 400. Larger GIS files use
  goldend `load_gis_file()` locally (cap labelled, guard not weakened).
- `scene_bundle(generator="agi"|callable)` generative bundle;
  scene.json carries model + mesh_sha256 + i2s_hex.
- Measured: POST agi LOD+1 coverage 1.0, 384 verts/690 faces, filter+
  mesh parity exact, bundle 4 files; desktop panel tests 12/12,
  goldend 154/154, alignment rc0, pack62 verified 9805067cd9479766.
