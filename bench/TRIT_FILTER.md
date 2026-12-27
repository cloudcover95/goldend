# Trit pack scoring/filtering — pack44 slice
Goldend `trit_filter` (JuniorOS/os): exact bound-prune filter +
BITCOS/base243 layout in packer seal. No SVD, flags false.
- key=11dot-9ham=29a-11d-9(ea+eb) => bound 29min(ea,eb)-9(ea+eb);
  prune iff bound cannot beat route incumbent nor domain peak.
  Exact vs brute 300 files x 6 domains, peaks identical.
- Real 65-file bench: prune_rate 0.0 (energies ~uniform, bound
  loose at dim64/6 domains) — honest: filter pays at larger
  domain counts / skewed energy, not here. Synthetic prunes >0.
- Embed trigram FNV cache: 105.2ms -> 57.4ms = 1.83x, close
  parity exact a45acba3fd3c442f, cache 16,227 entries.
- Layout in seal: aggregate 4,160 trits z=0.3284 -> base243
  1.6bpw 832B vs I2_S 1,040B (saved 208B, 20%) vs hex 2,080B.
  Sparse z>=0.40 -> BITCOS 2-z bpw; band 0.375-0.40 hysteresis.
- Scorer routes via filter_route; seal gains filter_stats +
  trit_layout (additive, close formula unchanged).

## Skewed domains — pack45
build_centroid_index/filter_route_indexed: energy buckets ordered
by bound(fe,ce) peak ce=fe, centroid ints precomputed once.
Sweep 400 files, domains 6/24/64/192 x skew 0/.5/.9 (sparse
density .08 fraction): exact best_key+peaks vs plain at 64/.9.
Prune indexed: skew0 = 0.0 all counts (bound loose uniform);
192/.9 prune 0.4671 vs plain 0.4355, wall 55.4 vs 84.5ms;
64/.9 prune 0.3064 vs 0.2604, 21.1 vs 32.2ms. Indexed faster
even prune=0 (192/0: 77.0 vs 110.5ms) from precomputed ints.
Single-run wall labelled. Data results/trit_filter_skew.json
