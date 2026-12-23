import pickle,random,collections,MeCab,unicodedata
best=pickle.load(open('/tmp/ocr.pkl','rb'))
seg,ins,txt,tb,dic,w=pickle.load(open('/tmp/ext.pkl','rb'))
K="0123456789"
def k(c):return 0x4e00<=ord(c)<=0x9fff or c=='々'
# manual rows for non-kanji (0..216)
rows=["▽0123456789VWXZヴあいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんぁぃ",
"ぅぇぉっゃゅょゎがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽ「」『』、。（）…―？！⁉‼・：‥／｜～"]
cur=[b[0][0] for b in best]
json=None
T=MeCab.Tagger('-r /dev/null -d /var/lib/mecab/dic/ipadic-utf8 -F "" -E "%pc\\n"')
streams=[]
def expand(o):
    r=[]
    for s in o:
        if isinstance(s,tuple) :r.append(-1)
        elif s<16:r.append(-1 if s in(0,1,2,8) else -2)
        elif s>=0xa00:
            if s-0xa00<len(dic):r+= [x-16 for x in dic[s-0xa00] if x>=16 and x<0xa00]
        else:r.append(s-16)
    return [x for x in r if x!=-2]
for a,v in txt.items():
    if v and len(v[2])>60:streams.append(expand(v[2]))
occ=collections.defaultdict(list)
random.seed(1)
for si,s in enumerate(streams):
    for i,x in enumerate(s):
        if x>=0:occ[x].append((si,i))
import glob
fq=collections.Counter()
for f in glob.glob('/usr/share/mecab/dic/ipadic/*.csv'):
    if 'name' in f or 'place' in f or 'org' in f or 'proper' in f:continue
    for l in open(f,encoding='euc_jp',errors='ignore'):
        w=l.split(',')[0]
        for ch in w:
            if k(ch):fq[ch]+=1
import math
def PR(q):
    j=q.encode('euc_jp','ignore');l2=len(j)==2 and j[0]>=0xd0
    return -900*math.log(fq[q]+.3)+(1500 if l2 else 0)
def run(first):
    ch=0
    order=sorted(occ,key=lambda g:-len(occ[g]))
    for g in order:
        if g<224 or g>=len(best):continue
        c=[(q,sc) for q,sc in best[g] if k(q) and sc>best[g][0][1]-.17][:18]
        if len(c)<2:continue
        oc=occ[g];oc=random.sample(oc,10) if len(oc)>10 else oc
        tot=[]
        for q,sc in c:
            t=0
            for si,i in oc:
                s=streams[si];a=i;b=i+1
                while a>0 and i-a<9 and s[a-1]>=0:a-=1
                while b<len(s) and b-i<9 and s[b]>=0:b+=1
                z=''.join(q if x==g else cur[x] for x in s[a:b] if x<len(cur))
                t+=float(T.parse(z).strip() or 0)
            tot.append((t/len(oc)-sc*WS+PR(q),q))
        n=min(tot)[1]
        if n!=cur[g]:ch+=1;cur[g]=n
    return ch
if __name__=='__main__':
    import os
    man=pickle.load(open('/tmp/man.pkl','rb')) if os.path.exists('/tmp/man.pkl') else {}
    for i,c in man.items():cur[i]=c
    WS=70000
    for r in range(3):print(run(r))
    pickle.dump(cur,open('/tmp/cur.pkl','wb'))
    for r in range(0,2384,64):print('%4d'%r,''.join(cur[r:r+64]))
