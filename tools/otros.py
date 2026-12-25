import sys,random;sys.path.insert(0,'/home/claude/tsuki/tools')
from snes import *
class Lite(Snes):
    def __init__(s,rom,lib):
        s.L=L=C.CDLL(lib);s.keys=set();s.fc=0;s.fmt=0;s.raw=None
        s.sysd=C.create_string_buffer(b'/tmp')
        def env(c,p):
            if c in(9,31,30):C.cast(p,C.POINTER(C.c_char_p))[0]=b'/tmp';return True
            if c==10:return True
            return False
        s.cb=[CB_ENV(env),CB_V(s.vid),CB_A(lambda a,b:None),CB_AB(lambda d,n:n),CB_P(lambda:None),CB_I(s.inp)]
        for n,c in zip('environment video_refresh audio_sample audio_sample_batch input_poll input_state'.split(),s.cb):getattr(L,'retro_set_'+n)(c)
        L.retro_init();d=open(rom,'rb').read();s.d=C.create_string_buffer(d,len(d));gi=GI(b'/tmp/x.sfc',C.cast(s.d,C.c_void_p),len(d),None)
        L.retro_load_game.restype=C.c_bool;print(lib.split('/')[-1],'carga',L.retro_load_game(C.byref(gi)))
    def inp(s,port,dev,i,id):
        if port or id==256:return 0
        return int(any(B[k]==id for k in s.keys))
s=Lite(sys.argv[1],sys.argv[2]);ims=[]
for t in ".760 start .200 start .400 start .300 * start start .60 start .60 * a .200 a .60 a .120 * b .200 * a .300 *".split():
    if t[0]=='.':s.run(int(t[1:]))
    elif t=='*':ims.append(s.img())
    else:s.press(t,4,16)
random.seed(1)
for i in range(900):
    s.press(random.choice(['a','a','a','down']),3,7)
    if i%180==179:ims.append(s.img())
sheet(ims,sys.argv[3],5)
