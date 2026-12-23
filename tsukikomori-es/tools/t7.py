import sys;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
def go(rom,out,seq,cols=6):
    s=Snes(rom);ims=[]
    for tok in seq.split():
        if tok[0]=='.':s.run(int(tok[1:]))
        elif tok=='*':ims.append(s.img())
        else:s.press(tok,4,16)
    sheet(ims,out,cols);return s
if __name__=='__main__':
    rom=sys.argv[1];go(rom,sys.argv[2],sys.argv[3],int(sys.argv[4]) if len(sys.argv)>4 else 6)
