# SPDX-License-Identifier: MIT
"""STARS constellation orchestrator (pack99): Pin MCE cross-module
execution graphs over the registry28 pin set.

Gemini STARS dev-ups RTF reviewed before run; corrections:
- Registry is 28 slots/22 pin:live (Cloud B), NOT draft 25/no-sea.
  Draft slot numbers were invented (Drive#13/Climbs#11/Stock#08/
  Omega#06/Web3#07/Coach#10); canonical catalog slots used here:
  JuniorHome1 BitNet-mlx2 JuniorCoach4 JuniorMemSys5 JuniorFetch6
  JuniorOmega7 JuniorClimbs9 JuniorStock10 web3node13
  JuniorDrive17 JuniorLand26 JuniorSea27 goldend28.
  JuniorLLM is companion overlay (no slot), JuniorSolana25
  archived-do-not-build, JuniorLandSea composite slot=None.
- No Ollama/bitnetd/i2sd daemon is contacted: Track B/A lanes are
  plan labels; execution here is Track C deterministic in-process.
  model_pull/socket/fetch/mint/ue5/ml_kem all false, loopback only.
- apply=False dry-run default; commit only on Flagstaff 6/6 AND
  apply=True, else LIFO rollback to pre-run snapshot byte-equal.
Filter rule: SKU match scores exact key once; no per-row variant
selection. Ternary never crypto key (security.py pack94).
"""
from __future__ import annotations
import copy, hashlib, json, math
from .core import PROTOCOL, RATE, BIND, FLAGS, junior_absmean, gaia_receipt
from .stars import prune_scan, pack_layout, energy

# canonical catalog/repos.json slots (registry28)
PINNED = {
 "JuniorHome": (1, "os", "pin:live"), "BitNet-mlx": (2, "os", "pin:live"),
 "FrameForge2D": (3, "media", "pin:live"),
 "JuniorCoach": (4, "vault", "pin:live"),
 "JuniorMemSys": (5, "notes", "pin:live"),
 "JuniorFetch": (6, "notes", "pin:live"),
 "JuniorOmega": (7, "cad", "pin:live"),
 "JuniorEngrTools": (8, "cad", "pin:live"),
 "JuniorClimbs": (9, "notes", "pin:live"),
 "JuniorStock": (10, "stock", "pin:live"),
 "JuniorQuant": (11, "stock", "pin:live"),
 "stocksnode": (12, "stock", "pin:live"),
 "web3node": (13, "vault", "pin:live"),
 "JuniorSOL": (14, "vault", "pin:live"),
 "AGI_SDK": (15, "os", "pin:live"),
 "JuniorAGI_SDK": (16, "os", "pin:live"),
 "JuniorDrive": (17, "cad", "pin:live"),
 "crispy-mouse": (18, "media", "pin:probe-only"),
 "JuniorPoker": (19, "notes", "pin:live"),
 "JuniorPython-Suite": (20, "os", "pin:live"),
 "JuniorPiPython": (21, "os", "pin:cooling"),
 "JuniorPiThon": (22, "os", "pin:cooling"),
 "FrameForge": (23, "media", "pin:gated"),
 "JuniorCloud": (24, "os", "pin:profile-do-not-build"),
 "JuniorSolana": (25, "vault", "pin:archived-do-not-build"),
 "JuniorLand": (26, "os", "pin:live"),
 "JuniorSea": (27, "os", "pin:live"),
 "goldend": (28, "os", "pin:live"),
}
OVERLAY = {"JuniorLLM": "companion_overlay_no_slot"}
FORBIDDEN_TOKENS = ("01_legal", "02_assets")
BINARY_OPAQUE_EXTS = frozenset(
    {".pdf", ".png", ".jpg", ".gguf", ".int8", ".bin", ".stl", ".step"})

# star_id, module, role, preferred_track, thermal_optional
CLIMBS_FREIGHT = (
 ("drive_bol_ingest", "JuniorDrive", "BOL sha256 binary_opaque guard", "track_c", False),
 ("omega_pallet_fit", "JuniorOmega", "pallet/bin fit scalar guard", "track_a", True),
 ("llm_slip_extract", "JuniorLLM", "vendor slip parse deterministic", "track_b", False),
 ("bitnet_sku_match", "BitNet-mlx", "I2_S SKU arena energy-bound match", "track_a", False),
 ("web3_stellation_gate", "web3node", "stellation/JEPA discrepancy gate", "track_a", False),
 ("stock_vendor_margin", "JuniorStock", "vendor cost drift paper-only", "track_c", False),
 ("climbs_pos_stock", "JuniorClimbs", "POS inventory staging/commit", "track_c", False),
 ("coach_ops_dispatch", "JuniorCoach", "bin task cards local JSONL-ready", "track_c", False),
 ("home_flagstaff_seal", "JuniorHome", "Flagstaff 6-vote close_256 seal", "track_c", False),
)
DRIVE_SCENEFORGE = (
 ("drive_lod_scaling", "JuniorDrive", "LOD trit scaling branch A/B/C", "track_c", False),
 ("omega_mesh_fit", "JuniorOmega", "mesh structural fit scalar guard", "track_a", True),
 ("sceneforge_mesh", "goldend", "SceneForge generative mesh legal gate", "track_c", False),
 ("frameforge_display", "FrameForge", "gated display emit slot23 pin:gated", "track_c", True),
 ("home_flagstaff_seal", "JuniorHome", "Flagstaff 6-vote close_256 seal", "track_c", False),
)
CONSTELLATIONS = {"constellation.climbs_freight_intake": CLIMBS_FREIGHT,
                  "constellation.drive_sceneforge": DRIVE_SCENEFORGE}

