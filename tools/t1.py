import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
s=Snes('/home/claude/tsuki/rom/jp.sfc');ims=[]
for i in range(24):
    s.run(120);ims.append(s.img().copy())
    if i>10:s.press('start' if i%2 else 'a')
sheet(ims,'/tmp/s.png',6)
