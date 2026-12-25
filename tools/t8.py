import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
s=Snes('/home/claude/tsuki/rom/jp.sfc');s.dbg(1)
for t in ".760 start .200 start .400 start .300 start .260".split():
    s.run(int(t[1:])) if t[0]=='.' else s.press(t,4,16)
print(bytes(s.ram[0x500:0x540]).hex(' '));print({hex(int(x)) for x in s.wpc[0x7e0500:0x7e0514]}|{hex(int(x)) for x in s.wpc[0x500:0x514]}|{hex(int(x)) for x in s.wpc[0x300500:0x300514]})
