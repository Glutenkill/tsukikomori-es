import sys,struct,subprocess,re,glob,zlib,hashlib
sys.path.insert(0,'/home/claude/tsuki/tools')
R='/home/claude/tsuki/'
import font
IDX=font.IDX
def enc(t,where=''):
    """texto -> bytes. {3}->\\x03 '·', '↓'=4, '\\n'=1, '\\f'=2, {N}=5,{A}=6,{OPC}=8, <hex>=op, <hexJ:etiq>, {:etiq}"""
    o=bytearray();lab={};fix=[]
    for m in re.finditer(r'<([0-9a-f]+)(?:>(\w+))?>|\{(:?\w+)\}|(.)',t,re.S):
        op,j,cu,c=m.groups()
        if op:
            o.append(0xd);b=bytes.fromhex(op)
            o+=b
            if j:fix.append((len(o)-1,j))
        elif cu:
            if cu[0]==':':lab[cu[1:]]=len(o)
            else:
                if cu[0]=='P' and cu[1:].isdigit():o+=bytes([9,int(cu[1:])])
                else:o.append({'N':5,'A':6,'OPC':8,'T':7,'M':10}[cu])
        elif c=='\n':o.append(1)
        elif c=='\f':o.append(2)
        elif c=='·':o.append(3)
        elif c=='↓':o.append(4)
        elif c in IDX:o.append(0x10+IDX[c])
        else:raise SystemExit(f'caracter {c!r} no disponible en {where}: ...{t[max(0,m.start()-30):m.end()+10]!r}')
    for p,j in fix:
        r=lab[j]-(p+1);assert 0<=r<128,(where,j,r);o[p]=r
    o.append(0);return bytes(o)
def load():
    T={}
    for f in sorted(glob.glob(R+'guion/*.txt')):
        k=None;buf=[]
        def flush():
            if k is not None:
                t=''.join(buf);t=t[:-1] if t.endswith('\n') else t
                T[k]=(t,f)
        for l in open(f,encoding='utf8'):
            m=re.match(r'^@([0-9a-f]{5,6})\b',l)
            if m:flush();k=int(m[1],16);buf=[]
            elif l.startswith('#'):continue
            else:buf.append(l)
        flush()
    return T
def norm(t):
    # '--' en linea propia = pagina ; '↓' ya incluye que el texto siga
    t=re.sub(r'\n--\n','\f',t);t=t.replace('\\\n','')
    return t
def valida(T):
    import dump
    al=0
    f=lambda l:[('93' if x[:2]=='93' else x) for x in l]
    for a in T:
        if a not in dump.T:continue
        A=re.findall(r'<([0-9a-f]+)>',dump.T[a][1]);B=re.findall(r'<([0-9a-f]+)(?:>\w+)?>',T[a][0])
        if f(A)!=f(B):print('OPS @%x'%a,[x for x in A if x not in B][:6],[x for x in B if x not in A][:6],len(A),len(B));al+=1
        if dump.T[a][1].count('{OPC}')!=T[a][0].count('{OPC}'):print('OPC @%x'%a)
        if '{OPC}' in T[a][0]:
            n=lambda t:t.split('{OPC}')[1].strip().count('\n')
            if n(dump.T[a][1])!=n(T[a][0]):print('NOPC @%x'%a,n(dump.T[a][1]),n(T[a][0]))
            for l in T[a][0].split('{OPC}')[1].split('\n'):
                w=sum(font.widths()[IDX[c]] for c in l if c in IDX)
                if w>184:print('ANCHA @%x'%a,w,l)
    return al
def main(out=R+'build/es.sfc'):
    d=bytearray(open(R+'rom/jp.sfc','rb').read())
    T=load();valida(T);blob=[bytearray()];E={}
    for a in sorted(T):
        b=enc(norm(T[a][0]),'@%x'%a)
        if len(blob[-1])+len(b)>0xfff0:blob.append(bytearray())
        assert len(blob)<0x38
        E[a]=(0x42+len(blob)-1,len(blob[-1]));blob[-1]+=b
    idx=[];body=b'';hdr=15*2
    for bk in range(14):
        idx.append(0x200+hdr+len(body))
        for a in sorted(E):
            if (a>>16)==7+bk:body+=struct.pack('<HHB',a&0xffff,E[a][1],E[a][0])
    idx.append(0x200+hdr+len(body))
    open(R+'build/tidx.bin','wb').write(struct.pack('<15H',*idx)+body);assert len(body)<0x7000
    d+=bytes(0x400000)
    try:
        import parches
    except ImportError:parches=None
    if parches:parches.apply(d,enc)
    for i,b in enumerate(blob):d[0x420000+i*0x10000:0x420000+i*0x10000+len(b)]=b
    open(out,'wb').write(d)
    r=subprocess.run([R+'asar/b/asar/bin/asar','--fix-checksum=off',R+'motor.asm',out],capture_output=True,text=True,cwd=R)
    if r.returncode:print(r.stdout[-3000:],r.stderr[-3000:]);raise SystemExit(1)
    m=re.search(r'JP=\s*(\w+)',r.stdout+r.stderr)
    if m:open(R+'build/jp.txt','w').write(m[1].replace('$','').replace('0x',''))
    d=bytearray(open(out,'rb').read())
    d[0x408000:0x410000]=d[0x8000:0x10000]
    for b in(0xffdc,0x40ffdc):d[b:b+4]=b'\xff\xff\0\0'
    c=sum(d)&0xffff
    for b in(0xffdc,0x40ffdc):d[b:b+4]=struct.pack('<HH',c^0xffff,c)
    open(out,'wb').write(d);print('cadenas',len(T),'texto',sum(map(len,blob)),'crc32 %08x'%zlib.crc32(d))
if __name__=='__main__':main()
