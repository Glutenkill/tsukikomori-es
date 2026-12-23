import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
s=Snes(sys.argv[1] if sys.argv[1][0]=='/' else '/home/claude/tsuki/'+sys.argv[1])
for t in ".760 start .200 start .400 start .300 start start .60 start .60".split():
    s.run(int(t[1:])) if t[0]=='.' else s.press(t,4,16)
s.ram[0x3f4]=7;s.press('left' if 'jp' in sys.argv[1] else 'down',4,16);s.press('a',4,16)
ims=[]
for i in range(int(sys.argv[3])):
    s.run(int(sys.argv[4]));ims.append(s.img())
for k in range(0,len(ims),42):sheet(ims[k:k+42],sys.argv[2]+'%d.png'%(k//42),7,.8)
print(bytes(s.ram[0x7e]).hex(),bytes(s.ram[0xb1:0xb9]).hex())
