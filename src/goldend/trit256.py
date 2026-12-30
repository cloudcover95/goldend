# SPDX-License-Identifier: MIT
"""Stage126: trit256, trit-native 256-bit tag/close primitive,
codified as a candidate behind the sha_tag126 unified tag function.

Cloud 2026-12-30: "might have to drop sha256 on main for ROPE
rotary trit256 compiler". Architecture: bench/SHA_ARCHITECTURE126.md.
Prototype + measurements: bench/trit256_bench.py,
bench/results/trit256.json, bench/TRIT256_STAGE.md. Standing tests:
goldend/tests/test_trit256.py (bench/test_trit256.py is the
bench-side twin). Candidate only: nothing here is wired as a
default anywhere; adoption is Cloud's call. Cross-boundary surfaces
(fleet bundle HMAC anchor, Drive verification) keep sha256
regardless.

HONEST LABEL: non-cryptographic integrity-tag candidate. Measured
(bench, x86 host): avalanche mean trit-change 0.6677 = the trit
ideal 2/3 (uniform output trits change with probability 2/3 by
construction; 0.5 is the bit ideal), worst position 0.55 over 200
single-trit flips; bias chi-square 9.215 vs crit 13.816 (df=2,
corpus5445-derived inputs); determinism exact across processes;
1000-link chain verifies, tamper detected; 0 collisions on
corpus5445; pure-Python speed 8710x hashlib sha256 (6.3ms vs
0.72us per 128-byte tag input) -- the compiled C11 kernel is the
production form, not this module. Preimage and collision
resistance against an adversary are NOT proven and NOT claimed.

Design:
- Width 162 trits. 162 * log2(3) = 256.8 bits of capacity, the
  smallest trit width covering 256 bits. Stored gaia I2_S packed
  (core pack_i2s_hex, 2 bits/trit) = 41 bytes / 82 hex.
  alias16 = digest_hex[:16], display only, never chain identity.
- State: one 162-trit vector. Sponge absorption: each input byte
  expands injectively to 6 base-3 trits (3^5=243 < 256 <= 3^6),
  length appended in trits (domain separation), blocks of 162
  trits added balanced-ternary (mod 3) into the state.
- Mixing rounds (position-dependent rotary pair rotations,
  quantized to trits): consecutive lane pairs rotate by a
  fixed-point RoPE angle. Angle schedule derived from
  rope_rotary121 (base 10000, theta_j = pos * base^(-2j/162)):
  per-pair step ANGLE_STEP_Q16[j] is that schedule at pos=9973
  (chosen so the tail pair, base^(-160/162) ~= 1.1e-4, still
  sweeps O(1) radian over rounds), in units of 2pi/65536.
  Round r angle = step * (r+1), integer accumulation; cos/sin
  from the embedded Q8 table COS_Q8 (sin = cos shifted a quarter
  turn). NO float anywhere in the digest path: tables are integer
  literals, all arithmetic is integer. The tables were generated
  offline from the schedule above; regeneration formula is in
  bench/TRIT256_STAGE.md.
- Gamma fold each round: rotated pair values (small ints) are
  quantized back to trits at the junior_absmean threshold
  |v| > 0.5 * gamma, gamma = mean|v| over the state, computed
  in integers (2*162*|v| > sum|v|). This is the global
  nonlinearity: the threshold depends on the whole state.
- Round constants injected balanced-ternary from the angle steps;
  stride shuffle (strides 65/37/101/53, all coprime to 162) and
  alternate pairing shift recombine pairs; feedforward adds the
  pre-round state back (without it the gamma fold contracts and
  single-bit differences die: measured avalanche 0.55 with
  identical-output flips, vs 0.668 with feedforward).
- Schedule: 8 rounds per absorbed block, 32 final rounds.

Interface parity with sha_tag126: close(prev, body) over
prev + "|" + canonical_json(body), wall-clock keys rejected
(fail-closed, via sha_tag126), alias16 rejected as prev.

Stdlib only. No network, no server, no SVD. Protocol
goldend-osai-omega/1, rate 0.05, loopback; flags mint/socket/fetch/
model_pull/ue5_launch/ml_kem/train all false.
"""
from .core import pack_i2s_hex, unpack_trits
from .sha_tag126 import canonical_json, _reject_wall_clock