def list_constellations():
    return sorted(CONSTELLATIONS)

def plan_constellation_compute(constellation_id, temp_c=55.0,
                               battery_soc_pct=100.0, **kw):
    """Registry-visible plan; gated stars shed, never executed here."""
    mce = validate_pin_mce(constellation_id, temp_c, battery_soc_pct, **kw)
    for st in mce["stars"]:
        if "gated" in st["pin_status"]:
            st["assigned_lane"] = "gated_not_executed"; st["skipped"] = True
    return mce

def assert_clean_path(path):
    parts = [p for p in str(path).replace("\\", "/").lower().split("/") if p]
    if ".." in parts or any(t in parts for t in FORBIDDEN_TOKENS):
        raise ValueError(f"forbidden path rejected: {path}")
    return True

def assert_loopback(endpoint):
    low = str(endpoint).lower().strip()
    if "0.0.0.0" in low or not low.startswith(
            ("inproc://", "stdio://", "unix://", "vsock://",
             "http://127.0.0.1", "http://localhost")):
        raise ValueError(f"non-loopback endpoint rejected: {endpoint}")
    return True

def thermal_lane(temp_c=55.0, battery_soc_pct=100.0):
    if temp_c >= 84 or battery_soc_pct < 20:
        return "SURVIVAL_TRACK_C"
    if temp_c >= 72:
        return "THERMAL_GUARD_SHED_CAD"
    return "NOMINAL"

def validate_pin_mce(constellation_id="constellation.climbs_freight_intake",
                     temp_c=55.0, battery_soc_pct=100.0,
                     supports_track_a=True, supports_track_b=False):
    """Mesh pins + Compute lanes + Envelope. Track A/B never fall
    back to each other; both degrade to Track C deterministic."""
    if constellation_id not in CONSTELLATIONS:
        raise ValueError(f"unknown constellation {constellation_id}")
    thermal = thermal_lane(temp_c, battery_soc_pct)
    stars = []
    for star_id, module, role, track, optional in CONSTELLATIONS[constellation_id]:
        if module in OVERLAY:
            slot, plane, pin = None, "overlay", OVERLAY[module]
        elif module in PINNED:
            slot, plane, pin = PINNED[module]
            if "do-not-build" in pin:
                raise ValueError(f"do-not-build star rejected: {module}")
        else:
            raise ValueError(f"unpinned star rejected: {module}")
        skipped = optional and thermal != "NOMINAL"
        if skipped:
            lane = "shed_thermal_scalar_guard"
        elif track == "track_b":
            lane = ("track_b_plan_label_only" if thermal == "NOMINAL"
                    and supports_track_b else "track_c_deterministic_fallback")
        elif track == "track_a":
            lane = ("track_a_plan_label_only" if thermal != "SURVIVAL_TRACK_C"
                    and supports_track_a else "track_c_deterministic_fallback")
        else:
            lane = "track_c_deterministic"
        stars.append({"star_id": star_id, "module": module, "slot": slot,
                      "plane": plane, "pin_status": pin, "role": role,
                      "preferred_track": track, "assigned_lane": lane,
                      "skipped": skipped, "endpoint": "inproc://127.0.0.1"})
    return {"ok": True, "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": {k: FLAGS[k] for k in ("mint", "socket", "fetch",
                      "model_pull", "ue5_launch", "ml_kem")},
            "registry": {"slots": 28, "pin_live": 22,
                         "juniorlandsea_composite": "slot=None pin:probe-only"},
            "constellation_id": constellation_id, "thermal_state": thermal,
            "daemon_contacted": False, "stars": stars}

