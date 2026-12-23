import sys,pickle,collections
d=open('/home/claude/tsuki/rom/jp.sfc','rb').read()
W=lambda a:d[a]|d[a+1]<<8
L=lambda a:(d[a]|d[a+1]<<8|d[a+2]<<16)&0x3fffff
lim=[W(0xff4e+2*i) for i in range(16)];base=[W(0xff6e+2*i) for i in range(16)]
# canonical decode
class T:
    def __init__(s,a):s.a=a;s.b=0     # byte addr, bit
    def bit(s):
        v=d[s.a]>>(7-s.b)&1;s.b+=1
        if s.b==8:s.b=0;s.a+=1
        return v
    def sym(s):
        c=0
        for _ in range(5):c=c<<1|s.bit()
        if c<lim[0]:return W(0xe800+2*c)
        n=0
        while 1:
            c=(c<<1|s.bit());n+=1
            if n>15:raise ValueError('huff')
            full=lim[n]+(0x10000 if n>=12 else 0)
            if n>=13: # len>=18 -> compare modulo
                pass
            if (c&0xffff)<lim[n] or (((c&0xffff)-lim[n])&0x8000):
                p=lim[n-1]
                i=((c-2*p)&0xffff)+base[n-1]
                return W(0xe800+2*(i&0xffff))
    def align(s):
        if s.b:s.b=0;s.a+=1
N={} # op -> nbytes operands
def setn(n,*ops):
    for o in ops:N[o]=n
