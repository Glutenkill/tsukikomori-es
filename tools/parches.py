R='/home/claude/tsuki/'
S0=0x7db07
FILAS=["ABCDEFGHIJKL","MNÑOPQRSTUVW","XYZÁÉÍÓÚÜÇ-'","abcdefghijkl","mnñopqrstuvw","xyzáéíóúüç.♪","0123456789!?","           \0"]
def apply(d,enc):
    def p(a,new,old=None):
        new=bytes.fromhex(new) if isinstance(new,str) else new
        if old is not None:
            o=bytes.fromhex(old);assert d[a:a+len(o)]==o,(hex(a),d[a:a+len(o)].hex(),old)
        d[a:a+len(new)]=new
    rel=lambda a:(a-S0).to_bytes(2,'little')
    e1=lambda t:enc(t)[:-1]
    # --- tablas del motor
    t=b''.join((e1(c) if c not in ' \0' else b'\0') for f in FILAS for c in f)
    assert len(t)==96;open(R+'build/teclas.bin','wb').write(t)
    pad=lambda t,n:(enc(t)+bytes(n))[:n]
    open(R+'build/nombres.bin','wb').write(pad('Maeda',10)+pad('Yoko',10))
    for n,t in(('txcap','Cap. '),('txfin','Final'),('txvue','Vuelta')):open(R+'build/%s.bin'%n,'wb').write(enc(t))
    # --- texto de paginas de opciones (RAM 0514/0524)
    d[0x81100:0x81110]=pad(' Ver más',16);d[0x81110:0x81120]=pad(' Volver',16)
    p(0x7ddd6,rel(0x81100),'e323');p(0x7ddda,rel(0x81110),'ec23')
    # --- entrada de nombre
    p(0x7ffb4,'978c0e','978c08');p(0x7ffb9,b'\x05'+rel(0x802de),'05d727')
    p(0x7ffbc,'978c16','978c10');p(0x7ffbf,b'\x85\x10\x05'+rel(0x802e1),'850e05')
    p(0x7ffc4,b'\x97\x8c\x1e\x20'+rel(0x80348)+b'\x00'+bytes([0x7ffe0-0x7ffcc]),'978c18')
    sub=b''
    for i in range(8):sub+=bytes([0x85,4,8+2*i])+rel(0x80400+i*4)
    p(0x80348,sub+b'\x21')
    p(0x7fff5,'1e','de')                       # x inicial
    p(0x800fe,'0503ce','05039e');p(0x80102,'0504ae','0504bc')
    p(0x8006f+5,'10');p(0x80075,'0503de','0503ee');p(0x8007b,'1e','9e')
    p(0x80084,'05030e','05038e');p(0x8008a,'ce','de')
    p(0x80092,'10','0e');p(0x80093,'0504be','0504ca')
    p(0x800a1,'f0','f2');p(0x800a2,'05042e','050430');p(0x800a8,'ae','bc')
    p(0x8012b,'14fe08','14fe04')
    p(0x80130,bytes([0x32,6,0,0,0x80168-0x80135]),'0603be0907')
    p(0x8017e,'05fd08','05fd04');p(0x8019f,'05fe08','05fe04')
    p(0x801a5,'ce','9e');p(0x801a8,'ae','bc')
    p(0x800cf,'350c','3505');p(0x800da,'5d','40');p(0x800dc,'1c','1e')
    p(0x8026d,b'\x85\x10\x03','850c03');p(0x80281,b'\x85\x10\x03','850c03')
    p(0x80266,b'\x85\x04\x03','850203');p(0x8027a,b'\x85\x04\x03','850203')
    p(0x80289,'978c0e','978c08');p(0x80292,'978c16','978c10');p(0x80295,b'\x85\x10\x05','850e05')
    # --- titulo: nombre romanizado y firma (BG3)
    sub=(b'\x97\x8c\xc8\xa5\x00\x85\x05\x19'+rel(0x80424)+b'\x97\x8c\x00\x21')
    p(0x80500,sub)
    p(0x7dd8d,b'\x20'+rel(0x80500),'978c00')

    # --- rollo de creditos: centrado, vuelta de tiles
    import font,re,pickle,struct
    w=font.widths();X=bytearray()
    for i in range(37):
        a=S0+d[S0+0x1811+2*i]+256*d[S0+0x1812+2*i]
        t=re.search(r'@%x\n<a5..><a6..>(.*)'%a,open(R+'guion/creditos.txt',encoding='utf8').read())[1]
        X.append(round((256-sum(w[font.IDX[c]] for c in t))/2)>>3)
    open(R+'build/rollx.bin','wb').write(X)
    p(0x7ed57,'0be004','0bf004');p(0x7ed5a,'9301','9429')
    p(0x7ed83,'0be002','0be602');p(0x7eda5,'0be002','0be602')
    # --- graficos nuevos (logotipo y rotulos) en $46+
    import gfx
    at=0x7a0000
    for (b,i),x in pickle.load(open(R+'build/arte.pkl','rb')).items():
        if (at&0xffff)+len(x)>0xfff0:at=(at|0xffff)+1
        d[at:at+len(x)]=x;t=gfx.tabla(b)+3*(i-1);d[t:t+3]=bytes([at&255,at>>8&255,at>>16]);at+=len(x)
    print('graficos hasta %x'%at)
