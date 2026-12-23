; Tsukikomori ES - motor de texto horizontal VWF
exhirom
!cnt   = $1B00     ; contador velocidad
!w     = $1B02     ; ancho actual
!t0    = $1B04
!shift = $1B06
!base  = $1B08
!rows  = $1B0A
!lo    = $1B0C
!savX  = $1B0E
!sav89 = $1B10
!nt    = $1B12
!hi    = $1B14
!sv87  = $1B16
!cu89  = $1B18
!gb    = $1B40
!top   = $1B1A     ; siguiente tile por limpiar (*16)
!mono  = $1B1C
!moff  = $1B1E
!ni    = $1B20
!nom   = $1B90     ; cadena temporal
!fx    = $1BB0
!ftile = $1BB1

FONT   = $410000
org $400000
WIDTH: incbin build/width.bin
org $400200
TIDX: incbin build/tidx.bin
org $410000
incbin build/font.bin

; ------------------------------------------------ ganchos
org $C06D5C
  jmp decod
org $C041D4
  jsr redir : nop : nop
org $C0699F
  jsr redir : nop : nop
org $C06ACD
  jsr redir
org $C06F27
  jsr redir : nop : nop
org $C042B2           ; tabla de control: 1=linea 2=pagina
  dw ctl_nl, ctl_pg
org $C042CC
  jmp dibuja
org $C04272
  jsr espera
org $C04285
  jsr espera
org $C06263
  jmp cursor
org $C065E4
  jmp mide
org $C064DA          ; opciones: abajo/izq = siguiente, arriba/der = anterior
  bit.b #$06
org $C064F8
  bit.b #$09
org $C02C4A
  jmp nmimap
org $C071A6
  jmp mapall
org $C0717B
  jmp mapclr
org $C069D3
  jmp imprF
org $C06B00
  jmp imprH

org $C0419D          ; rollo de creditos: de horizontal a vertical
  inc
org $C041AB
  sta.w $2112
org $C041AF
  sta.w $2112

; ------------------------------------------------ codigo nuevo (hueco de los dibujos verticales)
org $C04432
decod:
  lda.w $0154
  bne .raw
  lda.b $b7
  beq .cero
  cmp.b #$40 : bcc .viejo
  cmp.b #$7e : bcs .viejo
.raw:
  lda.b [$b5],y
  iny
  rep #$20
  and.w #$00ff
  rts
.cero:                ; banco 0: diccionario (>=BC00) o RAM
  lda.b $b6
  bmi .viejo
  bra .raw
.viejo:
  phx
  tdc
  lda.b $b8
  asl
  tax
  jmp ($6d6a,x)

; tdc/adc b3/sta b7 + buscar traduccion
redir:
  tdc
  adc.b $b3
  sta.b $b7
  phy
  phx
  sec
  sbc.b #$c7
  bcc .no
  cmp.b #14
  bcs .no
  rep #$30
  and.w #$00ff
  asl
  tax
  lda.l TIDX+2,x
  sta.b $e2
  lda.l TIDX,x
  tax
.lp:
  cpx.b $e2
  bcs .no
  lda.l TIDX&$ff0000,x
  cmp.b $b5
  beq .si
  txa
  clc
  adc.w #5
  tax
  bra .lp
.si:
  lda.l (TIDX&$ff0000)+2,x
  sta.b $b5
  sep #$20
  lda.l (TIDX&$ff0000)+4,x
  sta.b $b7
.no:
  sep #$20
  plx
  ply
  lda.b $b7
  rts

; --- control 1: salto de linea.  X en $87
ctl_nl:
  ldx.b $87
  bne +
  lda.b $89
  bne +
  rts                 ; principio de pagina: ignorar
+ jsr nlinea
  rts
ctl_pg:
  lda.b $88
  ora.b $87
  bne +
  rts
+ jmp $61de
; salto de linea con cambio de pagina automatico. X=puntero -> X, $87
nlinea:
  stx.b $87
  jsr $61a8
  bcc +
  jsr $61de
  ldx.w #$0000
  stx.b $87
+ rts

; --- velocidad: espera una de cada dos letras
espera:
  xba
  inc.w !cnt
  lda.w !cnt
  lsr
  bcs +
  xba
  jmp $698e
+ rts

