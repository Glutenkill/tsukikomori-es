"""juega historias: ronda.py narrador(0-5) segs_ini segs_fin n semilla"""
import sys,random,struct;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
import build,dump,pickle
k,seg,N,base=map(int,sys.argv[1:5])
r=open(build.R+'build/es.sfc','rb').read();E={}
i0=[struct.unpack_from('<H',r,0x400200+2*q)[0] for q in range(15)]
for bk in range(14):
    for p in range(i0[bk],i0[bk+1],5):
        lo,n,b=struct.unpack_from('<HHB',r,0x400000+p);E[(n,b)]=(7+bk)<<16|lo
G=[a for a in dump.T if dump.T[a][0]==seg]
s=Snes(build.R+'build/es.sfc')
f=2 if k==0 else 0
s.load(pickle.load(open('/tmp/sel_%d'%f,'rb'))[54]);s.run(2);s.press('a',4,120)
for _ in range(max(0,k-1)):s.press('right',4,24)
s.shot('/tmp/el%d.png'%k);s.press('a',4,16);s.run(100);sv=s.save();JP=int(open(build.R+'build/jp.txt').read(),16)
import time;T0=time.time();LIM=float(sys.argv[5])
seen={};opts={};bad=[];P=0;keep=None;ims=[]
for n in range(N):
    random.seed(base+n);s.load(sv);s.run(random.randrange(1,40));s.dbg(1);s.cov[0xc064d2]=0;s.cov[JP]=0;f0=s.fc;act=None;idle=0;sig=None
    while s.fc-f0<60000:
        if s.cov[0xc064d2]:
            m=max(1,int(s.ram[0xc1]));c=min(range(m),key=lambda q:opts.get((act,q),0)+random.random()*.5);opts[act,c]=opts.get((act,c),0)+1
            for _ in range(c):s.press('down',3,14)
            s.press('a',3,16);s.cov[0xc064d2]=0
        else:s.press('a',3,4)
        q=(int(s.ram[0xb5])|int(s.ram[0xb6])<<8,int(s.ram[0xb7]))
        if q in E:act=E[q];seen[act]=1
        if s.cov[JP] or int(s.ram[0xb4]) not in(seg,0):break
        g=(q,int(s.ram[0x87]),int(s.ram[0x89]),int(s.ram[0xb1]))
        if g==sig:idle+=1
        else:idle=0;sig=g
        if idle>300:
            if s.cov[JP]==0:bad.append((base+n,hex(act or 0)));s.shot('/tmp/par%d_%d.png'%(seg,n))
            break
    s.dbg(0)
    if all(a in seen for a in G) or time.time()-T0>LIM:break
import json;json.dump([a for a in G if a in seen],open('/tmp/vis%d_%d'%(seg,base),'w'));print('seg',seg,'partidas',n+1,'vistas',sum(a in seen for a in G),'de',len(G),'paradas',bad[:6],'faltan',[hex(a) for a in G if a not in seen])
