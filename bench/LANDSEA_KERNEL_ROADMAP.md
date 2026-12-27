# Land/Sea compiled kernel restructure — roadmap

## Verdict (measured 2026-12-26, x86 VM, watts unmeasured)
C11 kernel prototype (`bench/landsea/kernel_c/`, 2,770B src,
15,672B .so) mirrors Python `sim.py` op-for-op: parity max_dev
**0.0** land+sea 600-tick mixed scripts (reverse/friction/current/
buoyancy disturbance). Rollout: land 3.44M vs 546k ticks/s (**6.29x**),
sea 3.50M vs 441k (**7.93x**). Trit filter 384x64: list API 0.74x
(ctypes conversion-bound, honest), packed-flat API 5.21M records/s
(**37.12x** vs Python list). Seal in
`bench/results/landsea_kernel.json`.

## Restructure rules (constraints are not core)
- Python `sim.py` stays reference + fallback. Linux image and
  smaller-model Python workflows must run compiler-free; bridge
  degrades to Python labelled, never errors.
- C kernel = optional accelerator for batch rollout + trit
  scoring/filtering only. No physics change, no balance change
  (land 484/513.1583, sea 561/427.9377 baselines untouched).
- Arena FrameForge core NOT touched: game constraints/engine are
  not inference surface (naming split, 2026-12-26).
- SceneForge/MathForge stay Python generative surfaces; kernel
  serves their scoring/filtering, not scene semantics.

## 4B identity
End goal unchanged: 4B in-house local model ending at JuniorHome
UI x engine interconnectivity. Kernel role = exact integer trit
scoring/filtering (11*dot-9*ham, strat cap64/plane, TOP3) and
Land/Sea JEPA rollout generation at batch scale — the compute
substrate around the model, not the model. GOPS wall stands
(4B 32.21 GOPS@10tok); kernel does not claim inference tok/s.

## Goldend registry roadmap
1. Done: prototype + bridge + parity/bench + tests, pack67.
2. Done (pack68 slice): packed registry storage
   (`bench/packed_registry.py`, 384x64 strat records int8-flat
   24,576B + gaia I2_S 6,144B + JSONL meta, roundtrip exact,
   c11-flat filter 33.97x vs Python list, gate_pass 189/384 at
   os TOP3 query); list API retired to a packing wrapper.
3. Done (pack68): desktop `GET|POST /api/mce/land-sea/batch`
   via bridge `rollout_batch` (one C call, engine label
   c11/python, caps 32 eps x 1200 ticks, parity spot-check
   max_dev 0.0), transient verify only, button eng-landsea-batch.
4. Done (pack68): JEPA kernel episodes
   (`bench/jepa_kernel_episodes.py`, C `ls_rollout_trace`
   pre-step states, eps 0..9 land+sea, held-out 6..9,
   encode dim16 identical, parity max_dev 0.0, generation
   2.26x vs Python episode() with encode Python both sides).
   Module identity: JuniorLandSea slot26 (media, pin:probe-only,
   not in 25-repo registry) in landsea/registry_entry.json +
   desktop slot26 identity; arena FrameForge core untouched.
5. Done (post-pack68 slice, no pack until pack68 verified):
   kernel identity handshake `ls_kernel_identity()` canonical
   string (slot26/media/pin:probe-only/protocol/rate/A=left/
   baselines/kernel_c11_v2/arena untouched), bridge
   `identity()` verifies vs registry_entry.json, seal
   `47d8219bb70ac0d7`, stale .so fails identity labelled;
   Python fallback kernel_verified=false, never faked.
6. ARM64/NEON build on M-series/Pi when hardware available;
   x86 numbers do not transfer, watts still unmeasured.
7. Only then consider C++ — C11 suffices for step/filter;
   C++ justified only by a measured need (e.g. mesh ops).

## Honest limits
Single-host x86, best-of-3 timing, ctypes bridge overhead included
in C numbers; .so not shipped in packs (build on target, source
is the artifact). No GLB/render/watts claim. Physics is the same
deterministic sim, not CFD/terrain/hardware.
