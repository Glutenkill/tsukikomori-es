import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
s=Snes(sys.argv[1] if len(sys.argv)>1 else '/home/claude/tsuki/build/es.sfc');ims=[]
for i in range(20):
    s.run(100);ims.append(s.img())
    if i>12:s.press('a')
sheet(ims,'/tmp/s.png',5)