def text_trits(text, dim=64):
    """Byte-trigram fold -> junior_absmean trits (zero SVD)."""
    raw = str(text).lower().strip().encode()
    bins = [0.0] * dim
    if len(raw) < 3:
        for i, b in enumerate(raw):
            bins[b % dim] += 1.0 if i % 2 == 0 else -1.0
    else:
        for i in range(len(raw) - 2):
            h = hashlib.blake2b(raw[i:i + 3], digest_size=4).digest()
            bins[int.from_bytes(h[:2], "little") % dim] += \
                1.0 if h[2] & 1 else -1.0
    return junior_absmean(bins)["trits"]

def _seal(prev_256, star_id, payload):
    canon = json.dumps(payload, sort_keys=True,
                       separators=(",", ":"), default=str).encode()
    return hashlib.sha256(f"{prev_256}|{star_id}|".encode() + canon).hexdigest()

def run_climbs_freight(freight, catalog, vendor_ledger=None,
                       temp_c=55.0, battery_soc_pct=100.0,
                       apply=False, min_sku_dot=8, prev_close_256="0" * 64):
    """JuniorClimbs warehouse freight constellation, dry-run default.

    freight: {bol_file, pallet_volume_m3, warehouse_bin_capacity_m3,
              lines:[{vendor_id, sku_text, qty, unit_cost}],
              expected_lines:[...] (PO, optional)}
    catalog: {sku: {name, stock_count, unit_price}} mutated only on
    apply=True + Flagstaff 6/6; otherwise snapshot restored.
    """
    vendor_ledger = vendor_ledger if vendor_ledger is not None else {}
    mce = validate_pin_mce(temp_c=temp_c, battery_soc_pct=battery_soc_pct)
    lanes = {s["star_id"]: s for s in mce["stars"]}
    cat_snap, ven_snap = copy.deepcopy(catalog), copy.deepcopy(vendor_ledger)
    chain, hops = prev_close_256, []
    def hop(star, payload):
        nonlocal chain
        chain = _seal(chain, star, payload)
        hops.append({"star": star, "module": lanes[star]["module"],
                     "slot": lanes[star]["slot"],
                     "lane": lanes[star]["assigned_lane"],
                     "close_256": chain, "close": chain[:16]})
    # 1 Drive BOL
    bol = str(freight.get("bol_file", "vault/bol/incoming.json"))
    assert_clean_path(bol)
    ext = "." + bol.rsplit(".", 1)[-1].lower() if "." in bol else ""
    scorer = "binary_opaque" if ext in BINARY_OPAQUE_EXTS else "text_trigram"
    bol_sha = hashlib.sha256(json.dumps(
        freight, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    hop("drive_bol_ingest", {"bol_file": bol, "scorer_class": scorer,
                             "bol_sha256": bol_sha})
    # 2 Omega pallet fit (scalar guard when thermally shed)
    bin_fill = round(float(freight.get("pallet_volume_m3", 1.2)) /
                     max(0.1, float(freight.get("warehouse_bin_capacity_m3", 4.0))), 4)
    pallet_ok = bin_fill <= 1.0
    hop("omega_pallet_fit", {"bin_fill_ratio": bin_fill, "fit_ok": pallet_ok,
                             "skipped": lanes["omega_pallet_fit"]["skipped"]})
    # 3 deterministic slip extract (Track C; no daemon contacted)
    lines = []
    for ln in freight.get("lines", []):
        qty, cost = int(ln["qty"]), float(ln["unit_cost"])
        if qty < 0 or not math.isfinite(cost) or cost < 0:
            raise ValueError("non-finite/negative freight line rejected")
        lines.append({"vendor_id": str(ln["vendor_id"]),
                      "sku_text": str(ln["sku_text"]), "qty": qty,
                      "unit_cost": cost})
    hop("llm_slip_extract", {"lines": len(lines), "parser": "track_c_regex_free_typed"})
    # 4 SKU arena exact energy-bound match (0 false negatives)
    skus = sorted(catalog)
    rows = [text_trits(f"{s} {catalog[s].get('name', '')}") for s in skus]
    matches, total_pruned = [], 0
    for ln in lines:
        q = text_trits(ln["sku_text"])
        scan = prune_scan(q, rows, min_sku_dot)
        total_pruned += scan["pruned"]
        best = max(scan["kept"], key=lambda k: (k["key"], -k["idx"]), default=None)
        if best and best["dot"] >= min_sku_dot:
            matches.append({**ln, "sku": skus[best["idx"]],
                            "dot": best["dot"], "key": best["key"]})
        else:
            matches.append({**ln, "sku": None, "dot": None, "key": None})
    hop("bitnet_sku_match", {"matched": sum(1 for m in matches if m["sku"]),
                             "pruned": total_pruned, "arena_rows": len(rows)})
    # 5 stellation/JEPA discrepancy vs expected PO
    expected = freight.get("expected_lines") or lines
    exp_qty = sum(int(e["qty"]) for e in expected)
    got_qty = sum(m["qty"] for m in matches)
    qty_var = abs(got_qty - exp_qty) / max(1, exp_qty)
    unmatched = sum(1 for m in matches if not m["sku"]) / max(1, len(matches))
    exp_trits = text_trits(" ".join(
        f"{e.get('sku_text','')} {e['qty']}" for e in expected), 32)
    got_trits = text_trits(" ".join(
        f"{m['sku_text']} {m['qty']}" for m in matches), 32)
    ham = sum(1 for a, b in zip(exp_trits, got_trits) if a != b)
    jepa_drift = round(ham / (2 * 32), 4)  # L_JEPA = ham_pq/2D form
    cavity_shear = round(min(1.0, qty_var + unmatched), 4)
    quarantine = cavity_shear > 0.85 or jepa_drift > 0.25 or not pallet_ok
    verdict = "CAVITY_QUARANTINE" if quarantine else (
        "CHIRAL_DRIFT" if qty_var > 0.10 else "BOUND_CONVERGENT")
    hop("web3_stellation_gate", {"verdict": verdict, "jepa_drift": jepa_drift,
                                 "cavity_shear": cavity_shear})
    # 6 vendor margin paper-only
    cost_total = round(sum(m["qty"] * m["unit_cost"] for m in matches), 2)
    hop("stock_vendor_margin", {"cost_total": cost_total, "paper_only": True,
                                "broker_dispatch": False})
    # 7 POS staging (mutate copies; commit decided by Flagstaff)
    staged = copy.deepcopy(catalog)
    for m in matches:
        if m["sku"]:
            staged[m["sku"]]["stock_count"] = \
                int(staged[m["sku"]].get("stock_count", 0)) + m["qty"]
    hop("climbs_pos_stock", {"staged_skus": sorted(
        {m["sku"] for m in matches if m["sku"]}), "apply": apply})
    # 8 coach task cards
    cards = [{"bin_task": f"stock {m['qty']} x {m['sku']}"}
             for m in matches if m["sku"]]
    if quarantine:
        cards.append({"alert": "quarantined freight shortage review"})
    hop("coach_ops_dispatch", {"cards": len(cards), "external_notify": False})
    # 9 Flagstaff 6-vote AND
    votes = {"pin_valid": mce["ok"], "envelope_safe": pallet_ok,
             "trit_parity": all(m["sku"] for m in matches) if matches else False,
             "stellation_bound": not quarantine,
             "vendor_policy": cost_total >= 0,
             "ledger_chain": len(chain) == 64}
    flagstaff = all(votes.values()) and len(votes) == 6
    committed = bool(apply and flagstaff)
    if committed:
        catalog.clear(); catalog.update(staged)
        for m in matches:
            vendor_ledger[m["vendor_id"]] = {
                "last_cost_total": cost_total, "close_256": chain}
    else:  # LIFO rollback: restore snapshots byte-equal
        catalog.clear(); catalog.update(cat_snap)
        vendor_ledger.clear(); vendor_ledger.update(ven_snap)
    hop("home_flagstaff_seal", {"votes": votes, "flagstaff_pass": flagstaff,
                                "committed": committed})
    telemetry = pack_layout(got_trits)
    receipt = gaia_receipt(
        "constellation climbs freight intake registry28 flagstaff seal",
        chain[:16], chain[:32], prev_256=chain,
        security_profile="local_loopback")
    return {"ok": flagstaff, "protocol": PROTOCOL, "rate": RATE,
            "bind": BIND, "constellation_id": mce["constellation_id"],
            "thermal_state": mce["thermal_state"], "verdict": verdict,
            "jepa_drift": jepa_drift, "cavity_shear": cavity_shear,
            "qty_variance": round(qty_var, 4), "matches": matches,
            "pruned_total": total_pruned, "cost_total": cost_total,
            "cards": cards, "votes": votes, "flagstaff_pass": flagstaff,
            "apply": apply, "committed": committed,
            "rolled_back": not committed, "hops": hops,
            "close_256": chain, "close": chain[:16],
            "telemetry_layout": {k: telemetry[k] for k in
                                 ("format", "bytes", "actual_bpw")},
            "receipt": receipt, "watts_measured": False,
            "daemon_contacted": False}

def constellation_status(prev="0" * 16):
    mce = validate_pin_mce()
    r = gaia_receipt("stars constellation pin mce registry28 climbs freight",
                     prev, hashlib.sha256(b"constellation").hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "constellations": sorted(CONSTELLATIONS), "mce": mce,
            "receipt": r, "close": r["close"], "watts_measured": False}

def inference(prev="0" * 16):
    return constellation_status(prev)

if __name__ == "__main__":
    import json as _j, sys
    print(_j.dumps(constellation_status(), indent=1)); sys.exit(0)
