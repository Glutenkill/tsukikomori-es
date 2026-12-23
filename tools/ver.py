import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from dump import *
s=int(sys.argv[1]);i=int(sys.argv[2]);j=int(sys.argv[3])
L=[a for a in sorted(T) if T[a][0]==s]
if __name__=='__main__':
    for a in L[i:j]:print('@%x'%a);print(T[a][1].replace('\u3000',' '))
