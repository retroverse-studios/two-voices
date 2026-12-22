; ---------------------------------------------------------------------------
; chooser.asm: the picture chooser's controls (bank 3).
;
; The chooser shows a page of up to 18 pictures (three rows of six; the
; sprite bank draws them), the page's name, the name of the picture under
; the cursor and, for a sprite, TILE or BIG. Its items, in order: AUTO, CYCLE,
; the volume's scenes, the patterns, then the sprites, page by page
; (tools/picc.py writes pickdata.inc).
;
;   LEFT / RIGHT   the previous or next picture, on to the next page
;   UP / DOWN      a row up or down; down from the last row to TILE / BIG
;   FIRE           choose it and go back to the start screen
;
; The name is drawn into RAM (nameBuf) as a line of text, two letters a
; frame, from a small copy of the words' narrow font. The start screens'
; PICTURE row uses the same code for the name of the picture chosen.
; ---------------------------------------------------------------------------

    processor 6502
    include "hw.inc"
    include "layout.inc"
    include "config.inc"
    include "ram.inc"

    seg Code
    include "common.inc"

    org PIC_ENTRY
    jmp PickNone            ; PIC_ENTRY: no kernels in this bank
    jmp PickLogic           ; PIC_LOGIC

PickNone
    rts
PickLogic
    lda PkLHi,y
    pha
    lda PkLLo,y
    pha
    rts

; PickGo: open the chooser at the picture chosen now.
PickGo
    lda picSel
    and #$7F
    sta pkCur
    lda picSel
    asl
    lda #0
    rol
    sta pkOpt               ; 1 if the sprite is shown BIG
    lda #0
    sta pkRow
    sta slotB               ; slot 0: the name, in RAM
    sta slotH
    lda #nameBuf
    sta slotL
    jmp PkSync

; PickIn: the controls, each frame. A = 1 when a picture is chosen.
PickIn
    lda newBtn
    bpl PINoFire
    lda pkCur
    cmp #FIRSTSPR
    bcc PIStore
    ldx pkOpt
    beq PIStore
    ora #$80
PIStore
    sta picSel
    lda #1
    rts
PINoFire
    lda tmp+2               ; directions newly pushed
    bne PIMove
    jmp PIDraw
PIMove
    ldx pkRow
    bne PIOpt
    asl
    bcs PIRight
    asl
    bcs PILeft
    asl
    bcs PIDown
    asl
    bcs PIUp
    jmp PIDraw
PIRight
    ldx pkCur
    inx
    cpx #NITEMS
    bcc PIRSet
    ldx #0
PIRSet
    stx pkCur
    jmp PkSync
PILeft
    ldx pkCur
    dex
    bpl PILSet
    ldx #NITEMS-1
PILSet
    stx pkCur
    jmp PkSync
PIDown
    lda pkCell
    clc
    adc #6
    cmp pkCount
    bcs PIToOpt
    lda pkCur
    adc #6                  ; (carry clear)
    sta pkCur
    jmp PkSync
PIToOpt
    lda pkCur
    cmp #FIRSTSPR
    bcc PINone
    lda #1
    sta pkRow
    jmp PkOptLine
PIUp
    lda pkCell
    cmp #6
    bcc PINone
    lda pkCur
    sbc #6                  ; (carry set)
    sta pkCur
    jmp PkSync
PIOpt                       ; on the TILE / BIG line
    asl
    bcs PIOR
    asl
    bcs PIOL
    asl
    asl
    bcc PINone
    lda #0                  ; up: back to the pictures
    sta pkRow
    jmp PkOptLine
PIOR
    lda #1
    sta pkOpt
    jmp PkOptLine
PIOL
    lda #0
    sta pkOpt
    jmp PkOptLine
PINone
    lda #0
    rts

; PkSync: the page, place, cursor and name for the item under the cursor.
PkSync
    ldx #NPAGES-1
    lda pkCur
PSFind
    cmp PageFirst,x
    bcs PSGot
    dex
    bpl PSFind
    ldx #0
