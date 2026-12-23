import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
import build,dump
T=build.load();S=set(map(int,sys.argv[1:]))
D={k:v for k,v in T.items() if k in dump.T and dump.T[k][0] in S};build.valida(D)
for a,(t,f) in D.items():build.enc(build.norm(t),hex(a))
F=[a for a in dump.T if dump.T[a][0] in S and a not in T];print(len(D),'faltan',[hex(a) for a in F])
import re
for a,(t,f) in D.items():
    if re.search(r'--\n?$',dump.T[a][1]) and not re.search(r'\n--\n$',t):print('fin de pagina',hex(a),repr(t[-20:]))
    if re.search('[぀-ヿ一-鿿]',t):print('JP',hex(a))
    n=lambda x:len(re.findall(r'\n--(?=\n|$)',x))
    if n(t)!=n(dump.T[a][1]):print('paginas',hex(a),n(dump.T[a][1]),n(t))
