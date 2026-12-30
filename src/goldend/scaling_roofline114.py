# SPDX-License-Identifier: MIT
"""Pack114 scaling roofline: theoretical footprints, host ceilings,
shard lower bounds, training-memory contrast, diversification map.

Everything here is arithmetic on nominal parameter counts and stated
host bandwidth/capacity inputs: theoretical_unmeasured, batch-1 decode,
full I2_S weight read per token. No host was benchmarked for this
module (watts_measured=false, m4_claimed=false); the efficiency band
0.45-0.60 is an assumed derating of the bandwidth ceiling, not a
measurement. The wall at scale is kernel GOPS, not residency: hitting
the BW ceiling needs params x tok/s add/sub ops, i.e. 4 x BW_GBs GOPS
at I2_S 0.25 B/param, independent of model size.

Units: GB = 1e9 bytes throughout (host BW is GB/s, so roofline
tok/s = BW_GBs / I2S_GB exactly). Registry28/22: Land26 Sea27
goldend28 pin:live; JuniorLandSea composite slot=None probe-only.
Protocol goldend-osai-omega/1, rate0.05, loopback, flags false.
"""
from __future__ import annotations
import hashlib, math
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt
from .protocol_training113 import BAR, EXACT_SLICE1, PACK86_SIGN_SOFT

# Nominal parameter counts (theoretical, not a named model's count).
SCALES = {"6M": 6_000_000, "4B": 4_000_000_000, "12B": 12_000_000_000,
          "24B": 24_000_000_000, "32B": 32_000_000_000,
          "128B": 128_000_000_000}

BITCOS_Z = 0.515                      # assumed zero fraction
CANONICAL_BASE243_BPW = 1.6           # 5 trits/byte, 8/5 exact
TQ1_APPROX_BPW = 1.69                 # labelled approx, NOT canonical
FORMATS_BPW = {"fp16": 16.0, "i2s": 2.0,
               "tq1_base243_approx": TQ1_APPROX_BPW,
               "base243_canonical": CANONICAL_BASE243_BPW,
               "bitcos": 2.0 - BITCOS_Z}   # bitmap+sign: 2-z bpw

# Approx geometry for the KV/head resident add-on ONLY; nominal params
# above govern every footprint. 6M-24B reuse scaling.py config geometry;
# 32B/128B are assumed round geometry, not a named model.
APPROX_GEOMETRY = {
 "6M":   {"layers": 12, "kv_dim": 64,   "vocab": 4096,  "dim": 192},
 "4B":   {"layers": 32, "kv_dim": 1024, "vocab": 32768, "dim": 3072},
 "12B":  {"layers": 44, "kv_dim": 1024, "vocab": 32768, "dim": 5120},
 "24B":  {"layers": 52, "kv_dim": 1024, "vocab": 32768, "dim": 6656},
 "32B":  {"layers": 64, "kv_dim": 1024, "vocab": 32768, "dim": 6144},
 "128B": {"layers": 80, "kv_dim": 2048, "vocab": 32768, "dim": 12288},
}
KV_CTX = 8192
KV_BYTES_PER_ELEM = 1.0   # q8 approx, scale overhead excluded, labelled

# Stated host inputs (theoretical): bandwidth GB/s, capacity GB
# (RAM or VRAM/unified as given; usable fraction not derated).
HOSTS = {
 "RPi5":     {"bw_gbs": 14.0,  "ram_gb": 16.0},
 "RK3588":   {"bw_gbs": 16.0,  "ram_gb": 32.0},
 "Orin":     {"bw_gbs": 102.0, "ram_gb": 8.0},
 "RTX3060Ti": {"bw_gbs": 448.0, "ram_gb": 8.0},
 "M4":       {"bw_gbs": 120.0, "ram_gb": 16.0},
 "M4Max":    {"bw_gbs": 546.0, "ram_gb": 128.0},
 "M4Ultra":  {"bw_gbs": 800.0, "ram_gb": 192.0},
 "Panther":  {"bw_gbs": 150.0, "ram_gb": 128.0},
}
EFFICIENCY_BAND = (0.45, 0.60)   # assumed derating, unmeasured
QAT_BYTES_PER_PARAM = 16.0       # fp32 master4+Adam m4+v4+fp16 w2+grad2

def _scale(label):
    if label not in SCALES:
        raise ValueError(f"unknown scale {label!r} rejected, not repaired")
    return SCALES[label]

def _host(name):
    if name not in HOSTS:
        raise ValueError(f"unknown host {name!r} rejected, not repaired")
    return HOSTS[name]

