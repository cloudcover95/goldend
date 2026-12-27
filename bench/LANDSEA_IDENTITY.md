# JuniorLandSea identity (pack69 slice)

Identity was split across registry_entry.json (module), kernel C
`ls_kernel_identity()` string (kernel), desktop SLOT26_IDENTITY (UI) —
drift between them was silent. Now bound by `bench/landsea/identity.py`:

- Canonical identity from registry_entry: JuniorLandSea slot26, media,
  pin:probe-only, JuniorLand Touring, A=left dt=1/60 cap0.1, baselines
  land 484/513.1583 sea 561/427.9377, not in 25-repo registry.
- Kernel handshake via kernel_bridge.identity(): engine c11,
  kernel_verified true, kernel identity seal 47d8219bb70ac0d7.
- Desktop mirror drift check: SLOT26 fields must match DESKTOP_MIRROR
  exactly; drift reported per-field, never repaired.
- Canonical identity seal (sha256 canonical JSON[:16]): 992d45a0bcf6787a.
- Desktop `GET /api/mce/land-sea/identity` live from bench, offline-
  labelled pinned fallback; `eng-landsea-identity` panel button, zero CDN.
- Arena FrameForge core untouched; scene interpolation is SceneForge.
- Pack-chain refs swept 67 -> 68 verified (close 338b48e1d754d920)
  across server, desktop, 13 module pages, tests.
- Flags false, loopback 127.0.0.1, goldend-osai-omega/1 rate 0.05,
  no commits (HEAD e8da99c).