; --- A(16)=glifo, X=puntero (linea*400+2*px), DB=7e/00
dibuja:
  phy
  sta.w !t0
  jsr esjp
  bcc +
  lda.w #12
  sta.w !w
  sep #$20
  jmp .letra
+ phx
  tax
  sep #$20
  lda.l WIDTH,x
  plx
  sta.w !w
  stz.w !w+1
  lda.w !t0
  cmp.b #12           ; espacio
  bne .letra
  lda.b $89
  bne +
  ply                 ; espacio a principio de linea: nada
  rts
+ clc
  adc.w !w
  cmp.b #199
  bcs .finlin
  sta.b $89
  rep #$21
  txa
  adc.w !w
  adc.w !w
  tax
  sep #$20
  jsr palabra         ; cabe la palabra siguiente?
  ply
  rts
.finlin:
  jsr nlinea
  ply
  rts
.letra:
  lda.b $89
  clc
  adc.w !w
  cmp.b #201
  bcc +
  jsr nlinea
+ jsr pinta
  ply
  rts

; mide la palabra que viene en [$b5],y(pila) ; si no cabe, salta linea
; al entrar en la pila: ret(2) y(2)
palabra:
  lda.b $b7           ; solo texto nuevo o RAM
  bmi .fin
  lda.b $89
  sta.w !nt
  rep #$20
  lda $03,s
  tay
  sep #$20
  phx
  rep #$20
  lda.w #$0000
  tax
  sep #$20
.lp:
  lda.b [$b5],y
  iny
  cmp.b #$10
  bcc .ctl
  cmp.b #$1c          ; espacio (12+16)
  beq .cabe
  rep #$20
  and.w #$00ff
  sec
  sbc.w #$0010
  tax
  sep #$20
  lda.l WIDTH,x
  clc
  adc.w !nt
  sta.w !nt
  bcs .nocabe
  cmp.b #201
  bcc .lp
.nocabe:
  plx
  jmp nlinea
.ctl:
  cmp.b #$05
  beq .n5
  cmp.b #$06
  beq .n6
  cmp.b #$03          ; pausa: sigue midiendo
  beq .lp
  cmp.b #$04
  beq .lp
.cabe:
  plx
.fin:
  rts
.n5:
  ldx.w #$050a
  bra .nn
.n6:
  ldx.w #$0500
.nn:
  phy
.n2:
  lda.w $0000,x
  beq .n3
  inx
  phx
  rep #$20
  and.w #$00ff
  sec
  sbc.w #$0010
  tax
  sep #$20
  lda.l WIDTH,x
  plx
  clc
  adc.w !nt
  sta.w !nt
  bra .n2
.n3:
  ply
  lda.w !nt
  cmp.b #201
  bcs .nocabe
  bra .lp

; pinta glifo !t0 en X, avanza X y $89
pinta:
  stx.w !savX
  ; atributos de los tiles que toca
  rep #$20
  txa
  lsr
  pha
  and.w #$0007
  sta.w !shift
  pla
  lsr : lsr : lsr
  tax                 ; tile
  lda.w !shift
  clc
  adc.w !w
  dec
  lsr : lsr : lsr
  inc
  tay                 ; nº tiles
  sep #$20
  lda.b $82
- sta.l $7e3fa9,x
  inx
  dey
  bne -
  rep #$20
  jsr traeglifo       ; -> !gb: 16 filas de p0,p1
  lda.w !savX
  and.w #$fff0
  tay                 ; Y = destino
  ldx.w #$0000
  phb
  sep #$20
  lda.b #$7e
  pha
  plb
  rep #$20
.fila:
  lda.w !gb,x
  beq +
  jsr despl
  lda.w !hi+1
  ora.w $2001,y
  sta.w $2001,y
  lda.w !hi
  ora.w $2011,y
  sta.w $2011,y
  lda.w !lo+1
  ora.w $2021,y
  sta.w $2021,y
  rep #$20
+ lda.w !gb+2,x
  beq +
  jsr despl
  lda.w !hi+1
  ora.w $2002,y
  sta.w $2002,y
  lda.w !hi
  ora.w $2012,y
  sta.w $2012,y
  lda.w !lo+1
  ora.w $2022,y
  sta.w $2022,y
  rep #$20
