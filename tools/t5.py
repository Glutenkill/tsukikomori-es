import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
s=Snes('/home/claude/tsuki/build/es.sfc')
s.run(1200)
v=s.vram[:0x800].copy().view('<u2').reshape(32,32)
for r in range(0,30):print(r,' '.join('%04x'%x for x in v[r][1:8]), '%04x'%v[r][27])
print(bytes(s.ram[0x3fa9:0x3fa9+30]).hex())
print(bytes(s.vram[0x2000:0x2010]).hex(),bytes(s.vram[0x3000:0x3010]).hex(),bytes(s.vram[0x2000+0x320:0x2330]).hex())
