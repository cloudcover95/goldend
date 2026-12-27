# Scorer mask hottest domain — slice2 2026-12-26 19:00 EST
Pack50 seal: mask 111111, peaks kernel_engines 107 (0.7668) > landsea -126
> ports -182 > brain -202 > http/web3 -237; gate_key -320; filter
evaluated 1374 pruned 0; routes kernel54 landsea42 http41 ports40 web3 34
brain18 (229 files). JEPA slice not triggered: hottest is kernel, not inference.
## Root cause (reproduced)
Kernel peak file = bench/trit_delta_scorer.py itself, key 107; next-best
goldend/PLAN.md -115 (gap 222). Scorer snippet (first 2048B) contains
DOMAIN_SEEDS literal verbatim, incl. 81-token kernel seed vs 4-24 tokens
other domains: tautological self-match inflates peak/gate evidence.
Other domains' peaks are not the scorer file (verified per-domain top-3).
## Fix (additive, no commits)
score_and_seal: seed-defining file still routed/recorded (route_key 107)
but filter_route gets throwaway peak copy; seal gains peak_excluded list.
Close formula unchanged. Post-fix 2-file repro: kernel peak -115 (0.6801).
Full-pack expectation: kernel 107->-115, all peaks >=-320, mask stays 111111.
## Gates measured this run
Alignment rc0 pre; swarm Flagstaff 6/6 os/vault/notes/stock/cad/media,
ledger_tip 23e1caa1da9eeecd, watts_measured=false (x86); goldend tests
145/145 OK; bench subset 24/24 OK (incl. new test_seed_file_peak_excluded,
test_trit_pack 6/6); image --profile all --selftest PASS lean/full/suite
closes ecfd46265ce6cab7/40e56913497be9a7/4c3171b4d10c137c (unchanged).
Scaling flip + JEPA SIGReg invariants unchanged (alignment scaling_ok,
ecosystem_ok true; GOPS-wall/base-243, crossover z0.375-0.40, JSONL only).
