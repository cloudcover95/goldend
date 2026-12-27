# SPDX-License-Identifier: MIT
"""JuniorPoker internalized: pot odds, Kelly, combinatorial rank, shoe.
Parity: juniorpoker/pot_odds.py, kelly_sizing.py, rank.py (CAT/VAL,
five/seven), cards.py RANKS/SUITS/shoe/face. Paper/local only, no
socket/mint; deterministic seeded shuffle (stdlib). Model-agnostic
generator proposes action trits, legal-gated by call EV."""
from __future__ import annotations
import math, random
from itertools import combinations
from .core import PROTOCOL, RATE, BIND, FLAGS, pack_i2s_hex, gaia_receipt
from .frameforge import quantize_generator_output

RANKS, SUITS = "A23456789TJQK", "cdhs"
CAT = ("high", "pair", "two", "trips", "straight", "flush", "full",
       "quads", "straight-flush")
VAL = (12, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11)
POKER_PROTOCOL = {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
                  "flags": dict(FLAGS), "slot": 19, "plane": "notes",
                  "paper_only": True,
                  "generator": "callable(context)->floats|trits, model_pull=false"}

def shoe(decks=1):
    return list(range(52 * max(1, min(8, int(decks)))))

def face(cid):
    i = cid % 52
    return RANKS[i % 13] + SUITS[i // 13]

def shuffle(decks=1, seed=1):
    ids = list(decks) if isinstance(decks, list) else shoe(decks)
    random.Random(seed).shuffle(ids)
    if isinstance(decks, list):
        decks[:] = ids
        return decks
    return ids

def _check(pot, bet):
    if pot < 0 or bet < 0: raise ValueError("pot and bet must be non-negative")
    if pot + bet == 0: raise ValueError("pot and bet cannot both be zero")

def pot_odds(pot, bet):
    _check(pot, bet)
    if bet == 0: raise ValueError("no bet to call; pot odds are undefined")
    return (pot + bet) / bet

def break_even_equity(pot, bet):
    _check(pot, bet)
    return bet / (pot + 2 * bet)

def mdf(pot, bet):
    _check(pot, bet)
    return pot / (pot + bet)

def bluff_break_even(pot, bet):
    _check(pot, bet)
    return bet / (pot + bet)

def call_ev(equity, pot, bet):
    _check(pot, bet)
    if not 0.0 <= equity <= 1.0: raise ValueError("equity must be between 0 and 1")
    return equity * (pot + bet) - (1.0 - equity) * bet

def should_call(equity, pot, bet):
    return call_ev(equity, pot, bet) >= -1e-12

def kelly_fraction(p_win, b):
    if not 0.0 <= p_win <= 1.0 or b <= 0: raise ValueError("need 0<=p_win<=1 and b>0")
    return max(0.0, (p_win * (b + 1) - 1) / b)

def fractional_kelly(p_win, b, scale=0.5):
    if not 0.0 < scale <= 1.0: raise ValueError("scale must be in (0,1]")
    return kelly_fraction(p_win, b) * scale

def growth_rate(p_win, b, f):
    if not 0.0 <= f < 1.0: raise ValueError("f must be in [0,1)")
    return p_win * math.log(1 + b * f) + (1 - p_win) * math.log(1 - f)

def _r(cid): return VAL[cid % 13]
def _s(cid): return (cid % 52) // 13

def _straight(ranks):
    u = sorted(set(ranks), reverse=True)
    if 12 in u: u.append(-1)
    run = 1
    for i in range(1, len(u)):
        if u[i - 1] - u[i] == 1:
            run += 1
            if run >= 5: return u[i] + 4
        elif u[i - 1] != u[i]:
            run = 1
    return None

def five(ids):
    ranks = [_r(c) for c in ids]
    suits = [_s(c) for c in ids]
    flush = len(set(suits)) == 1
    st = _straight(ranks)
    counts = {}
    for r in ranks: counts[r] = counts.get(r, 0) + 1
    groups = sorted(((n, r) for r, n in counts.items()), reverse=True)
    if flush and st is not None: return (8, st)
    if groups[0][0] == 4: return (7, groups[0][1], groups[1][1])
    if groups[0][0] == 3 and len(groups) > 1 and groups[1][0] == 2:
        return (6, groups[0][1], groups[1][1])
    if flush: return (5, *sorted(ranks, reverse=True))
    if st is not None: return (4, st)
    if groups[0][0] == 3:
        return (3, groups[0][1], *sorted((r for n, r in groups[1:]), reverse=True))
    if groups[0][0] == 2 and len(groups) > 1 and groups[1][0] == 2:
        p = sorted((groups[0][1], groups[1][1]), reverse=True)
        return (2, p[0], p[1], groups[2][1])
    if groups[0][0] == 2:
        return (1, groups[0][1], *sorted((r for n, r in groups[1:]), reverse=True))
    return (0, *sorted(ranks, reverse=True))

def seven(ids):
    best = None
    for combo in combinations(ids, 5):
        k = five(list(combo))
        if best is None or k > best: best = k
    return best or (0,)

def inference(equity=0.4, pot=100.0, bet=50.0, seed=1, prev="0" * 16):
    deck = shuffle(1, seed)
    hand, board = deck[:2], deck[2:7]
    rank = seven(hand + board)
    ev = call_ev(equity, pot, bet)
    trits = [1 if should_call(equity, pot, bet) else -1,
             1 if rank[0] >= 2 else 0, 1, 0]
    pack = pack_i2s_hex(trits)
    note = f"poker hand={[face(c) for c in hand]} cat={CAT[rank[0]]} ev={ev:.4f} paper=true"
    return {"hand": [face(c) for c in hand], "board": [face(c) for c in board],
            "rank": rank, "category": CAT[rank[0]], "pot_odds": pot_odds(pot, bet),
            "break_even": break_even_equity(pot, bet), "mdf": mdf(pot, bet),
            "call_ev": ev, "should_call": should_call(equity, pot, bet),
            "kelly": kelly_fraction(equity, pot_odds(pot, bet)),
            "i2s_hex": pack, "receipt": gaia_receipt(note, prev, pack)}

def generate_action(generator, equity=0.4, pot=100.0, bet=50.0, prev="0" * 16):
    """Any local generator -> 4 trits (call, raise, bluff, size);
    legal gate: call trit +1 requires call_ev>=-1e-12, never repaired."""
    if not callable(generator): raise ValueError("generator must be a local callable")
    q = quantize_generator_output(
        generator({"equity": equity, "pot": pot, "bet": bet,
                   "protocol": POKER_PROTOCOL}), n=4)
    t = q["trits"]
    legal = not (t[0] == 1 and not should_call(equity, pot, bet))
    note = f"poker generate trits={t} legal={legal} paper=true model_pull=false"
    return {"accepted": legal, "trits": t, "i2s_hex": q["i2s_hex"],
            "receipt": gaia_receipt(note, prev, q["i2s_hex"])}
