import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from t7 import *
s=go('/home/claude/tsuki/build/es.sfc','/tmp/x.png',".760 start .200 start .400 start .300 start start .60 start .60 *")
v=s.vram[:0x800].copy().view('<u2').reshape(32,32);print([['%04x'%x for x in v[y][26:]] for y in(1,2,3,4,5)])
for t in(0xff,0x1ff):print(hex(t),bytes(s.vram[0x2000+t*16:0x2010+t*16]).hex())
o=s.ram[0x159a:0x159a+0x220];print([tuple(int(z) for z in o[i:i+4]) for i in range(0,512,4) if any(o[i:i+4])][:12],bytes(o[512:]).hex())
for i in range(0,128):
    pass
for m in(0,1,2,4,8,16):
    s.L.retro_dbg_layers(m);s.run(3);im=np.asarray(s.img())[10:40,236:256].astype(int);print(m,im[11,8],im[11,16],im[12,8])
s.L.retro_dbg_layers(0);s.run(2)
for r in range(2):print(np.asarray(s.img())[20:32,240:256].max(-1)[:, :].tolist()[r*8+0][:16])
for base in range(0,0x10000,16):
    t=s.vram[base:base+16]
    if (t[8]|t[9]|t[10]|t[11]|t[12]|t[13]).sum() if 0 else (np.count_nonzero(t[0:8:2])==0 and 0<sum(bin(int(x)).count('1') for x in t[::2])<=2 and sum(bin(int(x)).count('1') for x in t[1::2])<=2):print(hex(base),bytes(t).hex(),end=' | ')
print()
v=s.vram[:0x1000].copy().view('<u2');print([(hex(i),'%04x'%x) for i,x in enumerate(v) if x not in(0xff,) and (i%32>=28)][:40])
print('regs hofs');
print('----')
for base in range(0x2000,0x4000,16):
    t=s.vram[base:base+16]
    if (t[12]|t[10]|t[14])&8 and sum(bin(int(x)).count("1") for x in t[::2])<4:print(hex(base),hex((base-0x2000)//16),bytes(t).hex())
import ctypes