+ iny
  iny
  inx
  inx
  inx
  inx
  cpx.w #32
  bne +
  tya
  clc
  adc.w #$1000-16
  tay
+ cpx.w #64
  bne .fila
  plb
  lda.w !savX
  clc
  adc.w !w
  adc.w !w
  tax
  sep #$20
  lda.b $89
  clc
  adc.w !w
  sta.b $89
  rts

; A = 16 px -> !hi(16) !lo(16) desplazado !shift ; sale con M=8
despl:
  stz.w !lo
  phy
  ldy.w !shift
  beq +
- lsr
  ror.w !lo
  dey
  bne -
+ ply
  sta.w !hi
  sep #$20
  rts

; M=16 entra y sale. copia el glifo a !gb
traeglifo:
  jsr esjp
  bcs .jp
  lda.b $83
  and.w #$0003
  cmp.w #$0003
  bne +
  lda.w #$0001
+ xba
  asl : asl : asl : asl : asl : asl
  sta.w !base
  lda.w !t0
  and.w #$00ff
  asl : asl : asl : asl : asl : asl
  clc
  adc.w !base
  tax
  ldy.w #$0000
- lda.l FONT,x
  sta.w !gb,y
  inx
  inx
  iny
  iny
  cpy.w #64
  bne -
  rts
#glifojp:
.jp:                  ; glifo japones original (texto aun sin traducir)
  lda.w #$b322
  sta.b $99
  sep #$20
  lda.b #$d4
  sta.b $9b
  rep #$20
  lda.w !t0
  asl : asl : asl : asl : asl
  bcc +
  inc.b $9b
+ tay
  ldx.w #$0000
- lda.b [$99],y
  xba
  sta.w !gb,x
  sta.b $e2
  lsr
  ora.b $e2
  asl.b $e2
  ora.b $e2
  sta.w !gb+2,x
  iny
  iny
  inx
  inx
  inx
  inx
  cpx.w #64
  bne -
  rts

; C=1 si el texto en curso es el original japones
esjp:                 ; conserva A(16)
  pha
  php
  sep #$20
  lda.b $b7
  beq .z
  cmp.b #$c0
  bcs .s
.n:
  plp
  pla
  clc
  rts
.z:
  lda.b $b6
  bpl .n
.s:
  plp
  pla
  sec
  rts

; ---------------------------------- espera de tecla con cursor
cursor:
  lda.b $89
  sta.w !sav89
  ldx.b $87
  stx.w !sv87
  cmp.b #190
  bcc +
  sbc.b #189
  rep #$21
  and.w #$00ff
  asl
  sta.b $e2
  lda.b $87
  sec
  sbc.b $e2
  sta.b $87
  sep #$20
  lda.b #189
  sta.b $89
+ lda.b #$01
  sta.b $be
  lda.b $89
  sta.w !cu89
  phy
.ciclo:
  rep #$20
  lda.b $87
  and.w #$fff0
  tax
  ldy.w #$0000
- lda.w $2001,x
  sta.w $5000,y
  lda.w $3001,x
  sta.w $5030,y
  inx
  inx
  iny
  iny
  cpy.w #$0030
  bne -
  lda.w $011b
  lsr : lsr : lsr : lsr
  and.w #$0001
  beq +
  lda.w #11
+ sta.w !t0
  lda.w #9
  sta.w !w
  ldx.b $87
  lda.b $b6           ; fuerza fuente nueva
  pha
  stz.b $b6
  sep #$20
  jsr pinta
  rep #$20
  pla
  sta.b $b6
  sep #$20
  lda.w !cu89
  sta.b $89
  ldx.w #$2c32
  stx.b $00
  lda.b #$02
  sta.b $e2
  jsr $6331
  php
  rep #$20
  lda.b $87
  and.w #$fff0
  tax
  ldy.w #$0000
- lda.w $5000,y
  sta.w $2001,x
  lda.w $5030,y
  sta.w $3001,x
  inx
  inx
  iny
  iny
  cpy.w #$0030
  bne -
  sep #$20
  plp
  bcs +
  jmp .ciclo
+ ply
  ldx.w !sv87
  stx.b $87
  lda.w !sav89
  sta.b $89
  jmp $630c

; ---------------------------------- medida de opciones
mide:
  cmp.w #$0a00
  bcc +
  jmp $6577
