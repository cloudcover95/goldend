# SPDX-License-Identifier: MIT
import unittest
from goldend.gep_channels import (CHANNELS, parse_channel, trit_signature,
    layout_for, channel_route, tail_len, evaluate, fitness, evolve,
    modernize, TERMINALS, FUNCS)

class TestGepChannels(unittest.TestCase):
    def test_channels_registry28(self):
        self.assertEqual(CHANNELS["fetch"]["slot"], 6)
        self.assertEqual(CHANNELS["memsys"]["slot"], 5)
        self.assertEqual(CHANNELS["omega"]["slot"], 7)
        self.assertEqual(CHANNELS["drive"]["slot"], 17)
        self.assertEqual(CHANNELS["agi"]["slot"], 15)
    def test_parse_formats(self):
        self.assertEqual(len(parse_channel("fetch", "jsonl", '{"a":1}\n{"a":2}')), 2)
        self.assertEqual(parse_channel("drive", "csv", "v\n1\n2")[1]["v"], "2")
        self.assertEqual(parse_channel("memsys", "toml", "a=1")[0]["a"], 1)
        self.assertTrue(parse_channel("agi", "binary", b"\x00\x01")[0]["opaque"])
    def test_parse_fail_closed(self):
        with self.assertRaises(ValueError): parse_channel("fetch", "csv", "a\n1")
        with self.assertRaises(ValueError): parse_channel("nope", "text", "x")
        with self.assertRaises(ValueError): parse_channel("fetch", "jsonl", "[1]")
    def test_signature_layout_route(self):
        sig = trit_signature([{"a": 1.0}, {"b": "x"}])
        self.assertEqual(len(sig["trits"]), 64)
        self.assertEqual(layout_for(0.3), "base243")
        self.assertEqual(layout_for(0.5), "bitcos")
        self.assertEqual(layout_for(0.9), "csr_ternary")
        self.assertEqual(layout_for(0.9, hot=True), "i2s_gaia")
        self.assertIn(channel_route(sig["trits"])["best"], CHANNELS)
    def test_gep_validity_tail(self):
        self.assertEqual(tail_len(6), 7)
        chrom = ["add", "mul", "x", "x"] + ["x"] * 9
        # head6: add(mul(x,x), x) expressed 5? BFS: add,mul,x,x,x
        val, expressed = evaluate(chrom, 6, 3.0)
        self.assertEqual(val, 12.0)
        with self.assertRaises(ValueError):
            evaluate(["add"] * 6 + ["add"] * 7, 6, 1.0)
    def test_gep_evolve_improves(self):
        samples = [(x / 4.0, 0.0, (x / 4.0) ** 2 + x / 4.0)
                   for x in range(-8, 9)]
        r = evolve(samples, gens=40)
        self.assertGreater(r["fitness"], -0.5)
        self.assertEqual(len(r["chromosome"]), 13)
    def test_modernize_gates(self):
        r = modernize()
        self.assertEqual(r["protocol"], "goldend-osai-omega/1")
        self.assertFalse(any(v for k, v in r["flags"].items()
                             if k != "svd_removed"))
        self.assertIn("clone not read", r["memsys_gate"])
        self.assertEqual(len(r["receipt"]["close_256"]), 64)

if __name__ == "__main__":
    unittest.main()
