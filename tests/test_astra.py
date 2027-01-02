import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "goldend"))
import astra

ROW = [1000] * 32 + [-1000] * 32

def test_star_anchor_mask():
    r = list(ROW); r[0] = None
    s = astra.star("s0", r)
    assert s["ok"] and s["present_mask"][0] == 0
    assert s["anchor"]["cell"] == 1 and s["anchor"]["cells_read"] == 1
    assert s["alias"] == "JuniorBitNetFieldCore"

def test_absmean_deadband_tie_zero():
    q = astra.junior_absmean([750] * 32 + [250] * 32)
    assert q["trits"][0] == 1 and q["trits"][32] == 0  # 2*250*64 == sum tie
    q2 = astra.junior_absmean(ROW)
    assert q2["trits"][:32] == (1,) * 32
    assert q2["trits"][32:] == (-1,) * 32

def test_pack_gaia_ms():
    assert astra.pack([0, 1, -1, 0]) == bytes([0x24])
    assert astra.pack([0, 1, -1, 0], "ms") == bytes([0x49])
    assert astra.pack([3])["ok"] is False

def test_score_gate_tie_photon():
    # dot/ham engineered: key=-320 exactly -> margin 0 photon
    q = (1,) * 64; r = (0,) * 64
    s = astra.score(q, r)  # dot0 ham64 key-576 held
    assert s["class"] == "held" and s["margin"] == -256
    s2 = astra.score(q, q)
    assert s2["class"] == "etched" and s2["key"] == 704

def test_filter_edges_denominator():
    stars = [astra.star("a", ROW), astra.star("b", ROW),
             astra.star("c", [-v for v in ROW])]
    r = astra.constellation_filter(stars, ROW)
    assert r["denominator"] == 3 and r["counts"]["etched"] == 2
    assert r["counts"]["held"] == 1 and len(r["edges"]) == 1
    assert r["edges"][0]["weight"] == 64 and r["ring"] == "etched_ring"

def test_edge_absent_excluded():
    a = astra.star("a", [None] + ROW[1:])
    b = astra.star("b", ROW)
    e = astra.edge(a, b)
    assert e["joint"] == 63 and e["agree"] == 63

def test_phase_never_decides():
    a = astra.star("a", ROW, phase="x", species="y")
    b = astra.star("b", ROW, phase="z", species="w")
    ra = astra.constellation_filter([a], ROW)["results"][0]
    rb = astra.constellation_filter([b], ROW)["results"][0]
    assert ra["key"] == rb["key"] and ra["class"] == rb["class"]

def test_bare_mce_rope_refused():
    assert astra.mce_descriptor("mce")["ok"] is False
    assert astra.mce_descriptor("rope")["ok"] is False
    assert astra.mce_descriptor()["strands"] == 7
    assert astra.mcp_descriptor()["count"] == 13
    assert astra.mcp_descriptor()["server"] is False

def test_script_ops_and_refused():
    r = astra.script([{"op": "star", "id": "a", "row": ROW},
                      {"op": "filter", "query": ROW},
                      {"op": "ring"}, {"op": "status"},
                      {"op": "note", "note": "hi"}])
    assert r["ok"] and r["denominator"] == sum(r["counts"].values())
    assert len(r["receipts"]) == 5 and r["silent_deny"] == 0
    bad = astra.script([{"op": "train"}])
    assert bad["ok"] is False and bad["deny_logged"] is True
    assert astra.script([{"op": "status", "x": 1.5}])["ok"] is False

def test_bad_rows_deny_logged():
    before = len(astra.DENY_LOG)
    assert astra.star("x", [1] * 10)["ok"] is False
    assert astra.star("x", [True] * 64)["ok"] is False
    assert astra.star("x", [None] * 64)["ok"] is False
    assert len(astra.DENY_LOG) == before + 3

def test_descriptor_bounds():
    d = astra.descriptor()
    assert d["kind"] == "constellation_filter"
    assert d["registry"] == {"slots": 28, "pin_live": 22}
    assert d["planes"] == 6 and d["weights_absent"] is True
    assert d["alias"]["juniorastra_web3node"] == "pin:probe-only"

def test_bench_deterministic():
    a, b = astra.bench(), astra.bench()
    assert a == b and a["denominator"] == 400
    assert a["etched"] + a["photon"] + a["held"] == 400
    assert a["silent_deny"] == 0 and a["synthetic"] is True

if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print(name, "ok")
