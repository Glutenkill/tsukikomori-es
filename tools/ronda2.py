"""fase 1: juega la 1.a historia del narrador k y guarda el estado en el selector -> /tmp/sel_k"""
import sys,random,pickle;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
import build,time
k=int(sys.argv[1]);seg=k+1
s=Snes(build.R+'build/es.sfc')
for t in ".760 start .200 start .400 start .300 start start .60 start .60 down a .120 .240".split():
    s.run(int(t[1:])) if t[0]=='.' else s.press(t,4,16)
for _ in range(k):s.press('right',4,16)
s.press('a',4,16);s.run(60);sv=s.save();T0=time.time()
for sd in range(20):
    random.seed(sd);s.load(sv);s.run(5+sd);s.dbg(1);s.cov[0xc064d2]=0;f0=s.fc;H=[]
    while s.fc-f0<90000 and time.time()-T0<500:
        if s.cov[0xc064d2]:
            for _ in range(random.randrange(max(1,int(s.ram[0xc1])))):s.press('down',3,14)
            s.press('a',3,16);s.cov[0xc064d2]=0
        else:
            H=(H+[s.save()])[-60:] if s.fc%3==0 else H;s.press('a',3,4)
        b=int(s.ram[0xb4])
        if b not in(seg,0):break
    s.dbg(0);print('semilla',sd,'b4',b,'fr',s.fc-f0,len(H),flush=True)
    if b>6 and b<13:
        pickle.dump(H,open('/tmp/sel_%d'%k,'wb'));break
