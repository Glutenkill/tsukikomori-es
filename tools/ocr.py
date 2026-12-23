import numpy as np,glob,re,pickle
from PIL import Image
d=open('rom/jp.sfc','rb').read();F=0x14b322;NG=2384
G=np.stack([np.unpackbits(np.frombuffer(d[F+32*i:F+32*i+32],'u1').reshape(16,2),axis=1) for i in range(NG)]).astype('f4')
refs=[];chars=[]
for f in glob.glob('bdf/*.bdf'):
    t=open(f,errors='replace').read()
    if 'JISX0208' not in t.upper():print('skip',f);continue
    asc=0
    for m in re.finditer(r'ENCODING (\d+).*?BBX (-?\d+) (-?\d+) (-?\d+) (-?\d+).*?BITMAP\n(.*?)ENDCHAR',t,re.S):
        e=int(m[1]);w,h,x,y=map(int,m.groups()[1:5]);rows=m[6].split()
        try:ch=bytes([0x1b,0x24,0x42,e>>8,e&255]).decode('iso2022_jp')
        except: continue
        a=np.zeros((16,16),'f4')
        for r,l in enumerate(rows[:14]):
            b=bin(int(l,16)|1<<(len(l)*4))[3:]
            for c,v in enumerate(b[:14]):a[r+1,c+1]=v=='1'
        refs.append(a);chars.append(ch)
R=np.stack(refs);print(R.shape)
def crop(a):
    ys,xs=np.nonzero(a)
    if not len(ys):return np.zeros((20,20),'f4')
    b=a[ys.min():,xs.min():];o=np.zeros((20,20),'f4');o[2:2+b.shape[0],2:2+b.shape[1]]=b;return o
Rc=np.stack([crop(a) for a in R]);rs=Rc.reshape(len(Rc),-1);rn=rs.sum(1)
best=[]
for i in range(NG):
    g=crop(G[i]);bs=np.full(len(rs),-1.)
    for dy in(-1,0,1):
        for dx in(-1,0,1):
            q=np.roll(g,(dy,dx),(0,1)).ravel();ov=rs@q;bs=np.maximum(bs,2*ov/(rn+q.sum()+1e-6))
    o=np.argsort(-bs)[:400];seen=[]
    for j in o:
        if chars[j] not in [c for c,_ in seen]:seen.append((chars[j],float(bs[j])))
    best.append(seen[:30])
pickle.dump(best,open('/tmp/ocr.pkl','wb'))
S=[b[0][1] for b in best];print(np.histogram(S,[0,.5,.6,.7,.8,.85,.9,.95,1.01]))
for r in range(0,NG,64):print('%4d'%r,''.join(b[0][0] for b in best[r:r+64]))
