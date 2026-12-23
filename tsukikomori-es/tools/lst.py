# listado de codigo del guion: lst.py ini fin
import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from dump import *
d=open('/home/claude/tsuki/rom/jp.sfc','rb').read()
def lst(a,b):
    while a<b:
        if a in ins:
            n=ins[a][1];s=ins[a][0];x=d[a:a+n];e=''
            if x[0] in(0x81,0x83,0x85):
                t=T.get(seg[s]+x[-2]+256*x[-1]);e=repr(t[1][:40]) if t else '?'
            elif x[0] in(0x10,0x20) or 0x12<=x[0]<=0x1b:e='-> %x'%(seg[s]+x[-2]+256*x[-1])
            elif x[0]<0x10:v=x[-1];e='-> %x'%(a+n+(v if v<128 else v-256))
            elif x[0] in(0x25,0x26,0x27,0x28):e='tab %x'%(seg[s]+x[-2]+256*x[-1])
            print('%x: %s %s'%(a,x.hex(' '),e));a+=n
        elif a in txt and txt[a] and txt[a][1]>a and txt[a][2]:print('%x: TXT %r'%(a,T[a][1][:50]));a=txt[a][1]
        else:
            c=a
            while c<b and (c==a or c not in ins and c not in txt):c+=1
            print('%x: DAT %s'%(a,d[a:min(c,a+64)].hex(' ')));a=c
if __name__=='__main__':lst(int(sys.argv[1],16),int(sys.argv[2],16))
