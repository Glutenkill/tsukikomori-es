import sys,random;sys.path.insert(0,'/home/claude/tsuki/tools')
from t7 import *
import zlib
def prolog(rom,out):
    s=Snes(rom);s.run(760);ims=[];prev=None
    s.press('start');s.run(200);s.press('start');s.run(400);s.press('start');s.run(300)
    return s
if __name__=='__main__':
    # prologo automatico completo
    s=Snes('/home/claude/tsuki/build/es.sfc');ims=[];last=None;same=0
    s.run(900);lastlum=0
    P=0;keep=None
    for i in range(3600):
        s.run(6)
        x=s.ram[0x87]+0;cur=int(s.ram[0x87])+256*int(s.ram[0x88])
        if cur<P-200 and keep is not None:ims.append(keep)
        P=cur;keep=s.img()
        if len(ims)>=48:break
    print(len(ims),s.fc)
    for k in range(0,len(ims),24):sheet(ims[k:k+24],'/tmp/p%d.png'%(k//24),6)
