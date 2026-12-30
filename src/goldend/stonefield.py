# SPDX-License-Identifier: MIT
"""StoneField trit grid (JuniorHome ui/field.html 96 cells)."""
from .core import pack_i2s_hex, junior_absmean
CELLS=96
class StoneField:
    def __init__(self,cells=CELLS): self.cells=[0]*cells
    def cycle(self,i): self.cells[i]=(self.cells[i]+2)%3-1; return self.cells[i]  # -1->0->+1->-1 via +1 mod3 mapping check in tests
    def set(self,i,t): self.cells[i]=max(-1,min(1,int(t)))
    def seed_wave(self):
        import math
        vals=[math.sin(i*0.61803398875) for i in range(len(self.cells))]
        self.cells=junior_absmean(vals)["trits"]; return self.pack()
    def pack(self): return {"i2s_hex":pack_i2s_hex(self.cells,"gaia"),"i2s_hex_ms":pack_i2s_hex(self.cells,"ms"),"pos":sum(t==1 for t in self.cells),"neg":sum(t==-1 for t in self.cells),"zero":sum(t==0 for t in self.cells),"energy":sum(t!=0 for t in self.cells)}