+ jsr esjp
  bcc +
  sep #$20
  lda.b #12
  bra ++
+ sec
  sbc.w #$0010
  phx
  tax
  sep #$20
  lda.l WIDTH,x
  plx
++
  sta.w !w
  stz.w !w+1
  clc
  adc.b $89
  cmp.b #201
  bcc +
  jmp $660a
+ sta.b $89
  rep #$21
  lda.b $87
  adc.w !w
  adc.w !w
  sta.b $87
  sep #$20
  jmp $65d2

; ---------------------------------- NMI: atributos del mapa (10 lineas)
!R0 = 4
!C0 = 3
nmimap:
  sep #$20
  lda.b #$80
  sta.w $2115
  rep #$20
  ldx.w #!R0*32+!C0
  lda.w #$3fa9
  sta.b $1d
.lp:
  stx.w $2116
  lda.w #$1900
  sta.w $4300
  lda.b $1d
  sta.w $4302
  lda.w #$197e
  sta.w $4304
  sep #$20
  stz.w $4306
  lda.b #$01
  sta.w $420b
  rep #$21
  txa
  adc.w #32
  tax
  sep #$20
  stx.w $2116
  ldy.w #$0000
- lda.b [$1d],y
  inc
  sta.w $2119
  iny
  cpy.w #25
  bne -
  rep #$21
  txa
  adc.w #32
  tax
  lda.b $1d
  adc.w #25
  sta.b $1d
  cpx.w #(!R0+20)*32
  bcc .lp
  jmp $2cc1

; ---------------------------------- mapa de tiles completo / parcial
mapall:
  sep #$20
  stz.w !moff
  rep #$30
  phy
  ldx.w #(!R0*64)+(!C0*2)
  lda.w #$2000
.l:
  ldy.w #25
- sta.w $0d5a,x
  ora.w #$0100
  sta.w $0d9a,x
  and.w #$feff
  inc
  inx
  inx
  dey
  bne -
  pha
  txa
  clc
  adc.w #128-50
  tax
  pla
  cpx.w #(!R0+20)*64
  bcc .l
  ply
  jmp $71ba
mapclr:
  lda.b #$01
  sta.w !moff
  lda.b [$b1],y
  iny
  phy
  rep #$30
  and.w #$00ff
  xba
  lsr                 ; n*128
  clc
  adc.w #!R0*64
  tax
  lda.w #$00ff
- cpx.w #(!R0+20)*64
  bcs +
  sta.w $0d5a,x
  inx
  inx
  bra -
+ ply
  jmp $7198

; ---------------------------------- impresion directa de menus
imprF:                ; $8e en filas
  asl.b $8e
  asl.b $8e
  asl.b $8e
imprH:
  phb
  lda.b #$7e
  pha
  plb
  stz.b $89
  rep #$20
  lda.b $8c
  and.w #$00ff
  sta.w !ni
  asl : asl : asl : asl
  sta.w !top
  tax
  ldy.w #$0000
  sep #$20
  stz.w !mono
.lp:
  jsr decod
  cmp.w #$0000
  bne +
  jmp .fin
+
  cmp.w #$0010
  bcc .ctl
  cmp.w #$0a00
  bcs .dic
  sbc.w #$000f
  jsr dibh
  bra .lp
.dic:
  sep #$20
  bra .lp
.ctl:
  sep #$20
  cmp.b #$07          ; tabulador de 16 px
  bne +
  lda.b #15
  bra .tab
+ cmp.b #$0d
  beq .color
  cmp.b #$0a          ; modo celdas de 8 px
  bne +
  sta.w !mono
  jmp .lp
+ cmp.b #$09          ; relleno hasta n tiles
  bne +
  lda.b [$b5],y
  iny
  asl : asl : asl
  jsr hasta
  jmp .lp
.tab:
  clc
  adc.b $89
  and.b #$f0
  jsr hasta
  jmp .lp
+ cmp.b #$05
  beq .n5
  cmp.b #$06
  beq +
  jmp .lp
+
  lda.b #$00
  bra +
.n5:
  lda.b #$0a
+ phy
  ldy.b $b5
  phy
  ldy.b $b7
  phy
  stz.b $b7
  sta.b $b5
  lda.b #$05
  sta.b $b6
  ldy.w #$0000
