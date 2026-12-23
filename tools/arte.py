"""Logotipo y rotulos graficos de los creditos en castellano -> build/arte.pkl {(bg,id):bytes}"""
import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from gfx import *
import numpy as np,struct,pickle
from PIL import Image,ImageDraw,ImageFont,ImageFilter
A='/home/claude/tsuki/arte/'
class BW:
    def __init__(s):s.o=bytearray();s.n=0
    def b(s,*v):
        for x in v:
            if s.n&7==0:s.o.append(0)
            s.o[-1]|=x<<(7-(s.n&7));s.n+=1
def pk2(streams,skip):
    """planos en modo 2: 0=igual, 10=literal"""
    w=BW();lit=bytearray()
    for s in streams:
        lit+=bytes(4);pv=0
        for v in s:
            if v==pv:w.b(0)
            else:w.b(1,0);lit.append(v);pv=v
    return bytes(w.o),bytes(lit)
def encode(pal,mp,tiles,bpp=4):
    o=bytearray([len(pal)//16])+struct.pack('<%dH'%len(pal),*pal)
    w=BW();lit=bytearray()
    for sh in(0,8):           # mapa, modo 0: 0=+1, 10=igual, 11=literal
        pv=0
        for x in mp:
            v=x>>sh&255
            if v==(pv+1)&255:w.b(0)
            elif v==pv:w.b(1,0)
            else:w.b(1,1);lit.append(v)
            pv=v
    assert len(mp)%128==0
    o+=bytes([len(mp)//128,0])+struct.pack('<H',len(w.o))+w.o+lit
    ts=16*bpp//2;n=len(tiles)//ts
    if bpp==4:
        st=[[tiles[t*32+k+2*y] for t in range(n) for y in range(8)] for k in(0,16,1,17)];m=0xaa
    else:st=[tiles[0::2],tiles[1::2]];m=0xff
    b,l=pk2(st,0);assert len(l)<0xff00
    o+=struct.pack('<HBH',n,m,len(b))+b+l
    return bytes(o)
def tile(px,bpp):
    b=bytearray(8*bpp)
    for y in range(8):
        for x in range(8):
            for k in range(bpp):
                if px[y][x]>>k&1:b[(k>>1)*16+y*2+(k&1)]|=0x80>>x
    return bytes(b)
def tiles(img,attr,bpp=4,T=None):
    """img indices HxW -> mapa con duplicados y volteos"""
    if T is None:T={bytes(8*bpp):0}
    m=[]
    for y in range(0,img.shape[0],8):
        for x in range(0,img.shape[1],8):
            p=img[y:y+8,x:x+8];a=attr(y//8,x//8) if callable(attr) else attr
            for f,q in((0,p),(0x4000,p[:,::-1]),(0x8000,p[::-1]),(0xc000,p[::-1,::-1])):
                b=tile(q,bpp)
                if b in T:break
            else:f=0;b=tile(p,bpp);T[b]=len(T)
            m.append(T[b]|f|a<<10)
    return m,T
def pack(img,pal,attr):
    m,T=tiles(img,attr);t=b''.join(T);return encode(pal,m,t),len(T)
F=lambda n,s:ImageFont.truetype(A+n,s)
def txt(D,xy,t,f,anchor='la',fill=255,**k):D.text(xy,t,font=f,fill=fill,anchor=anchor,**k)
OUT={};N={}
def idximg(g):
    a=np.zeros((256,256),int)
    for i,x in enumerate(g['map'][:1024]):
        t=x&0x3ff;px=np.array(pix(g['tiles'][t*32:t*32+32]))
        if x&0x4000:px=px[:,::-1]
        if x&0x8000:px=px[::-1]
        y,c=divmod(i,32);a[y*8:y*8+8,c*8:c*8+8]=px
    return a
def logo():
    g=decode(ptr(2,0x46));o=idximg(g);a=np.zeros((256,256),int)
    S=4;W_,H=256*S,80*S
    im=Image.new('L',(W_,H));D=ImageDraw.Draw(im);f=F('rock-salt-400.ttf',33*S)
    bb=D.textbbox((0,0),'Tsukikomori',font=f,stroke_width=int(1.0*S));w=bb[2]-bb[0]
    D.text((-bb[0]+(W_-w)//2,-bb[1]+7*S),'Tsukikomori',font=f,fill=255,stroke_width=int(1.0*S),stroke_fill=255)
    print('logo',w/S,(bb[3]-bb[1])/S)
    ink=np.array(im.resize((256,80),Image.LANCZOS)).astype(float)/255
    core=Image.fromarray((ink*255).astype('u1'))
    glow=np.array(core.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2.2))).astype(float)/255
    lv=[0,1,2,3,4,5,7,10,11,12]                       # negro..gris
    gi=np.clip((glow*9.6).astype(int),0,9);q=np.array(lv)[gi]
    # halo opaco oscuro como el original
    q=np.where((glow>.04)&(q==0),1,q)
    red=np.where(ink>.72,9,np.where(ink>.42,8,np.where(ink>.22,6,0)))
    q=np.where(red>0,red,q);a[12:92]=q
    k=o[16:72,160:224];y,x=98,188                     # el kanji original, junto a la luna
    a[y:y+56,x:x+64]=np.where(k>0,k,a[y:y+56,x:x+64])
    im=Image.new('L',(256,256));D=ImageDraw.Draw(im)
    a[144:200,64:192]=0
    p=o.copy();p[:,192:]=0;p[:136]=0
    # PUSH -> PULSA con las letras del propio juego
    L=lambda c:o[144:152,88+8*c:96+8*c]
    p[144:152]=0
    lets=[L(0),L(1),None,L(2),'A',None,L(5),L(6),L(7),L(8),L(9)]
    Lg=np.zeros((8,8),int);Lg[1,1:4]=15;Lg[2:7,2]=15;Lg[7,1:7]=15;Lg[6,6]=15
    seq=[L(0),L(1),Lg,L(2),L(7),None,L(5),L(6),L(7),L(8),L(9)]
    for i,c in enumerate(seq):
        if c is not None:p[144:152,80+8*i:88+8*i]=c
    p[:180,184:]=0
    a[136:200,48:192]=p[136:200,48:192]
    a[120:200,48:192]=np.where(p[120:200,48:192]>0,p[120:200,48:192],0)
    OUT[2,0x46],N['logo']=pack(a,g['pal'],13);return a,g['pal']
GR=lambda v:np.clip((v.astype(int)*15+127)//255,0,15)
def cartel(id,filas,x=None):
    """filas: (y, tamaño, texto, anclaje/x)"""
    g=decode(ptr(2,id));im=Image.new('L',(256,256));D=ImageDraw.Draw(im)
    for y,s,t,x in filas:txt(D,(x,y-s//4),t,F('merienda-700.ttf',s),'ma')
    a=GR(np.array(im));OUT[2,id],N['%x'%id]=pack(a,g['pal'],5);return a,g['pal']
def titulo(id,t):
    g=decode(ptr(1,id));o=idximg(g);ys,xs=np.nonzero(o!=o[0,0])
    im=Image.new('L',(256,256));D=ImageDraw.Draw(im)
    txt(D,(128,112),t,F('kaushan-script-400.ttf',36),'mm')
    v=np.array(im);a=GR(v);print('%x'%id,'fondo',o[0,0],xs.min(),xs.max(),ys.min(),ys.max())
    OUT[1,id],N['t%x'%id]=pack(a,g['pal'],1);return a,g['pal']
def reparto(L):
    g=decode2(ptr(2,0x88));T={bytes(16):0};mp=[]
    for per,act,col in L:
        a=np.zeros((256,256),int);at={}
        for t,s,(x,y),pal in((per,17,(192,70),2),(act,17,(192,98),col)):
            im=Image.new('L',(256,256));D=ImageDraw.Draw(im);f=F('merienda-700.ttf',s)
            ls=t.split('\n')
            for i,l in enumerate(ls):txt(D,(x,y+i*22),l,f,'mm')
            v=np.array(im)>110;m=np.array(Image.fromarray((v*255).astype('u1')).filter(ImageFilter.MaxFilter(3)))>0
            q=np.where(v,1,np.where(m,2,0));a=np.where(q>0,q,a)
            for r,c in {(r//8,c//8) for r,c in zip(*np.nonzero(q))}:at.setdefault((r,c),pal)
        m,T=tiles(a,lambda r,c:8|at.get((r,c),0),2,T);mp+=m
    N['reparto']=len(T);OUT[2,0x88]=encode(g['pal'],mp,b''.join(T),2);return None
def cols(y,ns,s=13,dy=17,x=(68,188)):
    if len(ns)<5:return [(y+i*(dy+3),s+1,n,128) for i,n in enumerate(ns)]
    return [(y+i//2*(dy+5),s,n,x[i%2]) for i,n in enumerate(ns)]
def todo():
    V={}
    V['logo']=logo()
    T=lambda t,y=44,x=128:(y,18,t,x)
    C={
    0x7f:[T('Historia y guion')]+cols(80,['Natsuko Hayakawa','Takeshi Furukawa','Toshinori Kawakami','Sakiko Kojima'])+[(160,14,'Nobuko Oike',128)],
    0x80:[T('Arte',38)]+[(66+16*i,13,n,128) for i,n in enumerate(['Kaoru Kikugawa','Hiroshi Hamamoto','Mayumi Nakajima','Miki Asagiri','Kenichi Okayama','Shinya Hirata','Masami Fujita','Fumiko Yano'])],
    0x81:[T('Fotografía y'),T('efectos especiales',66),(104,16,'Kazuyoshi Takimoto',128)],
    0x82:[T('Sonido',60),(96,16,'Takashi Horiguchi',128)],
    0x83:[T('Diseño y técnica',60),(96,16,'Shigetaka Gotanda',128)],
    0x84:[T('Colaboración')]+cols(76,['Kenichi Tanaka','Katsuji Koshigaya','One Step','Studio Stat'])+[(156,14,'Banpresto Debuggers',128)],
    0xbb:[T('Colaboración')]+cols(76,['Pole To Win','Residencia Hasegawa','Hiromichi Saito','Shoki Sato'])+[(156,14,'Hideki Takayama',128)],
    0x85:[(36,17,'Realización',128),(60,14,'Kaoru Kikugawa',128),(94,17,'Ayudantes de realización',128),(120,14,'Shigetaka Gotanda',128),(140,14,'Akito Tsubokawa',128),(160,14,'Takanori Ito',128)],
    0x86:[T('Producción',48),(74,16,'Takeo Iijima',128),T('Dirección',112),(138,16,'Kaoru Kikugawa',128)],
    0xbc:[T('Secuencia inicial',60),(96,16,'Takeo Iijima',128)],
    0xbd:[(36,16,'Desarrollo',128),(58,15,'Pandora Box',128),(88,16,'Distribución',128),(110,15,'Banpresto',128),(140,16,'Traducción al español',128),(162,15,'Glutenkill',128)],
    }
    for k,v in C.items():V['%x'%k]=cartel(k,v)
    V['4f']=titulo(0x4f,'Reparto');V['50']=titulo(0x50,'Equipo técnico')
    reparto([('Yasuaki','Hirohiko\nYoshida',0),('Kazuko','Sadako\nIijima',1),('Tetsuo','Hayato\nMori',0),('Yukari','Natsue\nYamaguchi',1),('Masami','Miyuki\nEnomoto',1),('Yoshio','Sotetsu\nHata',0)])
    # comprobacion ida y vuelta
    for (b,i),x in OUT.items():
        r=(decode2 if i==0x88 else decode)(0,x+bytes(8));assert r['end']==len(x),(i,r['end'],len(x))
    pickle.dump(OUT,open('/home/claude/tsuki/build/arte.pkl','wb'))
    print(N,sum(map(len,OUT.values())));return V
if __name__=='__main__':
    V=todo();o=Image.new('RGB',(260*5,260*3),(60,0,60))
    for n,(a,p) in enumerate(V.values()):
        c=np.array([rgb(x) for x in p[:16]],'u1');o.paste(Image.fromarray(c[a]),(n%5*260,n//5*260))
    o.save('/tmp/arte.png')