def _positive(x, name):
    if not isinstance(x, (int, float)) or not math.isfinite(x) or x <= 0:
        raise ValueError(f"{name} must be positive finite, rejected")
    return float(x)

def footprint_params(params, bpw):
    """GB for params at bpw bits/param. Exact nominal arithmetic."""
    return round(_positive(params, "params") * _positive(bpw, "bpw")
                 / 8.0 / 1e9, 6)

def footprint(label):
    n = _scale(label)
    return {"label": label, "params": n,
            "gb": {f: footprint_params(n, bpw)
                   for f, bpw in FORMATS_BPW.items()},
            "bpw": dict(FORMATS_BPW),
            "bitcos_z": BITCOS_Z,
            "tq1_label": "1.69bpw approx; canonical base243 is 1.6bpw",
            "basis": "nominal params, theoretical_unmeasured"}

def footprints():
    return {label: footprint(label) for label in SCALES}

def resident(label):
    """I2_S weights + 8K KV (q8 approx) + FP16 head, approx labelled.

    Head is added on top of nominal I2_S; if the nominal count already
    includes a tied head this overstates by that head's I2_S share.
    Runtime/OS/activations excluded: a lower-bound resident figure."""
    n, g = _scale(label), APPROX_GEOMETRY[label]
    i2s = footprint_params(n, FORMATS_BPW["i2s"])
    kv = round(2 * g["layers"] * g["kv_dim"] * KV_CTX
               * KV_BYTES_PER_ELEM / 1e9, 6)
    head = round(g["vocab"] * g["dim"] * 2 / 1e9, 6)
    return {"label": label, "params": n, "i2s_gb": i2s,
            "kv8k_gb_approx": kv, "head_fp16_gb_approx": head,
            "resident_gb_approx": round(i2s + kv + head, 6),
            "approx_geometry": dict(g), "kv_ctx": KV_CTX,
            "label_approx": "KV q8/head FP16 on approx geometry; "
                            "runtime excluded, lower bound"}

def training_memory(label, lora_rank=16, lora_target_modules=2):
    """Full QAT 16 B/param vs frozen-base LoRA, approx labelled.

    Frozen LoRA: I2_S base resident (weights+KV8K+head approx) plus
    adapter train state at the same 16 B/trainable-param; trainable
    params approx 2*rank*dim*layers*target_modules. Activations and
    optimizer implementation variance excluded both sides."""
    n, g = _scale(label), APPROX_GEOMETRY[label]
    if not isinstance(lora_rank, int) or lora_rank <= 0:
        raise ValueError("lora_rank must be positive int, rejected")
    if not isinstance(lora_target_modules, int) or lora_target_modules <= 0:
        raise ValueError("lora_target_modules must be positive int, rejected")
    qat_gb = round(n * QAT_BYTES_PER_PARAM / 1e9, 6)
    trainable = 2 * lora_rank * g["dim"] * g["layers"] * lora_target_modules
    adapter_gb = round(trainable * QAT_BYTES_PER_PARAM / 1e9, 6)
    base = resident(label)["resident_gb_approx"]
    frozen_gb = round(base + adapter_gb, 6)
    return {"label": label, "params": n,
            "qat_full_gb": qat_gb,
            "qat_bytes_per_param": QAT_BYTES_PER_PARAM,
            "qat_breakdown": "fp32 master4 + Adam m4 + v4 + fp16 w2 + grad2",
            "lora_rank": lora_rank,
            "lora_target_modules": lora_target_modules,
            "lora_trainable_params_approx": trainable,
            "lora_adapter_train_gb_approx": adapter_gb,
            "frozen_base_resident_gb_approx": base,
            "frozen_lora_total_gb_approx": frozen_gb,
            "qat_over_frozen_lora_ratio": round(qat_gb / frozen_gb, 4),
            "basis": "approx labelled; activations excluded"}

def roofline(host, label):
    """BW ceiling tok/s = BW_GBs / I2S_GB, efficiency-band derating,
    and the GOPS wall: 1 add/sub op per param per token approx."""
    h, n = _host(host), _scale(label)
    i2s_gb = footprint_params(n, FORMATS_BPW["i2s"])
    ceiling = h["bw_gbs"] / i2s_gb
    lo, hi = EFFICIENCY_BAND
    return {"host": host, "label": label, "bw_gbs": h["bw_gbs"],
            "ram_gb": h["ram_gb"], "i2s_gb": i2s_gb,
            "ceiling_tok_s": round(ceiling, 4),
            "efficiency_band": [lo, hi],
            "band_tok_s": [round(ceiling * lo, 4), round(ceiling * hi, 4)],
            "gops_required_at_ceiling": round(n * ceiling / 1e9, 4),
            "gops_for_10_tok_s": round(n * 10 / 1e9, 4),
            "gops_wall_note": "BW ceiling needs 4xBW_GBs GOPS at I2_S "
                              "0.25B/param; kernel GOPS, not residency, "
                              "is the wall when compute < that",
            "basis": "theoretical_unmeasured batch1 full-weight-read",
            "watts_measured": False, "m4_claimed": False}