- jsr decod
  cmp.w #$0010
  bcc +
  sbc.w #$0010
  jsr dibh
  bra -
+ ply
  sty.b $b7
  ply
  sty.b $b5
  ply
  sep #$20
  jmp .lp
.color:               ; 0d a5 nn : color/estilo ; 0d a6 nn : ir a nn px
  lda.b [$b5],y
  iny
  cmp.b #$a6
  bne .col2
  lda.b [$b5],y
  iny
  jsr hasta
  jmp .lp
.col2:
  lda.b [$b5],y
  iny
  pha
  and.b #$03
  asl : asl
  ora.b #$20
  sta.b $82
  pla
  lsr : lsr
  sta.b $83
  jmp .lp
.fin:
  sep #$20
  lda.b $89
  clc
  adc.b #7
  lsr : lsr : lsr
  sta.w !w
  lda.b $7e
  beq +
  jmp aspr
+
  phb
  tdc
  pha
  plb
  lda.b $8e
  rep #$20
  and.w #$00f8
  asl : asl : asl     ; fila*64
  sta.b $e2
  lda.b $8d
  and.w #$00ff
  asl
  clc
  adc.b $e2
  tax
  sep #$20
.map:
  lda.w !w
  beq .hecho
  cpx.w #$07c0        ; ultima fila: la mitad inferior va a la fila 0
  bcs .vuelta
  lda.w !ni
  sta.w $0d5a,x
  sta.w $0d9a,x
  lda.b $82
  sta.w $0d5b,x
  inc
  sta.w $0d9b,x
.mm:
  inx
  inx
  inc.w !ni
  dec.w !w
  bra .map
.hecho:
  lda.w !ni
  sta.b $8c
  bra .sale
.vuelta:
  lda.w !ni
  sta.w $0d5a,x
  sta.w $0d9a-$800,x
  lda.b $82
  sta.w $0d5b,x
  inc
  sta.w $0d9b-$800,x
  bra .mm
.sale:
  plb
  ldx.w #$2b2f
  stx.b $00
  plb
  tdc
  rts

; lleva $89 (y X) hasta A px limpiando tiles
hasta:
  sta.w !w
  stz.w !w+1
  lda.b $89
  sta.w !shift
  stz.w !shift+1
  rep #$20
  txa
  sec
  sbc.w !shift
  sbc.w !shift
  clc
  adc.w !w
  adc.w !w
  tax
  sep #$20
  lda.w !w
  sta.b $89
  bra limpia
; dibuja en menu: limpia por delante y respeta celdas
dibh:
  pha
  rep #$20
  txa
  clc
  adc.w #32
  jsr limpA
  rep #$20
  pla
  jsr dibuja
  lda.w !mono
  beq +
  lda.b $89
  clc
  adc.b #7
  and.b #$f8
  jmp hasta
+ rts
limpia:               ; limpia hasta X (excluido el tile de X si alineado)
  rep #$20
  txa
  clc
  adc.w #15
limpA:                ; A = puntero limite
  and.w #$fff0
  sta.w !lo
  phy
.l:
  lda.w !top
  cmp.w !lo
  bcs .f
  tay
  lda.w #$0000
!i = 0
while !i < 8
  sta.w $2001+(!i*2),y
  sta.w $3001+(!i*2),y
  !i #= !i+1
endwhile
  tya
  clc
  adc.w #16
  sta.w !top
  bra .l
.f:
  ply
  sep #$20
  rts

; ---------------------------------- menu en modo sprite ($7e<>0)
aspr:                 ; DB=7e, !w=nº tiles, !ni=primer tile
  rep #$20
  lda.w !ni
  asl : asl : asl : asl
  tax                 ; origen
  asl
  clc
  adc.w #$48cb
  tay                 ; destino absoluto
.tile:
!i = 0
while !i < 8
  lda.w $2001+(!i*2),x
  sta.w $0000+(!i*2),y
  lda.w $3001+(!i*2),x
  sta.w $0200+(!i*2),y
  lda.w #$0000
  sta.w $0010+(!i*2),y
  sta.w $0210+(!i*2),y
  sta.w $2001+(!i*2),x
  sta.w $3001+(!i*2),x
  !i #= !i+1
