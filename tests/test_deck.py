# SPDX-License-Identifier: MIT
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend.deck import Deck, clip, pack_wave, analog_ok, gate, infer, calendar_next, quant_locked

class TestDeck(unittest.TestCase):
    def test_clip_wave(self):
        self.assertEqual([clip(x) for x in (0.34,0.33,-0.34,0.0)],[1,0,-1,0])
        w=pack_wave(); self.assertEqual(w["n"],48); self.assertEqual(len(w["sha3"]),16)
        self.assertEqual(pack_wave()["sha3"],w["sha3"])  # deterministic
    def test_analog_gate(self):
        self.assertTrue(analog_ok(0.0,10_000.0)); self.assertTrue(analog_ok(5.0,1.0))
        self.assertFalse(analog_ok(99.0,10_000.0)); self.assertFalse(analog_ok(0.0,0.0))
        self.assertFalse(analog_ok(0.0,10_000.0,audio_vpp=3.0))
        self.assertFalse(analog_ok(0.0,10_000.0,sample_hz=44100))
        self.assertTrue(gate([True]*6)); self.assertFalse(gate([True]*5+[False]))
    def test_80cell_dual_pack(self):
        d=Deck(); self.assertEqual(d.pack()["i2s_hex"],"00"*20)
        self.assertEqual(d.pack()["i2s_hex_ms"],"55"*20)
        self.assertEqual([d.cycle(0) for _ in range(3)],[1,-1,0])
        p=d.seed_wave(); self.assertEqual(p["bytes"],20); self.assertEqual(p["pos"]+p["neg"]+p["zero"],80)
        self.assertNotEqual(p["i2s_hex"],p["i2s_hex_ms"])
    def test_gamma_calendar(self):
        d=Deck(); d.set_gamma("threshold",0.8); self.assertAlmostEqual(d.eff_threshold,0.4)
        self.assertEqual(calendar_next("07:30")["slot"],"FSD")
        self.assertTrue(quant_locked("08:00")); self.assertFalse(quant_locked("09:05"))
        self.assertEqual(calendar_next("23:00")["slot"],"QuantLock")
    def test_infer_receipt(self):
        d=Deck(); d.seed_wave(); r=infer(d)
        self.assertTrue(r["analog_ok"]); self.assertTrue(r["flagstaff"])
        self.assertEqual(r["receipt"]["votes_passed"],6)
        self.assertFalse(r["flags"]["model_pull"]); self.assertEqual(r["bind"],"127.0.0.1")
        self.assertFalse(infer(d,cv=99.0)["flagstaff"])

if __name__=="__main__": unittest.main()
