# SPDX-License-Identifier: MIT
"""Ecosystem alignment map: every goldend module -> JuniorOS layer,
JuniorMCE role, plane. Audit fails on unmapped/missing module files,
SVD/parquet/wildcard tokens, or broken filters/temporals/actives smoke.

Layers: JuniorOS = kernel/os-plane runtime + protocol core;
JuniorMCE = Mesh x Compute x Envelope (harness/pipelines/rails/
temporals/actives/filters/packers/converters + receipt chain);
module = plane inference surface (os/vault/notes/media/cad/stock).
Desktop manifest (bench/goldend_modules.py) lists inference modules
only; infra modules below are mapped here, not desktop rows.
"""
from __future__ import annotations
import hashlib, pathlib, re
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt

# module: (layer, plane, role)
MODULE_MAP = {
 "core": ("JuniorOS", "os", "protocol/rate/flags/I2_S/receipts/Flagstaff"),
 "alignment_gate": ("JuniorOS", "os", "standalone protocol gate"),
 "fieldcore": ("JuniorOS", "os", "n32 cap64 trit-energy tick"),
 "stonefield": ("JuniorOS", "os", "stonefield96 cycle/seed/pack"),
 "indexing": ("JuniorMCE", "os", "strat cap64 dedupe ham<=20 TOP3"),
 "stellation": ("JuniorMCE", "os", "10 stellations integer scorer filter views view-space stell-02"),
 "kinship16": ("JuniorMCE", "vault", "16 kinship variants polarity/horizon/phase/route web3node blackbox JuniorLLM poll"),
 "scaling": ("JuniorOS", "os", "6M/4B/12B/24B flip GOPS wall base-243"),
 "jepa": ("JuniorOS", "os", "SIGReg W1.58A8 BITCOS two-stage"),
 "juniorjepa": ("JuniorMCE", "media", "cloned-fork Land vs Sea latent JEPA"),
 "blackbox": ("JuniorMCE", "os", "legacy blackbox Friedman Flagstaff"),
 "junioragi": ("JuniorMCE", "os", "AGI_SDK->Omega->Stock->blackbox->web3"),
 "agi": ("module", "os", "AGI_SDK router agent_trit"),
 "pythonsuite": ("module", "os", "workflow/pipeline/base tool"),
 "live_rails": ("JuniorMCE", "os", "backend/hid/bus/vision/compute rails"),
 "deferred": ("JuniorMCE", "os", "memsys/mce/activepieces/temporal parity"),
 "koirig": ("module", "media", "Land Touring/SeaCraft exact physics"),
 "deck": ("module", "media", "JuniorDeck adroit trit UI core"),
 "frameforge": ("module", "media", "core game arena/fighter/Blender generator"),
 "sceneforge": ("module", "media", "generative end-user GIS scene StoneField Drive scaling mesh parity AGI injection"),
 "mathforge": ("JuniorOS", "os", "sceneforge clone math inference JuniorLLM training data"),
 "crispy": ("module", "media", "probe-only HID calibration/gaze"),
 "parity_tanimoto120": ("JuniorMCE", "os", "dual-parity Tanimoto proof zero-FN window web3node injection"),
 "model_stack120": ("JuniorMCE", "os", "stage120 tokenizer vocab parser rope rotary bitnet158 ternary projection nibble4 packing norm residual bypass"),
 "jepa_gate121": ("JuniorMCE", "os", "stage121 jepa lambda uncertainty-nominal trit bounds gate route key"),
 "model_block121": ("JuniorMCE", "os", "stage121 transformer block rmsnorm causal mqa swiglu ffn lm head sampling"),
 "kv_cache121": ("JuniorMCE", "os", "stage121 kv cache trit score filter freedman redundancy flagstaff pinned hot cold tiers"),
 "freedman_dualparity121": ("JuniorMCE", "os", "stage121 v301 freedman ladder dual-parity trit manager"),
 "rope_harness120": ("JuniorMCE", "os", "stage120 rope harness braids ambiguous mce into 7 strands strictest wins portal core"),
 "portal_harness120": ("JuniorMCE", "os", "stage120 portals as mcp inference injection hooks harness guard first track abc absent backend falls track c"),
 "name_audit120": ("JuniorMCE", "notes", "stage120 model name patent posture audit classes A-D portals claims gemma license line"),
 "missing_pipes120": ("JuniorMCE", "os", "stage120 pipe map 8 gaps variant pipes absent module endpoints 0/28 mcp declared 3/28 binding collisions"),
 "purity_gate120": ("JuniorMCE", "vault", "stage120 synthetic ledger purity mce gate audit guard filename schema fix"),
 "terraform_ledger120": ("JuniorMCE", "vault", "stage120 recovered home_terraform family 9acfb0f orphaned six-port ticket ledger close chain absmean parity winsor divergence labelled"),
 "juniorosai_base120": ("JuniorMCE", "os", "stage120 juniorosai base cores unslotted toggles astra navmesh xr web3node inference stonefield component ports F16 F32 F64 dim64"),
 "fullstack_alignment120": ("JuniorMCE", "os", "stage120 fullstack alignment matrix sceneforge omega juniorllm rails inference engines verified candidate blueprint absent gated cells"),
 "sov_editor120": ("JuniorMCE", "os", "stage120 SceneForge emulation sandbox Sov dashboard editor entire filter coverage absmean LOD gate sandbox receipt chain"),
 "shard_ledger120": ("JuniorMCE", "os", "stage120 training-data shard ledger close-chained audit missing/duplicate wikitext shard1 loss prevention trainable gate"),
 "juniorctl120": ("JuniorMCE", "os", "stage120 juniorctl T13 src pack MS-labelled-I2S gaia-divergent 23 sign flips validator blind height collision ue_boot drift translate fix candidate not adopted"),
 "coach": ("module", "vault", "Karvonen/ACWR/readiness"),
 "sol": ("module", "vault", "side_commit port_chain paper"),
 "web3node": ("module", "vault", "q_mark horizon event-horizon fold"),
 "climbs": ("module", "notes", "haversine/FNV embed/look_lock"),
 "fetch": ("module", "notes", "offline trit mesh gaia_bridge"),
 "poker": ("module", "notes", "pot odds/Kelly/rank paper"),
 "drive": ("module", "cad", "winsor_i2s collision horizon"),
 "engrtools": ("module", "cad", "bolt/FEA not_wired honest"),
 "omega": ("module", "cad", "omega jobs allowlist hysteresis"),
 "quant": ("module", "stock", "Wilder RSI band trits MSB labelled"),
 "stock": ("module", "stock", "paper broker kill switch quant lock"),
 "stocksnode": ("module", "stock", "process_manifold hunt restricted gate"),
 "filters": ("JuniorMCE", "os", "winsor clip/gamma/drift stop"),
 "temporals": ("JuniorMCE", "os", "durable retry receipt ledger"),
 "actives": ("JuniorMCE", "os", "Activepieces flows quant lock HH:MM"),
 "rails": ("JuniorMCE", "os", "loopback guard plane registry 28 pins"),
 "security": ("JuniorMCE", "os", "security profiles local/fleet/network/secret full256 close HMAC constant-time parity-never-on-secret"),
 "harness": ("JuniorMCE", "os", "alignment->work->verify->synthesize"),
 "pipelines": ("JuniorMCE", "os", "fieldcore->pack->receipt chain"),
 "packers": ("JuniorMCE", "os", "absmean pack dual gaia/MS"),
 "converters": ("JuniorMCE", "os", "gaia<->MS labelled boundary"),
 "ecosystem": ("JuniorMCE", "os", "this alignment map/audit"),
 "triton_tile": ("JuniorOS", "os", "Triton-style tile autotune bound model no GPU"),
 "trit_filter": ("JuniorOS", "os", "trit scorer bound-prune filter BITCOS/base243 layout"),
 "across_matrix": ("JuniorMCE", "vault", "across-matrix horizon/meteor curriculum + full web3node inference surface data tool"),
 "memsys_infer": ("JuniorMCE", "notes", "JuniorMemSys-style ham_pq topk delta-etch bit-drift training curation context pack"),
 "stars": ("JuniorMCE", "os", "STARS stellation ternary architecture Land Sea star mesh layout router energy prune variants registry28"),
 "conversions": ("JuniorMCE", "cad", "production conversion fabric mesh obj/stl/ply/gltf/glb/dxf/scad/gcode-dry/bpy data json/jsonl/toml/csv whole-tree inventory import graph CAD Blender plugin host"),
 "constellation": ("JuniorMCE", "os", "STARS constellation Pin MCE registry28 climbs freight Flagstaff rollback close256"),
 "context_culler": ("JuniorMCE", "notes", "dual-window token culling verbatim vault prefix-stable thermal budget no daemon"),
 "packaging": ("JuniorMCE", "os", "v00 packaging 0.90.0 zero base deps juniorhome-status registry28 live 7d01d98f"),
 "drive_sim_filter": ("JuniorMCE", "cad", "JuniorDrive zero-SVD trit sim filter dim64 fold prune80 FDS early-exit episode topk registry28"),
 "layered_compute": ("JuniorMCE", "os", "L0 kernel filter L1 envelope L2 trit-pack L3 native identity soft meteor horizon abstain integrated JuniorHome architecture"),
 "model_cooperation": ("JuniorMCE", "os", "Track A in-house ternary / Track B gated external local model (DeepSeek DGX profile author-measured) / Track C deterministic, KV admission, loopback, no pull"),
 "context_reconcile": ("JuniorMCE", "os", "external context inventory/classify stale-claim corrections registry28 .continue sanitized arch_state.toml containment"),
 "scheduler_design": ("JuniorMCE", "os", "22-lane scheduler design guard-first pack-builder token stagger audit vs context_reconcile canonical registry28"),
 "gep_channels": ("JuniorMCE", "os", "Fetch6 Drive17 MemSys5 Omega7 AGI15 parsing channels GEP gene expression trit constants layout compute stacks gates held"),
 "gep_pipeline": ("JuniorMCE", "os", "GEP channel pipeline block-adaptive trit-pack lane dispatch JuniorMCE MCP stdio FieldCore StoneField96 gates held"),
 "stars_home_gep": ("JuniorMCE", "os", "STARS x Home ecosystem aligned GEP x goldend layout agreement prune exactness registry28 gates held"),
 "benchmark112": ("JuniorMCE", "os", "Home goldend benchmark claim reconciliation gate suite trit_mcp external unmeasured"),
 "convergence111": ("JuniorMCE", "os", "StoneField FieldCore zero-FN parsing GEP GEPA ET scheduler MCP draft MCE probe dual-window culling inference"),
 "protocol_training113": ("JuniorMCE", "os", "exact Slice1 soft meteor native dim64 absmean centroid 0.5588 vs bar0.5007 pack86 sign label corrected one epoch"),
 "scaling_roofline114": ("JuniorMCE", "os", "theoretical 6M-128B footprints FP16/I2S/TQ1-approx/base243/BITCOS resident KV8K head QAT vs frozen LoRA host roofline band shards diversification Land26 Sea27 goldend28 Slice1 correction"),
 "meteor_ablation115": ("JuniorMCE", "os", "stage115 Slice1 component ablation meteor x absmean-final interaction neither alone beats bar pooled slice1 0.5478 candidate not default"),
 "horizon_gate115": ("JuniorMCE", "os", "stage115 horizon-gate generalization exact Slice1 matched-coverage wins all fractions splits pooled5fold fixed-gate key-shift confound preregistered gates candidate not default"),
 "jepa_lambda115": ("JuniorMCE", "os", "stage115 STE+JEPA const lambda0.5 12 rounds strict True sigreg-27.1% cos-0.0046 ppl+0.03 tradeoff pick lambda0.75 no ppl-gain claim"),
 "tda_strata115": ("JuniorMCE", "os", "stage115 TDA envelope strata L0 L1 L3 matched cap19 placement not pin predictor dupe-mass matched null verdict unchanged mask saturated loo slice"),
 "pack_chain115": ("JuniorMCE", "os", "stage115 pack chain full256 verify blob_ref delta planner immutable carryover nested-archive flag self-contained milestone default guard v3"),
 "drive_deploy115": ("JuniorMCE", "os", "stage115 drive deployment reconcile local vs listing size md5 chat ledger guard v3 conflict never overwrite share delete"),
 "trit_kernel115": ("JuniorOS", "os", "stage115 C11 pure-distance 2-bitcount layered tritpack dispatch horizon batch-keys+gate C scan probe-only gaia strict MS labelled base243 BITCOS no so shipped"),
 "land_terrain116": ("JuniorOS", "os", "stage116 Land terrain operability sweep amp x wl 24cells trit10/11/3 capture monotone-amp failures stall rollback amp/wl ratio falsified flat484/513.1583 physics unchanged"),
 "sea_current116": ("JuniorOS", "os", "stage116 Sea current operability sweep mag x 8dir 57cells trit19/28/10 failures mag7S/SE/SW mag8-not-N magnitude falsified terminal7.880168 baseline561/427.9377 physics unchanged"),
 "desktop_ui116": ("JuniorOS", "os", "stage116 desktop/module UI parity 15 MIT pages external0 fallbacks registry28/22 pack115 endpoint parity44/44 orphans17->0 thread-safe UI cache TTL30 transient killed"),
 "frameforge116": ("module", "media", "stage116 FrameForge legal gate vacuous 81/81 margins129/175.5/123.5 soft-floor overshoot1.036408@62 cap226 blender compile4/4 arena untouched inference"),
 "m4_l1_audit116": ("JuniorOS", "os", "stage116 cloud M4 c8df301 tritpack L1 c11_neon_swar64 parity exact ms_per_note=ms/row land horizon58-77x corpus single-shot 1ns-quant sea tile cost2.7-3.3x gate-160 test-only keep-320 compile_and_verify missing on main watts false"),
 "gemipacker116": ("JuniorOS", "os", "stage116 gemipacker RTF efficient packer block-adaptive256 mixed-25.19% strict codecs ham_l1 vs ham_pos SWAR64 dot8.342x audit registry28 gate-320 neon unmeasured"),
 "registry_parity116": ("JuniorOS", "os", "stage116 registry28/22 parity live head9eb653d9 core exact sea pin live both catalog28v25+triad image lean6 full/suite26v23 JuniorGOOS deployment_identity vm bundle converged453 drift0 elf artifacts excluded"),
 "m4_bench_v2_116": ("JuniorOS", "os", "stage116 cloud M4 bench v2 5c93869 real5445x64 z0.3153 raw17.4us 77-82x dict185-262us 90pct+ materialization hits-320 1026 gate-320 kept zero-dict scan_raw sustained21.2-21.5GOPS battery=ac watts false"),
 "dual_parity116": ("JuniorOS", "os", "stage116 dual-parity tanimoto J=dot/U flip-id disjoint-zero zero-FN energy window dense-skip~0 legacy quality held gate-320 engine1.3 parallel lane neon byte-sim M4 unmeasured; label corrected m4_dual_receipt116"),
 "m4_dual_receipt116": ("JuniorOS", "os", "stage116 correction Suite B M4-measured arm64 dual_parity_topk8 22.75us 69.29x in-process Python L0 signed30.54us scanned5445 tau1/4 fetch cull land78.94 sea92.22 close d36f4d37 gate-320 tanimoto parallel not default watts false"),
 "ue5_gate116": ("JuniorOS", "os", "stage116 ue5 gate rewrite seal->goldend-STARS-constellation canonical gaia6108 legacy msb4920 labelled ms8651 stars router constellation cull flagstaff6 full256 ue5_launch hard false watts80>45W"),
 "local_workflows116": ("JuniorMCE", "os", "stage116 local-model workflows 22-lane DAG guard cull stars-layout trackABC no-silent-fallback juniorllm-absent callable jepa-sigreg-lam0.5-candidate swarm-vote flagstaff6 pack-builder-token"),
 "daily_audit117": ("JuniorMCE", "os", "stage117 daily audit corpus5445 inventory25 vs registry28 land sea goldend zero corpus records sources present51/51/156 refresh before strata-pin pack116 guard v4 landed"),
 "scorer_mask117": ("JuniorMCE", "os", "stage117 scorer mask 111111 saturated hottest kernel_engines -100 peaks5/6 frozen delta100 hottest landsea -104 delta-mask gate320 falsified delta-keys candidate gate320 held pack116 guard v4 landed"),
 "night_audit117": ("JuniorMCE", "os", "stage117 night audit security wave scan415 wildcard cors cdn secrets0 listeners0 envelope close256 gaia jepa sigreg no svd pack116 guard v4 landed"),
 "m4_raw_horizon117": ("JuniorOS", "os", "stage117 zero-dict prebound-mask horizon harness single-file M4-rerun parity exact dict engine argmax corpus5445 prebound3913us vs dict38028us 9.72x x86 python floor c11 L1 kernel gate-320 held prune vacuous watts false"),
 "rain_mesh117": ("JuniorMCE", "vault", "stage117 rain-through-mesh pure web3node inference droplet fold q_mark sign-separate horizon gate-320 photon conservation quartz vault fixed bounded projection legacy pyto audit"),
 "black_hole117": ("JuniorMCE", "vault", "stage117 black-hole rocket logics alongside web3node schwarzschild photon-sphere isco escape redshift-abstain hawking accretion tsiolkovsky kinematic meteor finance-lake1935 paper"),
 "omni_legacy117": ("JuniorMCE", "vault", "stage117 sovereign omni node legacy logics robust-z kinematics ar2-forecast macro-trit-energy oracle-gates ghost desync horizons irm defi-disconnect gravity-well paper"),
 "deep_search117": ("JuniorMCE", "vault", "stage117 deep-search drive logics entropy-shield advanced-mesh entropy-router bit-linear manifold-surprise adf-lite metals-ledger recovered173 paper"),
 "inference_training117": ("JuniorMCE", "vault", "stage117 gathered inference-math training features trit-centroid heldout jsonl jepa-lambda candidate paper"),
 "modernize118": ("JuniorMCE", "cad", "stage118 goldend sceneforge drive inference unified entropy-lod horizon-classes conservation paper"),
 "tda119": ("JuniorMCE", "os", "stage119 tda strata delta-corpus cap19 land46 sea45 goldend54 pin variance zero topology not pin predictor merged5914 candidate peaks frozen6/6 delta12 mask100100 gate320 held"),
 "tda121": ("JuniorMCE", "os", "stage121 tda candidate6097 strata cap19 land46 sea45 goldend54 stable227 pin variance zero topology not pin predictor peaks frozen6/6 119-120 delta57 mask101101 saturation distribution-dependent gate320 held"),
 "overlay121": ("JuniorMCE", "os", "stage121 juniorllm overlay spec+control manifest mount-verify flagstaff admin portal trackA loader-gated mcp read-only artifact absent private repo"),
 "alignment_audit121": ("JuniorMCE", "os", "stage121 codified alignment battery ecosystem ropes gates mce fullstack pipes suite packs live-state checks"),
 "rope_rotary121": ("JuniorMCE", "os", "stage121 rope rotary isolated canonical home float surface quarantined angle_table swap parity model_stack120"),
 "gamma_scale121": ("JuniorMCE", "os", "stage121 gamma rigid naming junior_absmean scale trit_kinematic parity mcp wire_math merge pairs"),
 "pointstream121": ("JuniorMCE", "os", "stage121 generic end-user point streams windowed gamma packs per-stream receipt chains gate query no domain naming"),
 "seqmodel121": ("JuniorMCE", "os", "stage121 protocol sequence modeling prequantized tritlinear rows latent predictor horizon abstention fixture weights labelled"),
 "trit_kernel119": ("JuniorOS", "os", "stage119 array gate zero-dict batch keys gate-320 boundary inside parity exact list gate c11 horizon scan probe-only argmin batch-max gaia i2s internal ms labelled base243 bitcos watts false"),
 "trit_kernel121": ("JuniorOS", "os", "stage121 parity-gated array-gate dispatch receipt candidate only opt-in parity exact else reported fallback canonical batch keys+gate unchanged gate-320 boundary inside c11 horizon scan probe-only argmin batch-max gaia i2s internal ms labelled watts false"),
 "mathforge_scale115": ("JuniorOS", "os", "stage115 MathForge 5x data full-CE copy-gate lam0.5 masked0.8101 best data-scale +0.0641 same-val sub280 sigreg monotone single-seed synthetic"),
 "mathforge_multiseed119": ("JuniorOS", "os", "stage119 MathForge lam0.5 multi-seed n3 init paired masked +0.003944 3/3 pos confirm vs lam0 not separated lam0.75 shared val synthetic"),
 "sea_dir119": ("JuniorOS", "os", "stage119 sea direction robustness 360 runs mag7 46/72 mag8 8/72 window235-270 corridor mag8 245-260 compass116 40/40 capture-fraction sample-robust corridor sample-blind kernel parity0.0"),
 "land_phase119": ("JuniorOS", "os", "stage119 land terrain phase robustness 384 runs envelope14/10/0 single-phase misleading10/24 9.6/10 2/16 4.8/20 8/16 phase0=116 24/24 koirig0.0 capture-fraction envelope candidate"),
 "land_tail121": ("JuniorOS", "os", "stage121 land phase tail tail-trit==fraction-trit 24/24 @1.25xflat worst/median<=1.2574 tick1048 sole-capture 1/16 disagreements 4@1.10x 0@1.25x tail trit not adopted envelope reporting fraction+median+worst koirig0.0"),
 "frameforge119": ("module", "media", "stage119 FrameForge joint 3^8 legal6561 geom81 forge pick3/9 mirror729 gap10 tunnel0/16000 shared-floor combined-load not applied forge2 settle1.0 stages4geom1 bundles64 blender compile64 arena untouched inference"),
 "frameforge122": ("module", "media", "stage122 FrameForge combined-load candidate floor-level bench-only 69 multisets settle exact combined target err0.0 overshoot1.036408 cap2.0 current pairs exactly half target fix NOT wired load sweep13 monotone exact rigid0 bounds6561/6561 margins129/175.5/123.5 soft-above-main13.0 defl11.0 arena untouched inference"),
 "desktop_ui119": ("JuniorOS", "os", "stage119 desktop ui parity refresh pages15 external0 cdn0 parity45/45 fallbacks pack118 ecosystem103 compile3988 cache ttl30 lock deepcopy registry28 mit single-file"),
 "desktop_ui123": ("JuniorOS", "os", "stage123 desktop ui parity refresh pages15 external0 cdn0 parity46/46 fallbacks pack120 ecosystem109 compile4030 cache ttl30 lock deepcopy registry28 mit single-file"),
 "sea_onset124": ("JuniorOS", "os", "stage124 sea onset refinement 288 runs onset6.65-6.70 capture72x4/64/59 monotone window center252.5 halfwidth160 drag-guard-extended one-step24 mixed600 terminal3600 dev0.0 koirig0.0"),
 "sea_mag119": ("JuniorOS", "os", "stage119 sea magnitude boundary 432 runs capture72/72/72/59/46/36/27/16/8 monotone onset6.5-6.75 window center250-252.5 halfwidth147.5-20 corridor245-260 koirig0.0"),
 "registry_parity119": ("JuniorOS", "os", "stage119 registry28/22 parity live head9dcb3c03 blobs unchanged since116 core exact catalog28v25+triad image lean6 full/suite26v23 JuniorGOOS vm bundle drift15 rebuilt converged453"),
 "registry_parity125": ("JuniorOS", "os", "stage125 registry28/22 parity live head23d6d8e7 blobs changed4 pin/lean/full/suite catalog unchanged core exact catalog28v25 image lean6 full/suite26v23 vm bundle converged453 drift0 image selftest PASS manifests held"),
 "parity_weight126": ("JuniorOS", "os", "stage126 parity trit weighting candidate bundle453 constant var0 discriminative none series116/119/125 13stable 6diverged deploy flips once stability pack energy13 loo abstain coverage1/3 no scorer mapping image delta uniform1865/1638 lean-set localized"),
 "sha_tag126": ("JuniorOS", "os", "stage126 unified sha tag close_256 prev|canonjson alias16 display-only arc_key content wallclock rejected legacy canonical_close 4 variants 15 sites cross-verify fails ledger126 parity tip a090bbc5"),
 "trit256": ("JuniorOS", "os", "stage126 trit256 rotary digest candidate behind sha_tag126 width162 gaia82hex fixed-point rope schedule gamma fold avalanche0.6677 ideal2/3 worstpos0.55 bias chi2 9.215 determinism exact chain1000 tamper collisions0 corpus5445 speed8710x hashlib c11 production non-crypto integrity tag"),
 "registry_parity127": ("JuniorOS", "os", "stage127 registry28/22 parity live headfd063094 blobs unchanged since125 core exact catalog28v25 image lean6 full/suite26v23 vm drift15 stale-bundle archived rebuilt converged453 drift0 fresh audit not stored image selftest PASS manifests held"),
 "plane_interp127": ("JuniorMCE", "os", "stage127 plane interpolation bitnet dataset schematic registry rope rotary q15 integer kernel horizon abstain gamma quant gaia i2s ms labelled tritpack tpk container dual-tag sha_tag126 trit256 flagstaff6 reconstruction probe-only train false"),
 "rope_ternary_embed128": ("JuniorMCE", "notes", "stage128 rope rotary ternary embedding inference projection q15 gamma requantize gate-320 tanimoto horizon abstain capability probe labelled skip parity exact dual-tag flagstaff6 candidate not default train false"),
 "jepa_pipe128": ("JuniorMCE", "os", "stage128 jepa inference pipe lambda0.5 main config gate121 nominal3/3 context encoder latent predictor planned-action horizon abstain overlay121 mount absent fixture mounted train false capability probe dual-tag flagstaff6 candidate not default"),
 "scorer_modern128": ("JuniorMCE", "os", "stage128 legacy scorer rating routing modernization key11dot-9ham gate-320 count-form 11a-29d-9s flip asymmetry dual-parity tanimoto exact fraction bit-plane popcount zero-fn energy window integer threshold routing contract inference pipes capability probe dual-tag flagstaff6 candidate not default legacy default"),
 "core_rigidity128": ("JuniorMCE", "os", "stage128 rigid core contract registry debloat auditor stdlib-only allowlist no-float no-wall-clock seal normalized close shape audit_date evidence capability probe train false single canonical_close svd guard archive never delete"),
 "naming_alignment128": ("JuniorMCE", "os", "stage128 canonical naming registry chronos land kingdom chronus superseded alias 22-ledger land sea landxsea partition mce mesh compute envelope 7 strands bare refused tri-pack casing kebab piece snake flagstaff6 vote keys lowercase canonical uppercase legacy-read close_256 discipline train false"),
 "inference_arch128": ("JuniorMCE", "os", "stage128 juniorllm inference dependency architecture graph typed edges feeds gates seals probes topological acyclic node contracts train false weights state candidate default evidence run-record schema jsonl integer milli microsecond normalized close capability probe c11 rungs"),
 "daily_audit119": ("JuniorMCE", "os", "stage119 daily audit slices10 complete9 drive_deploy audit-only mathforge close seal-nested pack118 guard v4 landed head e8da99c"),
 "scorer_mask119": ("JuniorMCE", "os", "stage119 scorer mask cumulative peaks frozen 116-118 mask111111 hottest kernel -100 delta-size saturation curve delta118-stage119 extras gate320 held pack118 guard v4 landed"),
 "pyto_network119": ("JuniorMCE", "vault", "stage119 Pyto Drive local-network alias nwnode domain-Network v01 gemini node ADF ARIMA aligned deep_search117 omni_legacy117 fetch false"),
 "night_audit119": ("JuniorMCE", "os", "stage119 night audit security wave scan720 clean legacy164 labelled listeners0 pack118 guard v4 landed archive703 clean scaling gops wall jepa sigreg no svd"),
 "corpus_ledger_feed": ("JuniorMCE", "os", "corpus custody ledger feed fit4657 heldout788 eval-only seed4 sealed registry32 mem-ledger protocol train false"),
 "corpus_refresh117": ("JuniorMCE", "os", "stage117 corpus refresh registry28 canonical5445 zero land sea goldend delta469 merged5914 at5 0.5144 vs hold0.5209 dilution-0.0065 candidate not adopted curated not retrieval strata-pin blocked"),
}
INFRA = {"core", "alignment_gate", "fieldcore", "stonefield", "indexing",
         "stellation", "koirig", "filters", "temporals", "actives",
         "rails", "harness", "pipelines", "packers", "converters",
         "ecosystem"}

