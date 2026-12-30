# SPDX-License-Identifier: MIT
"""Converters: gaia<->MS I2S, float->trit, hex<->bytes."""
from ..core import translate_packed, pack_i2s_hex, unpack_trits, junior_absmean
def gaia_to_ms(hexstr,n): return translate_packed(bytes.fromhex(hexstr),n,"gaia","ms").hex()
def ms_to_gaia(hexstr,n): return translate_packed(bytes.fromhex(hexstr),n,"ms","gaia").hex()
def floats_to_trits(vals): return junior_absmean(vals)["trits"]
