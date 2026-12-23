import pickle
G=pickle.load(open('/home/claude/tsuki/glyphs.pkl','rb'))
seg,ins,txt,tb,dic,w=pickle.load(open('/tmp/ext.pkl','rb'))
C={1:'\n',2:'\n--\n',3:'·',4:'↓\n',5:'{N}',6:'{A}',7:'{7}',8:'{OPC}'}
def dec(o):
    r=''
    for s in o:
        if isinstance(s,tuple):r+='<%s>'%s[1].hex()
        elif s<16:r+=C.get(s,'{%x}'%s)
        elif s>=0xa00:r+=dec(dic[s-0xa00])
        else:r+=G[s-16]
    return r
T={a:(v[0],dec(v[2])) for a,v in txt.items() if v}
if __name__=='__main__':
    import collections,re,sys
    n=collections.Counter();c=collections.Counter()
    for a,(s,t) in T.items():
        q=re.sub(r'<.*?>|[·↓\n-]|\{.*?\}','',t);n[s]+=len(q);c[s]+=1
    print(sum(n.values()));print([(s,c[s],n[s]) for s in sorted(n)])
    print(collections.Counter(x for v in txt.values() if v for x in v[2] if not isinstance(x,tuple) and x<16))