def _package_modules():
    root = pathlib.Path(__file__).resolve().parent
    mods = set()
    for p in root.rglob("*.py"):
        if "__pycache__" in p.parts: continue
        rel = p.relative_to(root)
        if rel.name == "__init__.py":
            if len(rel.parts) > 1: mods.add(rel.parts[0])
        else:
            mods.add(rel.stem)
    return mods

def smoke():
    from . import filters, temporals, actives, rails, harness, pipelines
    from . import packers, converters
    t = temporals.Temporal()
    out = {
        "filters_gamma": filters.gamma_filter([-1.0, 0.0, 1.0], 1.0),
        "filters_drift_stop": filters.drift_stop([1, 2, 3], [1, 2, 3])["stop"],
        "temporals_step": t.step("smoke", lambda: 42),
        "actives_quant_locked_0800": actives.quant_locked("08:00"),
        "actives_quant_locked_1200": actives.quant_locked("12:00"),
        "actives_flow_blocked": actives.run_flow("f", "t", "08:00", True)["ok"],
        "rails_loopback": rails.loopback_ok("127.0.0.1"),
        "rails_wildcard_rejected": not rails.loopback_ok("0.0.0.0"),
        "rails_planes_total": sum(rails.PLANES.values()),
        "harness_ok": harness.run_slice("smoke", lambda: 1)["ok"],
        "pipelines_chain_valid": pipelines.run_pipeline([[1, -2, 3], [4, 5, -6]])["chain_valid"],
        "packers_dual": packers.pack_trits_dual([0, 1, -1, 0]),
        "converters_roundtrip": converters.ms_to_gaia(
            converters.gaia_to_ms("24", 4), 4),
    }
    out["ok"] = (out["filters_gamma"] == [-1, 0, 1]
                 and out["temporals_step"] == 42
                 and out["actives_quant_locked_0800"]
                 and not out["actives_quant_locked_1200"]
                 and not out["actives_flow_blocked"]
                 and out["rails_loopback"] and out["rails_wildcard_rejected"]
                 and out["rails_planes_total"] == 28
                 and out["harness_ok"] and out["pipelines_chain_valid"]
                 and out["packers_dual"] == {"gaia": "24", "ms": "49"}
                 and out["converters_roundtrip"] == "24")
    return out

