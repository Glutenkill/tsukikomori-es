# codec de imagenes (BG1: tabla $9F, BG2: tabla $9C)
d=open('/home/claude/tsuki/rom/jp.sfc','rb').read()
class BR:
    def __init__(s,D,a):s.D=D;s.a=a;s.n=0
    def b(s):
        if s.n==0:s.c=s.D[s.a];s.a+=1;s.n=8
        s.n-=1;return s.c>>s.n&1
def pred(r,prev):
    v=16 if r.b() else 1
    if r.b():v<<=2
    if r.b():v<<=1
    return v^prev
def pick(r,k):
    for i in range(3):
        if not r.b():return k[i]
    return k[3]
def plane(mode,r,D,p,n):
    """n bytes; devuelve lista y nuevo p"""
    o=[];pv=0
    if mode==0:
        while len(o)<n:
            run=0
            while r.b():run+=16
            for w in(8,4,2,1):
                if r.b():run+=w
            for _ in range(run):
                o.append(D[p]);pv=D[p];p+=1
                if len(o)>=n:return o,p
            o.append(pv)
            # nota: tras los literales va siempre una repeticion
        return o,p
    k=D[p:p+4];p+=4
    while len(o)<n:
        if not r.b():
            if mode==1:pv=D[p];p+=1
        elif not r.b():
            if mode==2:pv=D[p];p+=1
        elif not r.b():pv=pred(r,pv)
        else:pv=pick(r,k)
        o.append(pv)
    return o,p
def mplane(mode,r,D,p,n):
    o=[];pv=0
    if mode!=0:raise ValueError('map mode %d'%mode)
    while len(o)<n:
        if not r.b():pv=(pv+1)&255
        elif r.b():pv=D[p];p+=1
        o.append(pv)
    return o,p
def mplane(mode,r,D,p,n):
    o=[];pv=0;k=None
    if mode>1:k=D[p:p+4];p+=4
    while len(o)<n:
        if mode==0:
            if not r.b():pv=(pv+1)&255
            elif r.b():pv=D[p];p+=1
        elif mode==1:
            if r.b():
                if r.b():pv=D[p];p+=1
                else:pv=(pv+1)&255
        else:
            if not r.b():
                c=D[p] or 256;p+=1;o+=[pv]*c;continue
            if mode==3:pv=pick(r,k)
            elif not r.b():pv=D[p];p+=1
            elif not r.b():pv=pred(r,pv)
            else:pv=pick(r,k)
        o.append(pv)
    return o,p
L3=lambda D,a:(D[a]|D[a+1]<<8|D[a+2]<<16)&0x3fffff
T1=L3(d,0xa236) if 0 else None
def tabla(bg):  # 1->$9F, 2->$9C
    a={1:0xa236,2:0xa233}[bg];return L3(d,a)
def ptr(bg,n):return L3(d,tabla(bg)+3*(n-1))
W=lambda D,a:D[a]|D[a+1]<<8
def decode(a,D=d):
    np_=D[a];pal=[W(D,a+1+2*i) for i in range(16*np_)];c=a+1+32*np_
    if D[c+1]==0xff:raise ValueError('mapa ff')
    n=D[c]*128;p=c+4+W(D,c+2);r=BR(D,c+4)
    lo,p=mplane(D[c+1]&3,r,D,p,n);hi,p=mplane(D[c+1]>>2&3,r,D,p,n)
    mp=[x|y<<8 for x,y in zip(lo,hi)]
    c=p;nt=W(D,c);m=D[c+2]
    if m==0xff:raise ValueError('tiles ff')
    p=c+5+W(D,c+3);r=BR(D,c+5);T=bytearray(nt*32)
    for k,off in enumerate((0,16,1,17)):
        o,p=plane(m>>(0,4,2,6)[k]&3,r,D,p,nt*8)
        for i,v in enumerate(o):T[(i>>3)*32+(i&7)*2+off]=v
    return dict(pal=pal,map=mp,tiles=bytes(T),n=nt,end=p,modes=(D[a+1+32*np_+1],m))
def rgb(c):return tuple((c>>s&31)*255//31 for s in(0,5,10))
def pix(t):
    return [[sum((t[y*2+o]>>(7-x)&1)<<b for b,o in enumerate((0,1,16,17))) for x in range(8)] for y in range(8)]
def render(g,w=32,base=None):
    from PIL import Image
    import numpy as np
    h=len(g['map'])//w;a=np.zeros((h*8,w*8,3),'u1')
    if base is None:base=min(x&0x3ff for x in g['map'])
    pals=g['pal'];pb=min(x>>10&7 for x in g['map'])
    for i,x in enumerate(g['map']):
        t=(x&0x3ff)-base
        if not 0<=t<g['n']:continue
        px=np.array(pix(g['tiles'][t*32:t*32+32]))
        if x&0x4000:px=px[:,::-1]
        if x&0x8000:px=px[::-1]
        q=((x>>10&7)-pb)*16
        col=np.array([rgb(pals[q+j]) if q+j<len(pals) and j else (60,0,60) for j in range(16)],'u1')
        y,xx=divmod(i,w);a[y*8:y*8+8,xx*8:xx*8+8]=col[px]
    return Image.fromarray(a)
def decode2(a,D=d):   # variante 2bpp (cabecera ff)
    np_=D[a];pal=[W(D,a+1+2*i) for i in range(16*np_)];c=a+1+32*np_
    n=D[c]*128;p=c+4+W(D,c+2);r=BR(D,c+4)
    lo,p=mplane(D[c+1]&3,r,D,p,n);hi,p=mplane(D[c+1]>>2&3,r,D,p,n)
    c=p;nt=W(D,c);assert D[c+2]==0xff
    p=c+5+W(D,c+3);r=BR(D,c+5);k=D[p:p+4];T=bytearray(nt*16)
    for off in(0,1):
        k=D[p:p+4];p+=4;pv=0
        for i in range(nt*8):
            if r.b():
                if not r.b():pv=D[p];p+=1
                elif not r.b():pv=pred(r,pv)
                else:pv=pick(r,k)
            T[i*2+off]=pv
    return dict(pal=pal,map=[x|y<<8 for x,y in zip(lo,hi)],tiles=bytes(T),n=nt,end=p)
