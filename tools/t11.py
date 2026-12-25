import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from t7 import *
for r in('build/es.sfc','rom/jp.sfc'):
    s=go('/home/claude/tsuki/'+r,'/tmp/x.png',".760 start .200 start .400 start .300 start start .60 start .60 *")
    v=s.vram[:0x800].copy().view('<u2').reshape(32,32)
    for y in range(32):
        for x in range(32):
            if v[y][x]&0xff not in(0xff,) and (x>=28 or x<3 or y<4) and y<28:print(r[:5],y,x,'%04x'%v[y][x],end=' ')
    print()
    o=s.ram[0x159a:0x159a+0x220];print([tuple(int(z) for z in o[i:i+4]) for i in range(0,512,4) if o[i+1]not in(0,0xf0,0xe0)][:12])
    im=np.asarray(s.img())[10:40,236:256].max(-1);print('\n'.join(''.join('#' if p>150 else '.' for p in l) for l in im))