setn(0,0x21,0x24,0x2a,0x2d,0x3e,0x3f,0x40,0x41,0x42,0x43,0x52,0x53,0x5a,0x5d,0x61,0x65,0x67,0x6b,0x6d,0x6f,0x71,0x75,0x7a,0x7c,0x7d,0x7e,0x80,0x87,0x8c,0x8d,0x91,0x92,0x9b,0xa2,0xa3,0xa4,0xa8,0xad,0xae,0xb3,0xb4,0xb6,0xb9,0xc0,0xc3,0xc4,0xcc,0xce,0xd0,0xd1,0xd2,0xd5,0xd8,0xd9,0xda,0xdb,0xe2,0xe3,0xe4,0xe8,0xe9,0xed,0xee,0xef,0xf1,0xf2,0xf3,0xf4,0xf5,0xf8,0xf9,0xfa,0xfb,0xfc,0xfd,0xfe)
setn(1,0x31,0x33,0x34,0x35,0x37,0x38,0x39,0x3a,0x3b,0x3c,0x3d,0x45,0x46,0x47,0x48,0x49,0x4a,0x4b,0x4d,0x4e,0x50,0x51,0x56,0x57,0x5e,0x60,0x62,0x64,0x66,0x76,0x68,0x6c,0x6e,0x70,0x72,0x74,0x77,0x78,0x79,0x88,0x89,0x8a,0x8b,0x8e,0x8f,0x90,0x93,0x94,0x95,0x96,0x98,0x99,0x9a,0x9f,0xa0,0xa5,0xa7,0xa9,0xaa,0xab,0xac,0xaf,0xb0,0xc5,0xc6,0xc7,0xc8,0xc9,0xca,0xcb,0xcd,0xcf,0xd3,0xd4,0xd6,0xd7,0xdd,0xde,0xdf,0xe5,0xe6,0xf0)
setn(2,0x32,0x36,0x44,0x4c,0x4f,0xa1,0x97,0x9d,0xa6,0xb1,0xb2,0xb5,0xbc,0xbd,0xdc,0xe1,0xe7,0xec,0xff,0x9c,0x7f,0xbf,0xc2,0xf6,0xf7,0xea)
setn(0,0xeb,0xe0)
setn(3,0x58,0x59,0x5f,0xb7,0xb8,0xba,0xbb,0xbe,0xc1,0x7b,0x9e)
setn(4,0x54,0x55,0x5c,0x63,0x6a,0x73)
setn(8,0x5b,0x69)
if __name__=='__main__':
    seg0=L(0xa22a);nseg=49
    seg=[L(seg0+3*i) for i in range(nseg)]+[0x14af2d]
    far=L(0xa22d)
    ins={};txt={};warn=[];tables=[]
    wl=[(0,W(seg[0]),'init')]+[(i,0,'seg') for i in range(1,nseg)]
    for i in range(7,10):wl.append((d[far+3*i+2],W(far+3*i),'far%d'%i))
    def dec(a,sg,ptr=None):
        if a in txt:return
        t=T(a);out=[];txt[a]=None
        while 1:
            p=(t.a,t.b)
            s=t.sym()
            if s==0:t.align();break
            if s==0xd:
                t.align();y=t.a;n=ilen(t.a);out.append(('op',d[t.a:t.a+n],t.a));handle(sg,y,out);t.a+=n;t.b=0;continue
            if s in(0xe,0xf):warn.append(('bad',hex(a)));break
            out.append(s)
            if len(out)>60000:warn.append(('long',hex(a)));break
        txt[a]=(sg,t.a,out)
    def ilen(a):
        op=d[a]
        lo=op&0x1f
        if op<0x20:
            jl=1 if op<0x10 else 2
            if lo&15==0:return 1+jl
            if lo&15 in(2,3):return (2 if d[a+1]==0 else 3)+jl
            if lo&15 in(4,5,6,7):return 3+jl
            if lo&15 in(8,9,10,11):return 2+jl
            raise ValueError('op %02x at %x'%(op,a))
        if op==0x20:return 3
        if op in(0x22,0x29):return 2
        if op==0x23:return 1
        if op in(0x2e,0x2f,0x30):return 2 if d[a+1]==0 else 3
        if op in(0x25,0x26,0x2b,0x82,0x81):return 3
        if op in(0x27,0x28,0x2c):return 4
        if op in(0x83,0x84,0x85,0x86):return 5
        if op==0x94:return 2+{0:2,2:2,6:1,0xc:2,0xd:2,0x15:2,0x1f:3,0x22:2,0x23:1,0x24:1,0x25:1,0x26:1}.get(d[a+1],0)
        if op>=0xea:raise ValueError('op %02x at %x'%(op,a))
        if op in N:return 1+N[op]
        raise ValueError('op %02x at %x'%(op,a))
    swi=[]
    def handle(sg,a,ctx=None):
        """returns list of successors (abs addr) and handles text"""
        b=seg[sg];op=d[a];n=ilen(a);nx=a+n;su=[nx]
        if op<0x20:
            if op<0x10:
                v=d[nx-1];t=nx+v if v<128 else nx+v-256
            else:t=b+W(nx-2)
            su=[t] if op in(0,0x10) else [nx,t]
            # odd 1x abs ok
        elif op==0x20:su=[nx,b+W(a+1)]
        elif op in(0x21,0x24):su=[]
        elif op==0x22 and d[a+1]>9:warn.append(('far?',hex(a),d[a+1],sg))
        elif op==0x22:wl.append((d[far+3*d[a+1]+2],W(far+3*d[a+1]),'far'))
        elif op==0x29:wl.append((d[a+1],0,'seg'));su=[]
        elif op in(0x25,0x26,0x27,0x28,0x2b,0x2c):
            swi.append((sg,op,a,b+W(nx-2)));su=[nx] if op in(0x26,0x28) else []
            if op in(0x25,0x26,0x27,0x28):su+=['tab',b+W(nx-2)]
        elif op in(0x81,0x83,0x85):
            try:dec(b+W(nx-2),sg)
            except Exception as e:warn.append(('txt',hex(a),hex(op),repr(e)))
        elif op in(0x82,0x84,0x86) or op==0x94 and d[a+1]==0:swi.append((sg,op,a,b+W(nx-2)))
        return su
    tabs={}
    def walk(sg,a0,why):
        st=[a0]
        while st:
            a=st.pop()
            while 1:
                if a in ins:break
                try:n=ilen(a)
                except ValueError as e:warn.append((str(e),why,sg));break
                ins[a]=(sg,n)
                su=handle(sg,a)
                if 'tab' in su:tabs[su[-1]]=sg;su=su[:-2]
                if not su:break
                st+=su[1:];a=su[0]
    done=set()
    def tabread(sg,t,kind):
        # entries until table meets code/text or min target
        out=[];a=t;mn=1<<30
        b=seg[sg]
        while a<mn and a not in ins and a not in txt and len(out)<64:
            v=b+W(a)
            if v>=seg[sg+1] or v<b:break
            out.append(v)
            if v>t:mn=min(mn,v)
            a+=2
        return out
    while wl or 1:
        while wl:
            s,o,w=wl.pop()
            if (s,o) in done:continue
            done.add((s,o))
            if s>=nseg or w=='far' and 0:warn.append(('badseg',s,o,w));continue
            walk(s,seg[s]+o,w)
        ch=False
        for s,op,a,t in list(swi):
            if (t,op) in done:continue
            done.add((t,op));ch=True
            e=tabread(s,t,op);tables.append((s,op,a,t,e))
            for v in e:
                if op in(0x25,0x26,0x27,0x28):walk(s,v,'tab')
                elif op in(0x82,0x84,0x86,0x94):
                    try:dec(v,s)
                    except Exception as ex:warn.append(('tabtxt',hex(a),repr(ex)))
        if not ch and not wl:break
    dic=[];
    for i in range(480):
        o=W(0xbc00+2*i)
        if i and 0xbc00+2*i>=0xbc00+W(0xbc00):break
        t=T(0xbc00+o);out=[]
        while 1:
            s=t.sym()
            if s==0:break
            out.append(s)
        dic.append(out)
    pickle.dump((seg,ins,txt,tables,dic,warn),open('/tmp/ext.pkl','wb'))
    print('ins',len(ins),'txt',len(txt),'dic',len(dic),'warn',len(warn));print(warn[:25])
    cov=sum(n for s,n in ins.values());tb=sum((v[1]-a) for a,v in txt.items() if v)
    print('code bytes',cov,'text bytes',tb,'of',0x14af2d-seg[0])
    print('syms',sum(len(v[2]) for v in txt.values() if v))
    print(collections.Counter(d[a] for a in ins).most_common(30))
    print([(s,hex(op),len(e)) for s,op,a,t,e in tables][:60])
