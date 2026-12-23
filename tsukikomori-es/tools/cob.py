import sys,random;sys.path.insert(0,'/home/claude/tsuki/tools')
from bot import *
import build,struct,contextlib,io
r=open(build.R+'build/es.sfc','rb').read();E={}
i0=[struct.unpack_from('<H',r,0x400200+2*k)[0] for k in range(15)]
for bk in range(14):
    for p in range(i0[bk],i0[bk+1],5):
        lo,n,b=struct.unpack_from('<HHB',r,0x400000+p);E[(n,b)]=(7+bk)<<16|lo
seen={};N=int(sys.argv[1]);base=int(sys.argv[2])
import pickle,os
opts=pickle.load(open('/tmp/opts%d'%base,'rb')) if os.path.exists('/tmp/opts%d'%base) else {}
for q in(100,200,300,400,500):
    if os.path.exists('/tmp/cob%d'%q):seen.update({a:1 for a in eval(open('/tmp/cob%d'%q).read())})
import time
T0=time.time()
for k in range(N):
    if time.time()-T0>float(sys.argv[3]):break
    sd=base+k;random.seed(sd);s=start(sd);s.dbg(1);s.cov[0xc064d2]=0;f0=s.fc;tr=[];JP=0xc046dc;s.cov[JP]=0;idle=0;sig=None;act=None
    while s.fc-f0<70000:
        if s.cov[0xc064d2]:
            s.cov[0xc064d2]=0;n=max(1,int(s.ram[0xc1]))
            key=act
            if key and key>=0x81bc4:
                c=min(range(n),key=lambda q:opts.get((key,q),0)+random.random()*.5);opts[(key,c)]=opts.get((key,c),0)+1
            else:c=1
            for _ in range(c):s.press('down',3,14)
            s.press('a',3,16);s.cov[0xc064d2]=0
        else:s.press('a',3,4)
        q=(int(s.ram[0xb5])|int(s.ram[0xb6])<<8,int(s.ram[0xb7]))
        if q in E:
            act=E[q]
            if act not in seen:seen[act]=1
        g=(q,int(s.ram[0x87]),int(s.ram[0x89]),int(s.ram[0xb1]))
        if g==sig:idle+=1
        else:idle=0;sig=g
        if idle>250:
            if act!=0x7e0f5:print('PARADO',sd,hex(act or 0));s.shot('/tmp/parado%d.png'%sd)
            break
        if s.cov[JP]:break
    s.dbg(0)
g=[a for a in build.load() if 0x81bc4<=a<0x88b00]
pickle.dump(opts,open('/tmp/opts%d'%base,'wb'))
open('/tmp/cob%d'%base,'w').write(repr(sorted(seen)))
print(base,'vistas',sum(a in seen for a in g),'de',len(g))
