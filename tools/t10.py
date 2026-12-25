import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
s=Snes('/home/claude/tsuki/build/es.sfc')
for t in ".760 start .200 start .400 start .300 start start .60 start .60 a .200 a .60".split():
    s.run(int(t[1:])) if t[0]=='.' else s.press(t,4,16)
s.dbg(1);s.run(3,'a')
import collections
for k in range(14):
    s.cov[:]=0;s.run(5);n=np.nonzero(s.cov)[0];top=n[np.argsort(-s.cov[n].astype(int))][:5]
    im=np.asarray(s.img()).mean();rare=[hex(a) for a in n if (a>>16)not in(0,0xc0)][:4]
    print(k,'lum%.1f'%im,[hex(a) for a in top],'e0-e3',bytes(s.ram[0xe0:0xe4]).hex(),'7e',s.ram[0x7e],'0:',bytes(s.ram[0:6]).hex(),'1aa5',s.ram[0x1aa5],rare,'S',hex(s.ram[0x158]))