NAMES = {
    "module": "trit256",
    "digest": "162-trit state, gaia I2_S packed 82 hex / 41 bytes, 256.8 bits capacity",
    "alias16": "display/index prefix digest[:16]; never chain identity",
    "close": "sha_tag126-shaped close(prev, body) over prev|canonical_json(body)",
    "genesis": "82 zero hex; legacy 64-hex sha256 prev accepted for migration",
    "angle_schedule": "fixed-point RoPE from rope_rotary121 (base 10000, pos 9973, Q16 steps, Q8 cos table)",
    "gamma_fold": "junior_absmean threshold |v| > 0.5*gamma, integer form 2*162*|v| > sum|v|",
}

INVARIANTS = (
    "non-cryptographic integrity-tag candidate; preimage/collision resistance NOT claimed",
    "no float in the digest path (integer tables, integer arithmetic)",
    "alias16 display-only, never accepted as prev / chain identity",
    "no wall-clock field inside a sealed body (fail-closed, via sha_tag126)",
    "candidate only: not wired as a default; cross-boundary surfaces keep sha256",
    "deterministic rerun reproduces digests exactly",
)

WIDTH = 162
PAIRS = 81
ROUNDS_PER_BLOCK = 8
FINAL_ROUNDS = 32
STRIDES = (65, 37, 101, 53)
GENESIS = "0" * 82

ANGLE_STEP_Q16 = (
    16531, 42741, 25457, 32128, 13011, 61830, 21218, 5826, 8039,
    28107, 7759, 26060, 36593, 63464, 4163, 22296, 22872, 45140,
    99, 63417, 19795, 49160, 5550, 6751, 40901, 31879, 35774,
    44153, 49491, 45070, 24896, 49153, 47531, 15766, 15591, 43611,
    31258, 41365, 5982, 54025, 52500, 65227, 25137, 61937, 43333,
    33772, 32283, 37998, 50143, 2490, 25495, 53071, 19192, 54489,
    27501, 3413, 47451, 28263, 11137, 61389, 47747, 35571, 24704,
    15005, 6348, 64158, 57262, 51107, 45614, 40712, 36336, 32430,
    28945, 25834, 23057, 20579, 18367, 16393, 14631, 13058, 11655,
)

COS_Q8 = (
    256, 256, 256, 255, 255, 254, 253, 252, 251, 250, 248, 247,
    245, 243, 241, 239, 237, 234, 231, 229, 226, 223, 220, 216,
    213, 209, 206, 202, 198, 194, 190, 185, 181, 177, 172, 167,
    162, 157, 152, 147, 142, 137, 132, 126, 121, 115, 109, 104,
    98, 92, 86, 80, 74, 68, 62, 56, 50, 44, 38, 31,
    25, 19, 13, 6, 0, -6, -13, -19, -25, -31, -38, -44,
    -50, -56, -62, -68, -74, -80, -86, -92, -98, -104, -109, -115,
    -121, -126, -132, -137, -142, -147, -152, -157, -162, -167, -172, -177,
    -181, -185, -190, -194, -198, -202, -206, -209, -213, -216, -220, -223,
    -226, -229, -231, -234, -237, -239, -241, -243, -245, -247, -248, -250,
    -251, -252, -253, -254, -255, -255, -256, -256, -256, -256, -256, -255,
    -255, -254, -253, -252, -251, -250, -248, -247, -245, -243, -241, -239,
    -237, -234, -231, -229, -226, -223, -220, -216, -213, -209, -206, -202,
    -198, -194, -190, -185, -181, -177, -172, -167, -162, -157, -152, -147,
    -142, -137, -132, -126, -121, -115, -109, -104, -98, -92, -86, -80,
    -74, -68, -62, -56, -50, -44, -38, -31, -25, -19, -13, -6,
    0, 6, 13, 19, 25, 31, 38, 44, 50, 56, 62, 68,
    74, 80, 86, 92, 98, 104, 109, 115, 121, 126, 132, 137,
    142, 147, 152, 157, 162, 167, 172, 177, 181, 185, 190, 194,
    198, 202, 206, 209, 213, 216, 220, 223, 226, 229, 231, 234,
    237, 239, 241, 243, 245, 247, 248, 250, 251, 252, 253, 254,
    255, 255, 256, 256,
)

