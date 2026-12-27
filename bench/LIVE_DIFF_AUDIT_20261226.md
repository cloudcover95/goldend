# Live JuniorHome diff audit — antigravity carbon vs local (2026-12-26)

Approved processing of fetched live content. NO merge/commit/push. Working tree untouched by fetch (ref only).

## Quantitative
- Live main `227d21aa5a37c604fbbee566359374995b53c98e`; local HEAD `e8da99c` (phoenix/prod-20261225); merge-base `3a167db`.
- Ahead/behind: **1 ahead / 16 behind**. Local commit: 32 files +747/−105. Dirty tree: 95 paths, 74 tracked modified +4014/−275 (by design, containment).
- Live since base: 16 commits, 63 files (22 A / 41 M), **+7216/−593**.
  - `f7d0965` engines feat: 49 files +4407/−593 — 12 engine rails, 6 runtimes, Land/Sea Goldend bus, JSONL datalake, 401-file suite. Bulk of substance.
  - 14 advance_* seal files: +2809 lines (Asahi×2, juniorctl×3, UE5-false×3, i2sd×3+web3 GGUF, GGUF×2, web3node×1). Seal/sprawl pattern, not new capability; local equivalents already stronger (real i2sd daemon, live-facts Asahi probe, GGUF header probe).
  - PR #4 merge `a7e56d1` (desktop pin25) + juniorctl/Asahi advances on top.
- Overlap live∩dirty: **16 files** (engines drive/python, runtimes ×8, memsys_palace, osai config/mce, activepieces/temporal, build_linux_packages). Live overlap +828/−89 vs dirty overlap +727/−20 — merge would conflict; parity reconcile only.

## Live-only capability (internalized this slice → goldend/live_rails.py)
backend_manifold_rail, sov_pio_rail (crispy-mouse probe, hid_on_equity=false), sovereign_execution_bus (ring256 + SQLite-WAL/JSONL flush, parquet=false), universal_asset_atml_rail (paper/mint/broker locked; Koopman SVD gated JUNIOR_SVD — goldend keeps trit-only, no SVD), vision_text_engine (model_pull=false), ports/goldend_compute_bus (32.7KB, 5 fail-closed filters, land9/sea6/bridge7, quant lock), config/goldens/{goldend_sim,mce_land_sea}.json.
Flags scan live diff: no 0.0.0.0, no ue5/model_pull/mint/socket/fetch/ml_kem true; docker.sock mentions are rejection logic. Protocol/rate/loopback unchanged.

## Parity reconcile plan (ordered, no silent flip/merge)
1. Goldend live_rails parity tests vs live selftests (this slice: gates/determinism; next: exact i2s vectors from live selftest outputs).
2. Overlap 16: per-file three-way (base/live/dirty) additive port — runtimes first (live 6-runtime vs local gaia bridges), then temporal/activepieces, build_linux_packages profile asserts, osai mce shadow fix must survive.
3. Advance seal files: do not port; superseded by local daemon/probe implementations. Record mapping, skip sprawl.
4. Goldens JSON: adopt as test fixtures in bench (land/sea partition 9/6/7, private-reject case).
5. Re-verify: swarm Flagstaff 6/6, alignment rc0, pack ship-as-fill. Rebase/merge decision remains Cloud's; containment no-commit stands.
