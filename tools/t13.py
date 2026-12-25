import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
s=Snes('/home/claude/tsuki/build/es.sfc');s.run(760);s.press('start');s.run(200);s.press('start');s.run(1100)
ims=[]
for m in(0,1,2,4,8,16):
    s.L.retro_dbg_layers(m);s.run(3);ims.append(s.img())
sheet(ims,'/tmp/t.png',6)
s.L.retro_dbg_layers(0)
o=s.ram[0x159a:0x159a+0x200];print([tuple(int(z) for z in o[i:i+4]) for i in range(0,512,4) if o[i+1]not in(0,0xf0,0xe0)])
print('dp',bytes(s.ram[0x2a:0x52]).hex(' '),'7e',s.ram[0x7e])
v=s.vram[:0x800].copy().view('<u2').reshape(32,32);print(v[24][:12],len(set(v.ravel().tolist())))
s.dbg(1);s.rpc[0xc7db07:0xc80000]=0;s.run(120);a=np.nonzero(s.rpc[0xc7db07:0xc80000])[0]+0x7db07;print(hex(a.min()),hex(a.max()))
v=s.vram[:0x800].copy().view('<u2').reshape(32,32)
for r in range(32):
    if (v[r]&0xff!=0xff).any():print(r,['%04x'%x for x in v[r]][:26])
print('7e0d5a r4',bytes(s.ram[0xd5a+4*64:0xd5a+4*64+40]).hex())
