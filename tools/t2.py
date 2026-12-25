import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
s=Snes('/home/claude/tsuki/rom/jp.sfc')
s.dbg(1);s.run(1380)
rd=s.rpc.copy();cov=s.cov.copy();wp=s.wpc.copy()
np.save('/tmp/cov.npy',cov);np.save('/tmp/rpc.npy',rd);np.save('/tmp/wpc.npy',wp)
open('/tmp/st','wb').write(s.save());s.img().save('/tmp/a.png')
# rom reads grouped into ranges by pc
import collections
idx=np.nonzero(rd)[0];rg=[]
for a in idx:
    a=int(a);b=a>>16
    if b in(0x7e,0x7f) or (b&0x7f)<0x40 and (a&0xffff)<0x8000:continue
    p=int(rd[a])
    if rg and a-rg[-1][1]<=8 and rg[-1][2]==p:rg[-1][1]=a
    else:rg.append([a,a,p])
for a,b,p in rg:
    if b-a>=0:print('%06x-%06x by %06x'%(a,b,p))
