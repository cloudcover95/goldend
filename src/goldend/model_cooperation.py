# SPDX-License-Identifier: MIT
"""Model cooperation orientation (pack103).

External reference digested public 2026-12-27:
MiaAI-Lab/DeepSeek-V4.1-Flash-1214-2x-DGX-Sparks @1035d447,
Apache-2.0 recipe serving DeepSeek-V4.1-Flash-1214 EXL3 2.92bpw via
TensorFold TP=2 on 2x DGX Spark GB10 128GiB, OpenAI/Anthropic API.
All performance figures below are AUTHOR-MEASURED EXTERNAL, not
Phoenix-measured; no model pulled, no daemon contacted, no code copied.

JH orientation (existing rails, no parallel daemon):
 Track A  in-house ternary/JuniorLLM direction (4B target unproven,
          856k proxy measured) -- primary sovereign lane when ready.
 Track B  external local model cooperation (this profile class):
          operator-supplied weights, loopback endpoint only, plan
          label until Cloud gates hardware/weights/session policy.
 Track C  deterministic trit/kernel fallback. A/B never silently
          fall back to each other (constellation pack99); both
          degrade to C, labelled.
Layers: L0 security/sandbox, L1 envelope placement, L2 trit-pack
(EXL3 is an opaque external codec here, NOT a trit layout and no
conversion is claimed), L3 native identity/horizon inference.
Registry28/22 pin:live Land26/Sea27/goldend28. Goldend rate0.05,
127.0.0.1, flags false, watts_measured=false, no SVD.
"""
from __future__ import annotations
import hashlib, json, math
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from .constellation import assert_loopback, thermal_lane

SOURCE = {
 "repo": "MiaAI-Lab/DeepSeek-V4.1-Flash-1214-2x-DGX-Sparks",
 "url": "https://github.com/MiaAI-Lab/DeepSeek-V4.1-Flash-1214-2x-DGX-Sparks",
 "commit": "1035d447827b390a0c5e188dbb744d1b74265940",
 "license_recipe": "Apache-2.0", "visibility": "public",
 "read": "README full via public page 2026-12-27; code not executed/cloned",
}
EXTERNAL = {
 "model": "DeepSeek-V4.1-Flash-1214", "codec": "EXL3 mul1",
 "bpw": 2.92, "engine": "TensorFold dsv41-serve TP=2 + vision sidecar",
 "hardware": "2x DGX Spark GB10 sm_121 128GiB unified each, dual-rail 200GbE RoCEv2",
 "weights_gib_per_rank": 99, "checkpoint_gib": 198,
 "engram_download_gib": 189, "download_total_gib": 390,
 "disk_free_gib": {"head": 600, "worker": 300},
 "context_per_stream": 1048576, "pool_tokens": 1572864,
 "kv_bytes_per_token": 1790, "kv_gib_per_rank": 2.62,
 "parallel_default": 4, "free_ram_gib_per_spark": [7.8, 11.5],
 "api": ["openai_chat", "anthropic_messages", "tool_calling",
         "vision_50_images_video", "prediction_copy_drafting",
         "dspark_speculative"],
 "author_measured_external": {
   "decode_prose_t1_thinking_agg_tok_s": {1: 66.2, 2: 93.3, 3: 114.2, 4: 129.6},
   "decode_prose_per_stream_tok_s": {1: 66.2, 2: 48.3, 3: 40.0, 4: 35.6},
   "prefill_tok_s_2k_to_256k": [2985.4, 2327.9],
   "code_c1_tok_s": [86, 93], "structured_t0_tok_s": 131.6,
   "copy_drafting_t0_tok_s": 196.4, "copy_drafting_speedup": 2.07,
   "needle_8k_32k_128k": "3/3 PASS",
   "watts": None, "accuracy_suite": None},
 "conflicts_with_jh_doctrine": [
   "default HOST wildcard bind -> JH requires 127.0.0.1",
   "Docker-by-default runtime -> JH not default",
   "SESSION_DISK unencrypted prompt token IDs on NVMe -> JH requires "
   "RAM-only or encrypted/operator-custody session tier",
   "390GiB downloads -> model_pull=false, operator supplies weights",
   "EXPERT_TOPP=0.85 lossy backbone pruning -> label, never bit-exact",
   "raw DSML in content -> dispatch validated native tool_calls only"],
}
JH = {
 "registry": {"slots": 28, "pin_live": 22, "land": 26, "sea": 27,
              "goldend": 28, "composite": "slot=None pin:probe-only"},
 "track_a": {"name": "in-house ternary JuniorLLM", "target": "4B",
   "target_model_gib": 1.0316, "target_bw_ceiling_tok_s": 108.33,
   "target_gops_at_10_tok_s": 32.21, "proven": False,
   "proxy_params": 856160, "proxy_tok_s_measured": 398.7,
   "proxy_val_ppl": [1042.32, 181.45]},
 "layouts_bpw": {"base243": 1.60, "bitcos_z0.5": 1.50, "i2s": 2.00},
 "route_bar_dim64": 0.5007, "gate_key": -320,
}

