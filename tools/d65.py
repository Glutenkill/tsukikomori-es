import sys
O="""brk b|ora (d,x)|cop b|ora d,s|tsb d|ora d|asl d|ora [d]|php|ora #m|asl a|phd|tsb w|ora w|asl w|ora l
bpl r|ora (d),y|ora (d)|ora (d,s),y|trb d|ora d,x|asl d,x|ora [d],y|clc|ora w,y|inc a|tcs|trb w|ora w,x|asl w,x|ora l,x
jsr w|and (d,x)|jsl l|and d,s|bit d|and d|rol d|and [d]|plp|and #m|rol a|pld|bit w|and w|rol w|and l
bmi r|and (d),y|and (d)|and (d,s),y|bit d,x|and d,x|rol d,x|and [d],y|sec|and w,y|dec a|tsc|bit w,x|and w,x|rol w,x|and l,x
rti|eor (d,x)|wdm b|eor d,s|mvp q|eor d|lsr d|eor [d]|pha|eor #m|lsr a|phk|jmp w|eor w|lsr w|eor l
bvc r|eor (d),y|eor (d)|eor (d,s),y|mvn q|eor d,x|lsr d,x|eor [d],y|cli|eor w,y|phy|tcd|jml l|eor w,x|lsr w,x|eor l,x
rts|adc (d,x)|per R|adc d,s|stz d|adc d|ror d|adc [d]|pla|adc #m|ror a|rtl|jmp (w)|adc w|ror w|adc l
bvs r|adc (d),y|adc (d)|adc (d,s),y|stz d,x|adc d,x|ror d,x|adc [d],y|sei|adc w,y|ply|tdc|jmp (w,x)|adc w,x|ror w,x|adc l,x
bra r|sta (d,x)|brl R|sta d,s|sty d|sta d|stx d|sta [d]|dey|bit #m|txa|phb|sty w|sta w|stx w|sta l
bcc r|sta (d),y|sta (d)|sta (d,s),y|sty d,x|sta d,x|stx d,y|sta [d],y|tya|sta w,y|txs|txy|stz w|sta w,x|stz w,x|sta l,x
ldy #x|lda (d,x)|ldx #x|lda d,s|ldy d|lda d|ldx d|lda [d]|tay|lda #m|tax|plb|ldy w|lda w|ldx w|lda l
bcs r|lda (d),y|lda (d)|lda (d,s),y|ldy d,x|lda d,x|ldx d,y|lda [d],y|clv|lda w,y|tsx|tyx|ldy w,x|lda w,x|ldx w,y|lda l,x
cpy #x|cmp (d,x)|rep #b|cmp d,s|cpy d|cmp d|dec d|cmp [d]|iny|cmp #m|dex|wai|cpy w|cmp w|dec w|cmp l
bne r|cmp (d),y|cmp (d)|cmp (d,s),y|pei d|cmp d,x|dec d,x|cmp [d],y|cld|cmp w,y|phx|stp|jml [w]|cmp w,x|dec w,x|cmp l,x
cpx #x|sbc (d,x)|sep #b|sbc d,s|cpx d|sbc d|inc d|sbc [d]|inx|sbc #m|nop|xba|cpx w|sbc w|inc w|sbc l
beq r|sbc (d),y|sbc (d)|sbc (d,s),y|pea w|sbc d,x|inc d,x|sbc [d],y|sed|sbc w,y|plx|xce|jsr (w,x)|sbc w,x|inc w,x|sbc l,x""".replace('\n','|').split('|')
def off(a):return a&0x3fffff
def dis1(d,a,m,x):
    o=off(a);t=O[d[o]].split();n=t[0]
    if len(t)==1:return 1,n,None
    f=t[1]
    if f=='a':return 1,n+' a',None
    import re
    k=re.search(r'[bdwlrRqmx]',f).group()
    if f[0]=='#':k=f[1]
    sz={'b':1,'d':1,'w':2,'l':3,'r':1,'R':2,'q':2,'m':m,'x':x}[k];v=int.from_bytes(d[o+1:o+1+sz],'little')
    if k=='r':v=(a&0xff0000)|((a+2+(v^128)-128)&0xffff);return 2,n+' $%06x'%v,v
    if k=='R':v=(a&0xff0000)|((a+3+(v^32768)-32768)&0xffff);return 3,n+' $%06x'%v,v
    return sz+1,n+' '+f.replace(k,'$%0*x'%(sz*2,v),1),v
def dis(d,a,n,m=2,x=2,stop=False):
    for _ in range(n):
        sz,s,v=dis1(d,a,m,x);o=off(a);op=d[o]
        print('%04x %-9s%s'%(a&0xffff,d[o:o+sz].hex(),s))
        if op==0xc2:
            if v&0x20:m=2
            if v&0x10:x=2
        if op==0xe2:
            if v&0x20:m=1
            if v&0x10:x=1
        if op in(0x60,0x6b,0x40,0x4c,0x80,0x6c,0x7c):m=1
        a+=sz
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read();a=int(sys.argv[2],16);n=int(sys.argv[3]);w=[int(c) for c in(sys.argv[4] if len(sys.argv)>4 else '22')]
    dis(d,a,n,*w)