def audit():
    mods = _package_modules()
    unmapped = sorted(mods - set(MODULE_MAP))
    missing = sorted(set(MODULE_MAP) - mods)
    root = pathlib.Path(__file__).resolve().parent
    bad = []
    for p in sorted(root.rglob("*.py")):
        if "__pycache__" in p.parts or p.name == "ecosystem.py": continue
        text = p.read_text(errors="ignore")
        # token scan: actual use, not doc mentions of forbidden things
        for pat, label in ((r"import\s+.*\bparquet\b|to_parquet|read_parquet", "parquet"),
                           (r"np\.linalg\.svd|numpy\.linalg\.svd|scipy.*svd", "svd_call"),
                           (r"bind\(\s*\(?\s*[\"']0\.0\.0\.0", "wildcard_bind"),
                           (r"model_pull[\"']?\s*[:=]\s*True", "model_pull_true")):
            if re.search(pat, text): bad.append(f"{p.name}:{label}")
    layers, planes = {}, {}
    for layer, plane, _ in MODULE_MAP.values():
        layers[layer] = layers.get(layer, 0) + 1
        planes[plane] = planes.get(plane, 0) + 1
    sm = smoke()
    ok = not unmapped and not missing and not bad and sm["ok"]
    return {"aligned": ok, "modules_on_disk": len(mods),
            "modules_mapped": len(MODULE_MAP), "unmapped": unmapped,
            "missing": missing, "forbidden_hits": bad,
            "layers": layers, "planes": planes,
            "inference_modules": len(MODULE_MAP) - len(INFRA),
            "infra_modules": sorted(INFRA), "smoke": sm}

def inference(prev="0" * 16):
    a = audit()
    note = (f"ecosystem align modules {a['modules_mapped']} layers "
            f"{a['layers']} unmapped {len(a['unmapped'])} smoke {a['smoke']['ok']}")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "audit": a,
            "module_map": {k: {"layer": v[0], "plane": v[1], "role": v[2]}
                           for k, v in sorted(MODULE_MAP.items())},
            "receipt": r, "close": r["close"]}

if __name__ == "__main__":
    import json, sys
    r = inference(); print(json.dumps(r, indent=1))
    sys.exit(0 if r["audit"]["aligned"] else 1)
