import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
s=Snes('/home/claude/tsuki/build/es.sfc')
s.run(600);s.brk(0xc04432);s.dbg(1)
while len(s.hits())==0:st=s.save();s.run(1)
s.load(st);s.brk(0xffffff,1<<23,1);s.run(3);h=s.hits()
i=np.nonzero(h[:,0]==0xc04432)[0];print(len(h),i[:5])
for x in h[i[1]-3:i[1]+330]:
    if (x[0]>>16)==0:continue
    print('%06x A%04x X%04x Y%04x S%04x D%x DB%02x P%02x'%(x[0],x[1]&65535,x[1]>>16,x[2]&65535,x[2]>>16,x[3]&65535,x[3]>>16,x[4]&255))