PSGot
    stx pkPage
    sec
    sbc PageFirst,x
    sta pkCell
    lda PageCount,x
    sta pkCount
    lda PageHead,x
    sta pkHead
    lda PageBase,x
    sta pkBase
    ldx pkCell
    lda CellRow,x
    sta pkCRow
    lda CellX,x
    sta pkX
    ldx pkCur
    jsr PkName
    jmp PkOptLine

; NameSet: the start screen's PICTURE row: picSel's name, drawn from the
; next frame (PIDraw, L_NAMEDRAW).
NameSet
    lda #<nameBuf           ; text slot 12 shows it
    sta stNmL
    lda #0
    sta stNmH
    lda picSel
    and #$7F
    tax
    ; fall through

; PkName: item X's name: clear the line, measure the name, draw from the
; next frame.
PkName
    lda ItemNL,x
    sta nmP
    lda ItemNH,x
    sta nmP+1
    lda #0
    ldx #29
PSClear
    sta nameBuf,x
    dex
    bpl PSClear
    ldy #0
    lda #$FF                ; the width: each letter and a gap, less a gap
    sta ktmp
PSWidth
    lda (nmP),y
    and #$7F
    tax
    lda FontW,x
    sec
    adc ktmp
    sta ktmp
    lda (nmP),y
    iny
    and #$80
    beq PSWidth
    lda #48
    sec
    sbc ktmp
    lsr
    sta nmX
    lda #0
    sta nmI
    rts

PkOptLine
    lda #CL_BLANK
    ldx pkCur
    cpx #FIRSTSPR
    bcc POSet
    lda #CL_OPTTILE
    ldx pkOpt
    beq POSet
    lda #CL_OPTBIG
POSet
    sta pkOptL
    lda #0
    rts

; PIDraw: two more letters of the name, if any are left.
PIDraw
    lda #2
    sta ktmp+2
PIDLoop
    ldy nmI
    bmi PIDone
    jsr DrawLetter
    dec ktmp+2
    bne PIDLoop
PIDone
    lda #0
    rts

; DrawLetter: letter nmI of the name at x nmX; then on to the next.
; The font has 5 rows a letter, top first, the left pixel in bit 7; the
; line is six columns of 5 bytes, bottom row first.
DrawLetter
    lda (nmP),y
    sta fptr+1              ; kept: bit 7 marks the last letter
    and #$7F
    sta tmp
    asl
    asl
    adc tmp
    sta tmp                 ; the letter's top row in Font
    lda nmX
    and #7
    sta tmp+2               ; how far right in its column
    lda nmX
    lsr
    lsr
    lsr
    sta tmp+1
    asl
    asl
    adc tmp+1
    adc #4
    sta tmp+1               ; the byte for its top row in nameBuf
    lda #5
    sta fptr
DLRow
    ldx tmp
    lda Font,x
    ldy #0
    sty tmp+3
    ldx tmp+2
    beq DLPut
DLShift
    lsr
    ror tmp+3
    dex
    bne DLShift
DLPut
    ldx tmp+1
    ora nameBuf,x
    sta nameBuf,x
    lda tmp+3               ; what spilled into the next column
    beq DLNext
    cpx #25
    bcs DLNext
    ora nameBuf+5,x
    sta nameBuf+5,x
DLNext
    inc tmp
    dec tmp+1
    dec fptr
    bne DLRow
    lda fptr+1
    and #$7F
    tax
    lda FontW,x
    sec
    adc nmX
    sta nmX
    inc nmI
    lda fptr+1
    bpl DLDone
    lda #$FF
    sta nmI
DLDone
    rts

PkLLo   .byte <(PickIn-1), <(PickGo-1), <(NameSet-1), <(PIDraw-1)
PkLHi   .byte >(PickIn-1), >(PickGo-1), >(NameSet-1), >(PIDraw-1)

PICK_CODE_END
    include "pickdata.inc"
PICK_END
