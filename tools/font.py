# genera charset y fuente VWF (3 estilos) desde helvR10
import subprocess,re,numpy as np,pickle
P='/usr/share/fonts/X11/75dpi/'
def bdf(n):
    subprocess.run(f'zcat {P}{n}.pcf.gz>/tmp/x.pcf; pcf2bdf /tmp/x.pcf>/tmp/x.bdf',shell=True)
    t=open('/tmp/x.bdf',errors='replace').read();g={}
    for m in re.finditer(r'ENCODING (\d+).*?DWIDTH (\d+).*?BBX (-?\d+) (-?\d+) (-?\d+) (-?\d+).*?BITMAP\n(.*?)ENDCHAR',t,re.S):
        e,dw,w,h,x,y=map(int,m.groups()[:6]);R=[[int(b) for b in bin(int(l,16)|1<<(len(l)*4))[3:3+w]] for l in m[7].split()]
        g[e]=(dw,w,h,x,y,R)
    return g
# idx0 = cursor; 1..10 digitos (el motor de opciones usa idx 1+n); idx 0x6f = punto de opcion
base=['\u25bc']+list('0123456789')+['\u25bd',' ']+list('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
base+=list('áéíóúüñÁÉÍÓÚÜÑ¿¡.,;:!?\'"()-—…«»“”‘’')
base+=[None]*(0x6f-len(base)) if len(base)<=0x6f else []
assert len(base)==0x6f,len(base)
base+=['\u2024']+list('%/+*=&ºª–°çàèìòùâêîôäëïöÇ[]<>#@_~$€×♪·|')
CH=base;IDX={c:i for i,c in enumerate(CH) if c}
def build():
    g=bdf('helvR10');BL=12
    W=[];cells=[]
    for c in CH:
        a=np.zeros((16,16),'u1');adv=4
        if c is None:pass
        elif c in '\u25bc\u25bd':
            o=6 if c=='\u25bc' else 8
            for k in range(4):a[o+k,1+k:8-k]=1
            adv=9
        elif c==' ':adv=4
        elif c=='…':
            a[BL-1,[1,4,7]]=1;adv=9
        elif c=='♪':
            a[4:11,5]=1;a[4,6]=1;a[5,7]=1;a[10:12,2:5]=1;a[10:12,5]=1;adv=9
        else:
            q=g.get(ord('.' if c=='\u2024' else c))
            if q is None:print('falta',c);W.append(4);cells.append(a);continue
            dw,w,h,x,y,R=q;off=1+max(0,x)
            if c=='—':dw,w,h,x,y,R=9,8,1,0,3,[[1]*8];off=1
            for r in range(h):
                for i,b in enumerate(R[r]):
                    if b:a[BL-y-h+r,off+i]=1
            adv=max(dw,off-1+w+1)
            if c=='\u2024':adv+=3
        W.append(adv);cells.append(a)
    def sh(a,dy,dx):
        o=np.zeros_like(a);H,V=a.shape
        o[max(0,dy):H+min(0,dy),max(0,dx):V+min(0,dx)]=a[max(0,-dy):H-max(0,dy),max(0,-dx):V-max(0,dx)];return o
    out=[]
    for st in range(3):
        b=bytearray()
        for a in cells:
            p0=a if st!=1 else a|sh(a,0,1)
            if st<2:p1=sh(p0,1,1)
            else:
                p1=np.zeros_like(a)
                for dy in(-1,0,1):
                    for dx in(-1,0,1):p1|=sh(p0,dy,dx)
            for r in range(16):
                for p in(p0,p1):
                    v=int(''.join(map(str,p[r])),2);b+=bytes([v&255,v>>8])
        b+=bytes(0x4000-len(b));out.append(bytes(b))
    return W,b''.join(out),cells
W=None
def widths():
    global W
    if W is None:W=build()[0]
    return W
if __name__=='__main__':
    W,f,c=build();open('/home/claude/tsuki/build/font.bin','wb').write(f);open('/home/claude/tsuki/build/width.bin','wb').write(bytes(W)+bytes(256-len(W)));print(len(CH),max(W))