def roofline_table():
    return {host: {label: roofline(host, label) for label in SCALES}
            for host in HOSTS}

def shard_count(resident_gb, ram_gb):
    """Lower-bound shards = ceil(resident / RAM); 1 = fits one host.
    OS/runtime/fragmentation excluded, so real counts can only rise."""
    return math.ceil(_positive(resident_gb, "resident_gb")
                     / _positive(ram_gb, "ram_gb"))

def shards(label):
    r = resident(label)
    return {"label": label, "resident_gb_approx": r["resident_gb_approx"],
            "shards_by_host": {host: shard_count(r["resident_gb_approx"],
                                                 h["ram_gb"])
                               for host, h in HOSTS.items()},
            "basis": "ceil(resident_approx/RAM) lower bound"}

def diversification_map():
    """Placement diversification: host/shard choice is orthogonal to
    registry governance; no slot or pin moves with scale."""
    return {
     "registry": {"slots": 28, "pin_live": 22,
                  "land_slot": 26, "sea_slot": 27, "goldend_slot": 28},
     "kernel": {"c11": "optional accelerator, parity-exact, not required",
                "python": "thin shell; native hot path where present",
                "gops_wall": "kernel throughput gates roofline, see roofline()"},
     "mcp": {"read_only": True, "write_tools": []},
     "goldend": {"slot": 28, "pin": "live", "protocol": PROTOCOL,
                 "rate": RATE, "bind": BIND, "flags": dict(FLAGS)},
     "land": {"slot": 26, "pin": "live", "layers": ["L0", "L1"],
              "surface": "JuniorLand Touring"},
     "sea": {"slot": 27, "pin": "live", "layers": ["L0", "L1-optional"],
             "surface": "SeaCraft"},
     "composite_landsea": {"slot": None, "pin": "probe-only"},
     "note": "Sea is a main kernel filter surface; compute placement "
             "is not registry governance",
    }

def slice1_correction():
    """Exact Slice1 correction of record (protocol_training113)."""
    return {"slice1_exact": EXACT_SLICE1, "bar_base64": BAR,
            "pack86_sign_centroid": PACK86_SIGN_SOFT,
            "pack86_sign_centroid_falsified_not_exact": True,
            "epochs_adopted": 1,
            "one_epoch_candidate": True,
            "routing_default": False,
            "verdict": "exact 0.5588 vs bar 0.5007; pack86 0.4908 was "
                       "sign-centroid, not exact Slice1; one epoch is "
                       "a candidate, not a routing default"}

def scaling_roofline_status():
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "ecosystem_modules": 65,
            "registry": {"slots": 28, "pin_live": 22, "land_slot": 26,
                         "sea_slot": 27, "goldend_slot": 28,
                         "composite_slot": None,
                         "composite_pin": "probe-only"},
            "scales": list(SCALES), "hosts": list(HOSTS),
            "efficiency_band": list(EFFICIENCY_BAND),
            "basis": "theoretical_unmeasured",
            "watts_measured": False, "m4_claimed": False,
            "slice1": slice1_correction()}

def inference(prev="0" * 16):
    s = scaling_roofline_status()
    note = (f"scaling_roofline114 ecosystem65 scales {','.join(SCALES)} "
            f"hosts {len(HOSTS)} band {EFFICIENCY_BAND[0]}-{EFFICIENCY_BAND[1]} "
            f"theoretical_unmeasured slice1 {EXACT_SLICE1} vs {BAR}")
    r = gaia_receipt(note, prev, hashlib.sha256(note.encode()).hexdigest()[:32])
    return {**s, "footprints": footprints(),
            "resident": {label: resident(label) for label in SCALES},
            "training_memory": {label: training_memory(label)
                                for label in SCALES},
            "roofline": roofline_table(),
            "shards": {label: shards(label) for label in SCALES},
            "diversification": diversification_map(),
            "receipt": r, "close": r["close"], "close_256": r["close_256"]}

if __name__ == "__main__":
    import json
    print(json.dumps(scaling_roofline_status(), indent=1))
