import sys,random;sys.path.insert(0,'/home/claude/tsuki/tools')
from t7 import *
import subprocess,re
def start(seed,rom='/home/claude/tsuki/build/es.sfc'):
    s=Snes(rom)
    for t in ".760 start .200 start .400 start .300 start start .60 start .60 down a .120 .240 a .60".split():
        s.run(int(t[1:])) if t[0]=='.' else s.press(t,4,16)
    return s
def play(seed,maxf=90000,shots=False):
    random.seed(seed);s=start(seed);s.dbg(1);ims=[];pcs=0;P=0;keep=None;res=[];lastchg=s.fc;sig=None
    JP=int(open('/home/claude/tsuki/build/jp.txt').read(),16);s.cov[JP]=0;f0=s.fc;segs=[]
    while s.fc-f0<maxf:
        inop=False
        if s.cov[0xc064d2]:                # menu de opciones activo
            s.cov[0xc064d2]=0
            if shots:ims.append(s.img())
            for _ in range(random.randrange(0,6)):s.press('down',3,8)
            res.append(int(s.ram[0xc0]));s.press('a',3,12);s.run(10);s.cov[0xc064d2]=0
        else:s.press('a',3,5)
        cur=int(s.ram[0x87])+256*int(s.ram[0x88])
        if cur<P-300 and keep is not None and shots:ims.append(keep)
        P=cur;keep=s.img() if shots else None
        g=(bytes(s.ram[0xb1:0xb8]),cur,int(s.ram[0x89]))
        if g!=sig:sig=g;lastchg=s.fc
        if s.fc-lastchg>3000:return s,ims,res,'PARADO b1=%s'%bytes(s.ram[0xb1:0xb9]).hex()
        sg=int(s.ram[0xb4])
        if not segs or segs[-1]!=sg:segs.append(sg)
        if s.cov[JP]:return s,ims,res,'JP seg%s b5=%s fr%d'%(segs,bytes(s.ram[0xb5:0xb8]).hex(),s.fc-f0)
    return s,ims,res,'tiempo %s'%segs
if __name__=='__main__':
    for sd in range(int(sys.argv[1]),int(sys.argv[2])):
        s,ims,res,m=play(sd,shots=len(sys.argv)>3)
        print(sd,res,m,flush=True)
        if len(sys.argv)>3:
            for k in range(0,len(ims),30):sheet(ims[k:k+30],'/tmp/q%d_%d.png'%(sd,k//30),6)
