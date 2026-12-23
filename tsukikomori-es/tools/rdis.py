import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from d65 import dis1,off
import pickle
d=open('/home/claude/tsuki/rom/jp.sfc','rb').read()
W=lambda a:d[off(a)]|d[off(a)+1]<<8
code={};ret={};refs={}
sys.setrecursionlimit(100000)
def func(a,m,x,stack=()):
    """disasm function; returns (m,x) at rts"""
    k=(a,m,x)
    if k in ret:return ret[k]
    ret[k]=None;wl=[(a,m,x)];seen=set();r=None
    while wl:
        a,m,x=wl.pop()
        while (a,m,x) not in seen and (a&0xffff)>=0x100:
            seen.add((a,m,x));op=d[off(a)]
            if op in(0,2,0x42,0xdb):break
            sz,s,v=dis1(d,a,m,x)
            if a not in code:code[a]=(sz,s,m,x)
            na=(a&0xff0000)|((a+sz)&0xffff)
            if op==0xc2:
                if v&0x20:m=2
                if v&0x10:x=2
            elif op==0xe2:
                if v&0x20:m=1
                if v&0x10:x=1
            elif op in(0x60,0x6b,0x40):
                r=(m,x);break
            elif op in(0x20,0x22):
                t=v if op==0x22 else (a&0xff0000)|v
                refs.setdefault(t,set()).add(a)
                if (t&0x7f0000)!=0x7e0000 and (t>>16)>=0xc0 or (t>>16)==0:
                    q=func(t,m,x)
                    if q:m,x=q
            elif op in(0x10,0x30,0x50,0x70,0x90,0xb0,0xd0,0xf0):
                refs.setdefault(v,set()).add(a);wl.append((v,m,x))
            elif op in(0x80,0x82,0x5c,0x4c):
                t=v if op!=0x4c else (a&0xff0000)|v
                refs.setdefault(t,set()).add(a);na=t
            elif op in(0x6c,0x7c,0xdc):break
            a=na
    ret[k]=r;return r
def tab(t,n):return [W(t+2*i) for i in range(n)]
if __name__=='__main__':
    func(0xc01ec0,1,2)
    for v in tab(0xc02046,0x118//1 if False else 256):
        if v>=0x1f00:func(0xc00000|v,1,2)
    for t,n in((0xc0221a,43),(0xc042b0,16),(0xc06d6a,9),(0xc0411b,20),(0xc07ef7,40),(0xc07f47,40),(0xc07e7f,40)):
        for v in tab(t,n):
            if v>0x200:func(0xc00000|v,1,2)
    import re
    for i in range(0xc02000,0xc0a200):
        if d[off(i)]==0xa2 and d[off(i)+3:off(i)+5]==b'\x86\0':func(0xc00000|W(i+1),1,2)
        if d[off(i)]==0xa9 and d[off(i)+3:off(i)+5]==b'\x85\0':func(0xc00000|W(i+1),1,2)
    pickle.dump((code,refs),open('/tmp/code.pkl','wb'))
    import os
    out=open('/home/claude/tsuki/code.asm','w');p=None
    for a in sorted(code):
        sz,s,m,x=code[a]
        if a in refs or p!=a:out.write(('' if p==a else '\n')+'%06x: ; <- %s\n'%(a,' '.join('%04x'%(q&0xffff) for q in sorted(refs.get(a,[]))[:8])))
        out.write(' %04x %-9s%s\n'%(a&0xffff,d[off(a):off(a)+sz].hex(),s));p=a+sz
    print(len(code))
