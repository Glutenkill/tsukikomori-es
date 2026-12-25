import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
import random
s=Snes('/home/claude/tsuki/rom/jp.sfc');s.dbg(1);random.seed(3);ims=[]
s.run(700)
for i in range(700):
    s.press(random.choice(['a','a','a','a','b','down','left','start','right','up']),3,9)
    if i%25==0:ims.append(s.img())
sheet(ims,'/tmp/s.png',7,.8)
u=(s.rpc>0)|(s.wpc>0)
lo=u[:0x2000].copy()
for b in list(range(0,0x40))+list(range(0x80,0xc0))+[0x7e]:lo|=u[(b<<16):(b<<16)+0x2000]
def runs(a,base,mn):
    st=None
    for i in range(len(a)+1):
        if i<len(a) and not a[i]:
            if st is None:st=i
        elif st is not None:
            if i-st>=mn:print(hex(base+st),i-st)
            st=None
runs(lo,0,16);print();runs(u[0x7e2000:0x7f0000],0x7e2000,200)
b=[hex(k) for k in range(0x40) if u[(k<<16)+0x8000:(k<<16)+0x10000].any()];print('lowbanks',b)
c=[hex(k) for k in range(0x40) if s.cov[(k<<16)+0x8000:(k<<16)+0x10000].any()];print(c)
x=np.nonzero(u[0x8000:0x10000])[0]+0x8000;print([hex(v) for v in x[:80]])