def arithmetic():
    """Derived ratios only; unlike models/hardware, not a quality claim."""
    agg = EXTERNAL["author_measured_external"]["decode_prose_t1_thinking_agg_tok_s"]
    pool_b = EXTERNAL["pool_tokens"] * EXTERNAL["kv_bytes_per_token"]
    return {
     "exl3_vs_base243_bpw_ratio": round(EXTERNAL["bpw"] / 1.60, 4),
     "exl3_vs_bitcos_z0p5_bpw_ratio": round(EXTERNAL["bpw"] / 1.50, 4),
     "exl3_vs_i2s_bpw_ratio": round(EXTERNAL["bpw"] / 2.00, 4),
     "kv_pool_gib_check": round(pool_b / 2**30, 4),
     "decode_scaling_efficiency_c4": round(agg[4] / (4 * agg[1]), 4),
     "weights_vs_jh_4b_target_gib_ratio":
        round(198 / JH["track_a"]["target_model_gib"], 2),
     "note": "bpw/size ratios across unlike architectures; "
             "no tok/s, quality, or watts comparison is derivable"}

def kv_admission(prompt_tokens, max_tokens=32768, pool_tokens=1572864,
                 context=1048576, active_reserved_pages=0):
    """External pool paging arithmetic (256-token pages, +64 slack),
    reused as admission planning for any Track B endpoint."""
    for name, v in (("prompt_tokens", prompt_tokens),
                    ("max_tokens", max_tokens), ("pool_tokens", pool_tokens)):
        if not isinstance(v, int) or isinstance(v, bool) or v < 0:
            raise ValueError(f"{name} rejected, not repaired")
    if pool_tokens % 256:
        raise ValueError("pool_tokens must be divisible by 256")
    need_tokens = min(prompt_tokens + max_tokens + 64, context)
    pages = math.ceil(need_tokens / 256)
    pool_pages = pool_tokens // 256
    if pages > pool_pages:
        verdict = "refuse_exceeds_pool"
    elif active_reserved_pages + pages > pool_pages:
        verdict = "queue_until_active_finishes"
    else:
        verdict = "admit"
    return {"pages": pages, "pool_pages": pool_pages,
            "reserved_tokens": pages * 256, "verdict": verdict,
            "active_never_evicted": True}

def plan_cooperation(prompt_tokens=4096, max_tokens=4096, concurrency=1,
                     needs_vision=False, needs_long_context=False,
                     endpoint="http://127.0.0.1:8888/v1",
                     operator_weights_present=False,
                     session_disk="ram_only", temp_c=55.0,
                     battery_soc_pct=100.0, prev="0000000000000000"):
    """Deterministic cooperation plan. Contacts nothing.
    JH owns routing/context/legal/receipts; external model (Track B)
    is a gated teacher/long-context/vision lane; output returns
    through validated-tool + legal gate, never raw markup dispatch."""
    assert_loopback(endpoint)  # wildcard/non-loopback rejected
    if session_disk not in ("ram_only", "encrypted_operator_custody"):
        raise ValueError("unencrypted session disk rejected, not repaired")
    if concurrency < 1 or concurrency > 6:
        raise ValueError("concurrency outside planned 1..6 rejected")
    thermal = thermal_lane(temp_c, battery_soc_pct)
    adm = kv_admission(prompt_tokens, max_tokens)
    long_ctx = needs_long_context or prompt_tokens > 32768
    want_b = bool(needs_vision or long_ctx or prompt_tokens > 8192)
    gates = {
      "operator_weights_present": bool(operator_weights_present),
      "loopback_endpoint": True, "session_policy_ok": True,
      "model_pull_false": True, "thermal_not_survival":
        thermal != "SURVIVAL_TRACK_C", "kv_admitted":
        adm["verdict"] == "admit"}
    if want_b and all(gates.values()):
        lane, reason = "track_b_external_local", "vision/long-context gated lane"
    elif want_b:
        lane, reason = "track_c_deterministic_fallback", \
            "Track B gate closed; A/B no silent cross-fallback"
    else:
        lane, reason = "track_a_inhouse_or_c", \
            "short/native work stays sovereign; 4B unproven labelled"
    steps = [
      "L3 native dim64 route + horizon abstain (gate -320)",
      "MemSys full-index retrieval (curated != retrieval, pack78)",
      "context culler verbatim vault, prefix-stable (pack99)",
      f"lane={lane}",
      "validated native tool_calls only; raw markup never dispatched",
      "legal gate rejected-not-repaired; trit signature + close_256 receipt"]
    note = (f"model cooperation lane={lane} prompt={prompt_tokens} "
            f"conc={concurrency} kv={adm['verdict']} thermal={thermal}")
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
      "flags": {k: FLAGS[k] for k in ("mint", "socket", "fetch",
                "model_pull", "ue5_launch", "ml_kem")},
      "registry": JH["registry"], "lane": lane, "reason": reason,
      "gates": gates, "kv_admission": adm, "thermal_state": thermal,
      "endpoint": endpoint, "daemon_contacted": False,
      "model_pulled": False, "steps": steps,
      "receipt": gaia_receipt(note, prev=prev)}

def status():
    body = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
      "source": SOURCE, "external": EXTERNAL, "jh": JH,
      "arithmetic": arithmetic(),
      "rails": {"L0": "security profiles + sandbox seccomp",
        "L1": "envelope placement; DGX pair = gated fleet, not local default",
        "L2": "trit-pack base243/BITCOS/I2_S; EXL3 opaque external codec",
        "L3": "native identity + horizon abstain + Track A/B/C isolation"},
      "flags": {k: FLAGS[k] for k in ("mint", "socket", "fetch",
                "model_pull", "ue5_launch", "ml_kem")},
      "watts_measured": False, "daemon_contacted": False}
    body["close_256"] = hashlib.sha256(
        json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()
    body["close"] = body["close_256"][:16]
    return body

def inference(prev="0000000000000000"):
    p = plan_cooperation(prev=prev)
    return {"lane": p["lane"], "receipt": p["receipt"],
            "arithmetic": arithmetic(), "status_close": status()["close"]}