_BYTE_TRITS = tuple(
    tuple(((b // (3 ** k)) % 3) - 1 for k in range(6)) for b in range(256)
)

_ROUND_CACHE = {}


def _round_tables(r):
    """Precomputed (cos, sin, const_even, const_odd, perm) for round r."""
    t = _ROUND_CACHE.get(r)
    if t is None:
        cos, sin, ce, co = [], [], [], []
        for j in range(PAIRS):
            idx = ((ANGLE_STEP_Q16[j] * (r + 1)) & 0xFFFF) >> 8
            cos.append(COS_Q8[idx])
            sin.append(COS_Q8[(idx - 64) % 256])
            step = ((ANGLE_STEP_Q16[j] * (r + 1)) & 0xFFFF) >> 13
            ce.append((step % 3) - 1)
            co.append(((step // 3) % 3) - 1)
        stride = STRIDES[r % 4]
        perm = [(i * stride + r * 17) % WIDTH for i in range(WIDTH)]
        t = (cos, sin, ce, co, perm)
        _ROUND_CACHE[r] = t
    return t


def _add3_vec(a, b):
    return [t - 3 if (t := x + y) > 1 else t + 3 if t < -1 else t
            for x, y in zip(a, b)]


def _rounds(state, count, r0=0, feedforward=True):
    s = list(state)
    for r in range(r0, r0 + count):
        old = s
        if r % 2 == 1:
            s = s[1:] + s[:1]
        cos, sin, ce, co, perm = _round_tables(r)
        ev, od = s[0::2], s[1::2]
        ue = [x * c - y * sn for x, y, c, sn in zip(ev, od, cos, sin)]
        uo = [x * sn + y * c for x, y, c, sn in zip(ev, od, cos, sin)]
        sa = sum(map(abs, ue)) + sum(map(abs, uo))
        # gamma fold, integer form: |v| > 0.5*mean|v| <=> 2*W*|v| > sa
        qe = [(1 if v > 0 else -1) if 2 * WIDTH * abs(v) > sa else 0
              for v in ue]
        qo = [(1 if v > 0 else -1) if 2 * WIDTH * abs(v) > sa else 0
              for v in uo]
        qe = _add3_vec(qe, ce)
        qo = _add3_vec(qo, co)
        s = [0] * WIDTH
        s[0::2] = qe
        s[1::2] = qo
        s = [s[i] for i in perm]
        if feedforward:
            s = _add3_vec(s, old)
    return s


def _absorb_trits(data):
    trits = []
    for b in data:
        trits.extend(_BYTE_TRITS[b])
    length = len(data)
    for _ in range(6):
        trits.append((length % 3) - 1)
        length //= 3
    while len(trits) % WIDTH:
        trits.append(0)
    return trits


def trit256_digest(data, rounds_per_block=ROUNDS_PER_BLOCK,
                   final_rounds=FINAL_ROUNDS, feedforward=True):
    """162-trit digest of bytes. Integer arithmetic only."""
    trits = _absorb_trits(data)
    s = [0] * WIDTH
    r0 = 0
    for off in range(0, len(trits), WIDTH):
        s = _add3_vec(s, trits[off:off + WIDTH])
        s = _rounds(s, rounds_per_block, r0, feedforward)
        r0 += rounds_per_block
    return _rounds(s, final_rounds, r0, feedforward)


def trit256_hex(data, **kw):
    """Full digest: gaia I2_S packed, 82 hex (41 bytes, 162 trits)."""
    return pack_i2s_hex(trit256_digest(data, **kw))


def close(prev, body):
    """sha_tag126-shaped close: close(prev, body) -> digest + alias16.

    prev is a prior trit256 digest (82 hex), a legacy sha256 close
    (64 hex, migration), or GENESIS. alias16 (16 hex) is rejected
    as chain identity, same rule as sha_tag126.
    """
    if not isinstance(prev, str) or len(prev) not in (64, 82):
        raise ValueError("prev must be full digest (82 hex trit256 or "
                         "64 hex legacy); alias16 is not chain identity")
    int(prev, 16)  # hex validation, raises on non-hex
    _reject_wall_clock(body)
    material = (prev + "|" + canonical_json(body)).encode("utf-8")
    digest = trit256_hex(material)
    return {"digest": digest, "alias16": digest[:16],
            "form": "trit256/162trit gaia-i2s"}


def verify_chain(rows):
    """rows: list of (prev, body, digest). Returns (ok, bad_index)."""
    prev = GENESIS
    for i, (p, body, digest) in enumerate(rows):
        if p != prev:
            return False, i
        if close(p, body)["digest"] != digest:
            return False, i
        prev = digest
    return True, None


__all__ = [
    "NAMES", "INVARIANTS", "WIDTH", "PAIRS", "ROUNDS_PER_BLOCK",
    "FINAL_ROUNDS", "STRIDES", "GENESIS", "ANGLE_STEP_Q16", "COS_Q8",
    "trit256_digest", "trit256_hex", "close", "verify_chain",
    "pack_i2s_hex", "unpack_trits",
]
