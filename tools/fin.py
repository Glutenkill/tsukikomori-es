import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
lib=sys.argv[2] if len(sys.argv)>2 else None
s=Snes('/home/claude/tsuki/build/es.sfc',lib) if lib else Snes('/home/claude/tsuki/build/es.sfc')
ims=[]
s.run(760);s.press('start');s.run(200);s.press('start')
for n in(500,300,300):s.run(n);ims.append(s.img().resize((512,448),0))
s=None
s=Snes('/home/claude/tsuki/build/es.sfc',lib) if lib else Snes('/home/claude/tsuki/build/es.sfc')
for t in ".760 start .200 start .400 start .300 start start .60 start .60".split():
    s.run(int(t[1:])) if t[0]=='.' else s.press(t,4,16)
s.ram[0x3f4]=7;s.press('down',4,16);s.press('a',4,16)
for n in(1130,6600,22500):s.run(n);ims.append(s.img().resize((512,448),0))
s.press('start');s.run(500);ims.append(s.img().resize((512,448),0))
s.press('start');s.run(300);ims.append(s.img().resize((512,448),0))
s.press('start');s.run(300);ims.append(s.img().resize((512,448),0))
sheet(ims,sys.argv[1],3)
