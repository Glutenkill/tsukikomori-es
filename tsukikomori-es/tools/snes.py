import ctypes as C, numpy as np, sys
from PIL import Image
CB_ENV=C.CFUNCTYPE(C.c_bool,C.c_uint,C.c_void_p);CB_V=C.CFUNCTYPE(None,C.c_void_p,C.c_uint,C.c_uint,C.c_size_t)
CB_A=C.CFUNCTYPE(None,C.c_int16,C.c_int16);CB_AB=C.CFUNCTYPE(C.c_size_t,C.c_void_p,C.c_size_t);CB_P=C.CFUNCTYPE(None)
CB_I=C.CFUNCTYPE(C.c_int16,C.c_uint,C.c_uint,C.c_uint,C.c_uint)
class GI(C.Structure):_fields_=[('path',C.c_char_p),('data',C.c_void_p),('size',C.c_size_t),('meta',C.c_char_p)]
B=dict(b=0,y=1,select=2,start=3,up=4,down=5,left=6,right=7,a=8,x=9,l=10,r=11)
class Snes:
    def __init__(s,rom,lib='/home/claude/tsuki/emu/libretro/snes9x_libretro.so'):
        s.L=L=C.CDLL(lib);s.keys=set();s.frame=None;s.fmt=0;s.fc=0
        s.cb=[CB_ENV(s.env),CB_V(s.vid),CB_A(lambda a,b:None),CB_AB(lambda d,n:n),CB_P(lambda:None),CB_I(s.inp)]
        for n,c in zip('environment video_refresh audio_sample audio_sample_batch input_poll input_state'.split(),s.cb):getattr(L,'retro_set_'+n)(c)
        L.retro_init();d=open(rom,'rb').read() if isinstance(rom,str) else bytes(rom)
        s.d=C.create_string_buffer(d,len(d));gi=GI(b'x.sfc',C.cast(s.d,C.c_void_p),len(d),None)
        assert L.retro_load_game(C.byref(gi))
        L.retro_get_memory_data.restype=C.c_void_p;L.retro_serialize_size.restype=C.c_size_t
        mk=lambda t,n:np.ctypeslib.as_array(C.cast(L.retro_get_memory_data(t),C.POINTER(C.c_uint8)),(n,))
        s.ram=mk(2,0x20000);s.vram=mk(3,0x10000)
        try:s.sram=mk(0,0x2000)
        except Exception:s.sram=None
        g=lambda n:np.ctypeslib.as_array((C.c_uint32*(1<<24)).in_dll(L,'retro_dbg_'+n))
        s.cov,s.rpc,s.wpc,s.log=map(g,('cov','rpc','wpc','log'))
    def env(s,c,p):
        if c==10:s.fmt=C.cast(p,C.POINTER(C.c_int))[0];return True
        return False
    def vid(s,d,w,h,p):
        if d:s.raw=(C.string_at(d,p*h),w,h,p)
    def inp(s,port,dev,i,id):
        if port:return 0
        if id==256:return sum(1<<B[k] for k in s.keys)
        return int(any(B[k]==id for k in s.keys))
    def run(s,n=1,*k):
        s.keys=set(k)
        for _ in range(n):s.L.retro_run();s.fc+=1
        s.keys=set()
    def press(s,k,hold=4,wait=10):s.run(hold,k);s.run(wait)
    def dbg(s,v):s.L.retro_dbg_enable(int(v))
    def setv(s,n,v):C.c_uint32.in_dll(s.L,'retro_dbg_'+n).value=v
    def getv(s,n):return C.c_uint32.in_dll(s.L,'retro_dbg_'+n).value
    def brk(s,pc,mx=1<<23,trace=0):s.setv('brk',pc);s.setv('n',0);s.setv('max',mx);s.setv('trace',trace)
    def hits(s):return s.log[:s.getv('n')].reshape(-1,8).copy()
    def img(s):
        b,w,h,p=s.raw;a=np.frombuffer(b,'<u2').reshape(h,p//2)[:,:w]
        r=np.stack([(a>>11)<<3,((a>>5)&63)<<2,(a&31)<<3],-1).astype('u1');return Image.fromarray(r)
    def shot(s,f):s.img().save(f)
    def save(s):
        n=s.L.retro_serialize_size();b=C.create_string_buffer(n);s.L.retro_serialize(b,C.c_size_t(n));return b.raw
    def load(s,b):s.L.retro_unserialize(b,C.c_size_t(len(b)))
def sheet(ims,f,cols=4,sc=1):
    w=max(i.width for i in ims);h=max(i.height for i in ims);r=-(-len(ims)//cols)
    o=Image.new('RGB',(cols*w+4*cols,r*(h+4)),(90,0,90))
    for n,i in enumerate(ims):o.paste(i,(n%cols*(w+4),n//cols*(h+4)))
    if sc!=1:o=o.resize((int(o.width*sc),int(o.height*sc)),0)
    o.save(f)
