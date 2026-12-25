import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
s=Snes('/home/claude/tsuki/build/es.sfc')
for t in ".760 start .200 start .400 start .300 start start .60 start".split():
    s.run(int(t[1:])) if t[0]=='.' else s.press(t,4,16)
s.dbg(1);p=0
for i in range(60):
    s.run(1)
    if s.ram[0xc0]!=p:p=int(s.ram[0xc0]);print(i,p,[hex(int(s.wpc[a])) for a in(0xc0,0x7e00c0,0x91,0x90)],bytes(s.ram[0x90:0x92]).hex())
s.brk(0xc064e5)
s=Snes('/home/claude/tsuki/build/es.sfc')
for t in ".760 start .200 start .400 start .300 start start .60 start".split():
    s.run(int(t[1:])) if t[0]=='.' else s.press(t,4,16)
s.dbg(1);s.brk(0xc064d0,1<<20,1);s.run(20);h=s.hits()
import collections
k=np.nonzero((h[:,0]>=0xc064d0)&(h[:,0]<0xc064f8))[0]
for i in k[:24]:x=h[i];print('%06x A%04x X%04x P%02x DB%02x S%04x v%d'%(x[0],x[1]&65535,x[1]>>16,x[4]&255,x[3]>>16,x[2]>>16,x[6]))