endwhile
  tya
  clc
  adc.w #32
  tay
  txa
  clc
  adc.w #16
  tax
  lda.w !w
  dec
  sta.w !shift
  sep #$20
  ; un objeto de 16x16 por cada tile par
  lda.w !w
  lsr
  bcs .sig            ; solo con !w par
  phx
  phy
  rep #$20
  lda.b $8a
  and.w #$00ff
  asl : asl
  tay
  sep #$20
  lda.b $8d
  asl : asl : asl
  sta.w $159a,y
  lda.b $8e
  sta.w $159b,y
  lda.w !ni
  sta.w $159c,y
  lda.b #$30
  ora.b $8b
  sta.w $159d,y
  rep #$20
  lda.b $8a
  and.w #$00ff
  lsr : lsr
  tay
  sep #$20
  lda.b $8a
  and.b #$03
  asl
  inc
  sta.b $e2
  lda.b #$01
- asl
  dec.b $e2
  bne -
  ora.w $179a,y
  sta.w $179a,y
  inc.b $8a
  inc.b $8d
  inc.b $8d
  inc.w !ni
  inc.w !ni
  ply
  plx
.sig:
  dec.w !w
  beq +
  rep #$20
  jmp .tile
+ lda.w !ni
  sta.b $8c
  ldx.w #$2b2f
  stx.b $00
  plb
  tdc
  rts

; ---------------------------------- teclado
tecla:                ; 94 01
  phy
  lda.w $0304
  sec
  sbc.b #$3e
  lsr : lsr : lsr : lsr
  sta.b $e2
  asl
  adc.b $e2
  asl : asl           ; fila*12
  sta.b $e2
  lda.w $0303
  sec
  sbc.b #$1e
  lsr : lsr : lsr : lsr
  clc
  adc.b $e2
  rep #$20
  and.w #$00ff
  tax
  sep #$20
  lda.l TECLAS,x
  beq .mal
  xba
  lda.w $0308
  beq .ape
  lda.w $03fe
  clc
  adc.b #$0a
  bra +
.ape:
  lda.w $03fd
+ rep #$20
  pha
  and.w #$00ff
  tax
  pla
  sep #$20
  xba
  sta.w $0500,x
  stz.w $0501,x
  lda.b #$01
.mal:
  sta.b $c9
  ply
  tdc
  rts
borra8:
  tdc
  lda.w $03fd
  tax
  stz.w $0500,x
  rts
borra9:
  tdc
  lda.w $03fe
  tax
  stz.w $050a,x
  rts
defnom:
  tdc
  ldx.w #19
- lda.l NOMBRES,x
  sta.w $0500,x
  dex
  bpl -
  tdc
  rts

; ---------------------------------- ficha de guardado ($e0=desplaz., DB=$30)
ficha:
  tdc
  lda.b $e1
  lsr
  lsr
  tax
  lda.b #$01
  sta.w $015a,x
  lda.w $0158
  sta.w $0159
  beq +
  jmp $7659
+ lda.b #$10
  sec
  sbc.b $e1
  lsr
  sta.b $e2
  asl
  adc.b #$02
  adc.b $e2
  sta.w !fx
  lda.w $1aa5
  sta.w !ftile
  ; 1: capitulo
  ldx.w #TXCAP
  jsr copia
  ldy.b $e0
  lda.w $6213,y
  cmp.b #$07
  bcc +
  ldx.w #TXFIN
  jsr copia
  bra ++
+ clc
  adc.b #$12          ; '1'+n
  sta.w !nom,x
  stz.w !nom+1,x
++ lda.b #$48
  jsr fpone
  ; 2: vuelta
  ldx.w #TXVUE
  jsr copia
  lda.b #$58
  jsr fpone
  ldy.b $e0
  lda.w $6214,y
  ldx.w #$0000
  stz.b $e3
- cmp.b #10
  bcc +
  sbc.b #10
  inc.b $e3
  bra -
+ xba
  lda.b $e3
  beq +
  clc
  adc.b #$11
  sta.w !nom,x
  inx
+ xba
  clc
  adc.b #$11
  sta.w !nom,x
  stz.w !nom+1,x
  lda.b #$68
  jsr fpone
  ; 3: apellido y nombre
  rep #$21
  lda.b $e0
  adc.w #$6220
  sta.b $bb
  sep #$20
  jsr cprn
  lda.b #$80
  jsr fpone
  rep #$21
  lda.b $e0
  adc.w #$6230
  sta.b $bb
  sep #$20
  jsr cprn
  lda.b #$90
  jsr fpone
  jmp $7659
