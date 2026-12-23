import sys,zlib
def vi(n):
    o=bytearray()
    while 1:
        x=n&127;n>>=7
        if n==0:o.append(128|x);return bytes(o)
        o.append(x);n-=1
def make(a,b):
    o=bytearray(b'BPS1'+vi(len(a))+vi(len(b))+vi(0));i=0;N=len(b);tr=0
    lit=bytearray()
    def fl():
        nonlocal lit
        if lit:o.extend(vi((len(lit)-1)<<2|1)+lit);lit=bytearray()
    while i<N:
        j=i
        if i<len(a) and a[i]==b[i]:
            while j<N and j<len(a) and a[j]==b[j]:j+=1
        if j-i>=6:fl();o.extend(vi((j-i-1)<<2|0));i=j;continue
        # RLE por TargetCopy
        if i>0:
            j=i
            while j<N and b[j]==b[i-1] and not(j<len(a) and a[j:j+16]==b[j:j+16]):j+=1
            if j-i>=8:
                fl();rel=(i-1)-tr;o.extend(vi((j-i-1)<<2|3)+vi(abs(rel)<<1|(rel<0)));tr=i-1+(j-i);i=j;continue
        lit.append(b[i]);i+=1
    fl()
    for x in(zlib.crc32(a),zlib.crc32(b)):o+=x.to_bytes(4,'little')
    o+=zlib.crc32(o).to_bytes(4,'little');return bytes(o)
def apply(a,p):
    pos=4
    def rd():
        nonlocal pos
        d=0;s=1
        while 1:
            x=p[pos];pos+=1;d+=(x&127)*s
            if x&128:return d
            s<<=7;d+=s
    rd();n=rd();m=rd();pos+=m;o=bytearray();sr=tr=0
    while pos<len(p)-12:
        c=rd();l=(c>>2)+1;c&=3
        if c==0:o+=a[len(o):len(o)+l]
        elif c==1:o+=p[pos:pos+l];pos+=l
        else:
            r=rd();r=-(r>>1) if r&1 else r>>1
            if c==2:sr+=r;o+=a[sr:sr+l];sr+=l
            else:
                tr+=r
                for _ in range(l):o.append(o[tr]);tr+=1
    assert len(o)==n and zlib.crc32(o)==int.from_bytes(p[-8:-4],'little');return bytes(o)
if __name__=='__main__':
    a=open(sys.argv[1],'rb').read();b=open(sys.argv[2],'rb').read();p=make(a,b);assert apply(a,p)==b
    open(sys.argv[3],'wb').write(p);print(len(p),'crc parche ok, rom %08x'%zlib.crc32(b))
