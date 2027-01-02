# suitetruth299

Goldend suite truth, staged only, no git. Measured
2027-01-02 from the goldend repo root with
`python3 -m unittest discover -s tests`: 723 ran,
721 passed, 1 failure, 0 errors, 1 skipped. The sole
failure is ledger parity in test_sha_tag126, sealed
33 rows against 38 collected bodies. Drift is packs
123, 124, a duplicate 124 deployment row, 125, and
126 over sealed packs 95-122 plus 5 non-pack bodies;
genesis now anchors pack126 close 71efeb86eaf08440
while the sealed tip stays 0979e260a91e702e. The
jepa_pipe cwd fix from stage261 is staged, not
landed: outside the goldend root that file runs 17
with 1 error, from root it passes inside the 723.
Canonical ledger rebuild proposal, its own slice on
Cloud word and never a silent flip: dedupe the
pack124 row first, archive the sealed 33-row ledger,
re-anchor genesis to pack126, seal 37 deduped bodies
with sha256 as record and trit256 alongside, move
the tip pin in test_sha_tag126 in the same slice,
verify both chains, rerun the suite from root, and
report the new tip and count before any promotion.
Weights absent, train=false, sealed flags false,
loopback-only rate 0.05, silent deny false.
Descriptive/paper, operator responsible.