cprn:
  ldy.w #$0000
- lda.b ($bb),y
  sta.w !nom,y
  iny
  cpy.w #9
  bne -
  lda.b #$00
  sta.w !nom,y
  rts
copia:                ; X = cadena en banco $40 -> !nom ; X=longitud
  ldy.w #$0000
- lda.l $400000,x
  sta.w !nom,y
  beq +
  inx
  iny
  bra -
+ tyx
  rts
fpone:                ; imprime !nom en (fx, A)
  sta.b $8e
  lda.w !fx
  sta.b $8d
  lda.w !ftile
  sta.b $8c
  ldx.w #!nom
  stx.b $b5
  stz.b $b7
  stz.b $b8
  lda.w $0154
  pha
  stz.w $0154
  jsr imprH
  pla
  sta.w $0154
  lda.b $8c
  sta.w !ftile
  rts
limpmap:
  jsr $79b8
  lda.w !moff
  beq +
  jsr $71a6
+ rts
nada:
  tdc
  rts
; ---------------------------------- rollo de creditos (vertical)
!RC = $1BC0
!RT = $1BC1
!RL = $1BC2
rollin:
  stz.w !RC
  stz.w !RT
  lda.b #28
  sta.w !RL
  jmp $77b6
rolltg:               ; objetivo += columnas que pedia el original
  lda.w !RC
  sec
  sbc.b $c9
  and.b #$3f
  clc
  adc.w !RT
  sta.w !RT
  lda.b $c9
  sta.w !RC
  rts
rollcl:               ; borra filas hasta A (sin incluir)
  sta.b $e2
.l:
  lda.w !RL
  cmp.b $e2
  bcs .f
  inc.w !RL
  and.b #$1f
  rep #$20
  and.w #$00ff
  xba
  lsr : lsr
  tax
  sep #$20
  lda.b #32
  sta.b $e3
- stz.w $0d5a,x
  stz.w $0d5b,x
  inx
  inx
  dec.b $e3
  bne -
  bra .l
.f:
  tdc
  rts
rollpr:
  jsr rolltg
  lda.w !RT
  clc
  adc.b #28
  jsr rollcl
  lda.w !RT
  clc
  adc.b #26
  and.b #$1f
  asl : asl : asl
  sta.b $8e
  iny
  tdc
  lda.w $03f9
  tax
  lda.l ROLLX,x
  sta.b $8d
  tdc
  lda.w $03f9
  rep #$20
  asl
  adc.b [$b1],y
  phy
  tay
  lda.b [$b1],y
  jsr $6ac5
  jsr $6c8c
  jsr $6c8c
  ply
  iny
  iny
  rts
rollwt:
  jsr rolltg
.l:
  rep #$20
  lda.w $0111
  lsr : lsr : lsr : lsr : lsr : lsr
  sep #$20
  pha
  clc
  adc.b #32
  cmp.w !RL
  beq +
  bcc +
  jsr rollcl
  ldx.w #$2b2f
  stx.b $00
+ jsr $6c8c
  pla
  cmp.w !RT
  bcc .l
  tdc
  rts
finmotor:
print "fin motor: ",hex(finmotor)
print "JP=",hex(glifojp)
assert pc() <= $C061A6

; ---------------------------------- subcomandos $94
org $C0620D
  jsr limpmap
org $C029BE
  lda.b #$08
org $C02B4E
  lda.b #$08
org $C02258 : dw rollpr, rollwt, rollin
org $C0221C : dw tecla
org $C0222A : dw borra8, borra9
org $C02236 : dw nada, nada
org $C076AB
  jmp defnom
org $C074E7
  jmp ficha
org $406000
TECLAS: incbin build/teclas.bin
NOMBRES: incbin build/nombres.bin
TXCAP: incbin build/txcap.bin
TXFIN: incbin build/txfin.bin
TXVUE: incbin build/txvue.bin
ROLLX: incbin build/rollx.bin
; ---------------------------------- cabecera
org $C0FFD5
  db $35
org $C0FFD7
  db $0D
