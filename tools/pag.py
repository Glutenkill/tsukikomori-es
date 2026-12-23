import sys,re;sys.path.insert(0,'/home/claude/tsuki/tools')
import build,font
W=font.widths();I=font.IDX;n=0;tot=0
def lines(p):
    x=0;L=1
    p=re.sub(r'<[^>]*>|[·]','',p).replace('{N}','Yoko').replace('{A}','Maeda')
    for para in p.replace('↓','').split('\n'):
        pass
    L=0
    for para in p.replace('↓','').split('\n'):
        x=0;l=1
        for w in para.split(' '):
            ww=sum(W[I[c]] for c in w if c in I)
            if x and x+4+ww>200:l+=1;x=ww
            else:x+=ww+(4 if x else 0)
        L+=l
    return L
for a,(t,f) in sorted(build.load().items()):
    if '{T}' in t or a in range(0x7f000,0x7e0f5):continue
    for k,p in enumerate(re.split(r'\n--\n|\n--$|<87>',t)):
        o=p.split('{OPC}');q=lines(o[0])+(len(o[1].strip().split('\n')) if len(o)>1 else 0)-(1 if len(o)>1 and o[0].endswith('\n') else 0);tot+=1
        if q>int(sys.argv[1]):n+=1;print('@%x p%d %d líneas: %s'%(a,k,q,re.sub('<.*?>','',p)[:50].replace('\n','/')))
print(n,'de',tot)
