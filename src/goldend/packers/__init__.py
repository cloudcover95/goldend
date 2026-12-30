# SPDX-License-Identifier: MIT
"""Packers: junior_absmean + dual I2S + ham."""
from ..core import junior_absmean, pack_i2s_hex, ham_pq
def pack(values): return junior_absmean(values)
def pack_trits_dual(trits): return {"gaia":pack_i2s_hex(trits,"gaia"),"ms":pack_i2s_hex(trits,"ms")}
