; ---------------------------------------------------------------------------
; display.asm: the screen kernels for Two Voices (bank 0).
;
; A kernel is the code that draws the picture, one TV line at a time, while
; the beam is on the screen (192 lines a frame). The kernels live in bank 0.
; Lines of words can be in any bank: the few instructions that draw a line
; (common.inc) are in every bank at the same address, so the kernel switches
; to the bank holding the line, draws it, and switches back to bank 0.
;
; Every section below is called early in a line and returns early in a
; later line, having used a fixed number of lines. Each screen adds its
; sections up to exactly 192.
; ---------------------------------------------------------------------------

    processor 6502
    include "hw.inc"
    include "layout.inc"
    include "config.inc"
    include "ram.inc"

    seg Code
    include "common.inc"

    org KERNEL_ENTRY

; Called from CallKernel early in the first visible line.
KernelEntry
    ldx screen
    lda KernHi,x
    pha
    lda KernLo,x
    pha
    rts                 ; jumps to the screen's kernel

; ===========================================================================
; Screens
; ===========================================================================

; Title: the picture, the series and volume names, "PRESS FIRE".
KTitle
    ldy #8
    jsr Blank
    lda #TITLE_LPR
    jsr Picture
    ldy #6
    jsr Blank
    ldx #CL_SERIES
    lda #SERIESCOL
    jsr TextC
    ldx #CL_VOLUME
    lda #VOLUMECOL
    jsr TextC
    ldy #8
    jsr Blank
    ldx #CL_PRESSFIRE
    lda #HINTCOL
    jsr TextC
    ldy #TITLE_REST
    jsr Blank
    rts
TITLE_REST = 192 - 8 - (1 + PIC_ROWS * TITLE_LPR) - 6 - 12 - 12 - 8 - 12

; Menu: small picture, "SONG 3 OF 7", the title, SING or PLAY, a hint.
KMenu
    ldy #6
    jsr Blank
    lda #MENU_LPR
    jsr Picture
    ldy #6
    jsr Blank
    ldx #0
    lda #NUMCOL
    jsr Text
    ldy #4
    jsr Blank
    ldx #1
    lda #TITLECOL
    jsr Text
    ldx #2
    lda #TITLECOL
    jsr Text
    ldx #3
    lda #TITLECOL
    jsr Text
    ldy #6
    jsr Blank
    lda mode
    clc
    adc #CL_SING
    tax
    lda #MODECOL
    jsr TextC
    ldy #4
    jsr Blank
    ldx #CL_FIRESTART
    lda #HINTCOL
    jsr TextC
    ldy #MENU_REST
    jsr Blank
    rts
MENU_REST = 192 - 6 - (1 + PIC_ROWS * MENU_LPR) - 6 - 12 - 4 - 36 - 6 - 12 - 4 - 12

; Sing: the picture, then two lines of words, each with the ball's band
; above it, then the song's title, dim.
KSing
    ldy #2
    jsr Blank
    lda #SING_LPR
    jsr Picture
    ldy #2
    jsr Blank
    ldx #0
    jsr Band
    ldx #0
    jsr WordColour
    jsr Text
    ldx #1
    jsr Band
    ldx #1
    jsr WordColour
    jsr Text
    ldy #8
    jsr Blank
    ldx #2
    lda #DIMCOL
    jsr Text
    ldy #SING_REST
    jsr Blank
    rts
SING_REST = 192 - 2 - (1 + PIC_ROWS * SING_LPR) - 2 - 17 - 12 - 17 - 12 - 8 - 12

; Play: the score line, the falling notes, the hit line and the catcher.
KPlay
    ldy #6
    jsr Blank
    ldx #CL_HEADER
    lda #HINTCOL
    jsr TextC
    ldx #hdrBuf
    lda #SCORECOL
    jsr Wide
    ldy #4
    jsr Blank
    jsr Field
    ldx #7
    ldy #2
    lda #HITCOL
    jsr Lanes
    jsr Catcher
    ldy #PLAY_REST
    jsr Blank
    rts
PLAY_REST = 192 - 6 - 12 - 12 - 4 - 113 - 3 - 7

; Result: the title, then notes hit, out of, score and best streak.
KResult
    ldy #6
    jsr Blank
    ldx #0
    lda #TITLECOL
    jsr Text
    ldy #8
    jsr Blank
    ldx #CL_NOTESHIT
    lda #HINTCOL
    jsr TextC
    ldx #wideBuf
    lda #SCORECOL
    jsr Wide
    ldy #3
    jsr Blank
    ldx #CL_OUTOF
    lda #HINTCOL
    jsr TextC
    ldx #wideBuf+6
    lda #SCORECOL
    jsr Wide
    ldy #3
    jsr Blank
    ldx #CL_SCORE
    lda #HINTCOL
    jsr TextC
    ldx #wideBuf+12
    lda #SCORECOL
    jsr Wide
    ldy #3
    jsr Blank
    ldx #CL_BEST
    lda #HINTCOL
    jsr TextC
    ldx #wideBuf+18
    lda #SCORECOL
    jsr Wide
    ldy #8
    jsr Blank
    ldx #CL_PRESSFIRE
    lda #HINTCOL
    jsr TextC
    ldy #RESULT_REST
    jsr Blank
    rts
RESULT_REST = 192 - 6 - 12 - 8 - 4 * 24 - 3 * 3 - 8 - 12

; ===========================================================================
; Sections
; ===========================================================================

; Blank: Y lines of background.
Blank
    sta WSYNC
    dey
    bne Blank
    rts

; WordColour: A = bright for the line being sung, dim for the next one.
; X = slot (0 or 1); X is kept.
WordColour
    txa
    eor lineK
    and #1
    beq WCNow
    lda #NEXTCOL
    rts
WCNow
    lda #WORDCOL
    rts

; Picture: the volume's picture in the playfield, mirrored about the
; centre, A lines per row. Uses 1 + PIC_ROWS * A lines. Rows whose colour
; is $FF are strings of lights: their colour follows the melody's note.
Picture
    sta ktmp+2
    ldy #0
PicRow
    lda PicCol,y
    cmp #$FF
    bne PicSolid
    tya
    clc
    adc tone
    and #7
    tax
    lda LightCol,x
PicSolid
    sta ktmp
    lda PicPF2,y
    sta ktmp+1
    ldx PicPF1,y
    lda PicPF0,y
    sta WSYNC
    sta PF0             ; 3
    stx PF1             ; 6
    lda ktmp+1          ; 9
    sta PF2             ; 12
    lda ktmp            ; 15
    sta COLUPF          ; 18
    ldx ktmp+2
    dex
    beq PicNext
PicLine
    sta WSYNC
    dex
    bne PicLine
PicNext
    iny
    cpy #PIC_ROWS
    bne PicRow
    sta WSYNC
    lda #0
    sta PF0
    sta PF1
    sta PF2
    rts

; Band: the band above the words in slot X, with the ball in it if the
; ball is in that band. Uses BANDH + 1 lines. The ball takes the
; playfield's colour.
Band
    lda #BALLCOL
    sta COLUPF
    lda #$FF
    cpx ballSlot
    bne BandNoBall
    lda ballLine
BandNoBall
    sta ktmp
    clc
    adc #BALLH
    sta ktmp+1
    ldy #0
BandLine
    lda #0
    cpy ktmp
    bcc BandOff
    cpy ktmp+1
    bcs BandOff
    lda #2
BandOff
    sta WSYNC
    sta ENABL
    iny
    cpy #BANDH
    bne BandLine
    sta WSYNC
    lda #0
    sta ENABL
    rts

; ---------------------------------------------------------------------------
; Text: one line of words, 48 pixels wide, drawn by the two players with
; three copies each (the usual 48-pixel method). Uses 12 lines: two to set
; up, five rows of two lines each. The part that draws (TextGo, in
; common.inc) is in every bank, because it switches to the bank that holds
; the line's picture.
;
; The line's picture is six columns of 8 pixels, 5 bytes each, bottom row
; first. gptr holds a pointer to each column.
;
;   Text   X = slot (0-3) in RAM, A = colour
;   TextC  X = one of the fixed lines (CL_...), A = colour
;   Wide   X = address of six column pointers' low bytes (big digits)
; ---------------------------------------------------------------------------
Text
    sta COLUP0
    sta COLUP1
    ldy slotH,x
    sty gptr+1
    sty gptr+3
    sty gptr+5
    sty gptr+7
    sty gptr+9
    sty gptr+11
    sta WSYNC
    lda slotL,x         ; 4
    sta gptr            ; 7
    clc                 ; 9
    adc #5              ; 11
    sta gptr+2          ; 14
    adc #5              ; 16
    sta gptr+4          ; 19
    adc #5              ; 21
    sta gptr+6          ; 24
    adc #5              ; 26
    sta gptr+8          ; 29
    adc #5              ; 31
    sta gptr+10         ; 34
    lda slotB,x         ; 38
    tax                 ; 40
    jmp TextGo          ; 43

TextC
    sta COLUP0
    sta COLUP1
    ldy ConstH,x
    sty gptr+1
    sty gptr+3
    sty gptr+5
    sty gptr+7
    sty gptr+9
    sty gptr+11
    sta WSYNC
    lda ConstL,x        ; 4
    sta gptr            ; 7
    clc                 ; 9
    adc #5              ; 11
    sta gptr+2          ; 14
    adc #5              ; 16
    sta gptr+4          ; 19
    adc #5              ; 21
    sta gptr+6          ; 24
    adc #5              ; 26
    sta gptr+8          ; 29
    adc #5              ; 31
    sta gptr+10         ; 34
    lda ConstB,x        ; 38
    tax                 ; 40
    jmp TextGo          ; 43

Wide
    sta COLUP0
    sta COLUP1
    lda #WIDEHI
    sta gptr+1
    sta gptr+3
    sta gptr+5
    sta gptr+7
    sta gptr+9
    sta gptr+11
    sta WSYNC
    lda $00,x           ; 4
    sta gptr            ; 7
    lda $01,x           ; 11
    sta gptr+2          ; 14
    lda $02,x           ; 18
    sta gptr+4          ; 21
    lda $03,x           ; 25
    sta gptr+6          ; 28
    lda $04,x           ; 32
    sta gptr+8          ; 35
    lda $05,x           ; 39
    sta gptr+10         ; 42
    nop                 ; 44
    jmp TextGo2         ; 47


; ---------------------------------------------------------------------------
; PLAY: the notes fall in three lanes drawn with the playfield. The left
; half of the playfield and the right half are written separately in each
; line (not mirrored), so the left lane can differ from the right.
;
; Lanes, in playfield pixels (4 screen pixels each): low 10-15, middle
; 17-22, high 24-29. A lane mask (bit 0 low, bit 1 middle, bit 2 high)
; picks the four register values from the tables at the end.
; ---------------------------------------------------------------------------

; Field: LEAD lines; line d (counted up from the hit line) shows the notes
; due d frames from now. Uses LEAD + 1 lines.
Field
    lda #0
    sta CTRLPF
    lda #NOTECOL
    sta COLUPF
    ldy #LEAD-1
    tya
    clc
    adc now
    lsr
    lsr
    and #31
    tax
    lda rows,x
    tax
    sta WSYNC
    jmp FieldLoop       ; 3
PG_FIELD_START
FieldLoop               ; 3   X = this line's lanes, Y = d
    lda #0              ; 5
    sta PF0             ; 8   left PF0 off (it held the right half's value)
    lda LaneL1,x        ; 12
    sta PF1             ; 15
    lda LaneL2,x        ; 19
    sta PF2             ; 22
    lda LaneR0,x        ; 26
    nop                 ; 28
    nop                 ; 30
    sta PF0             ; 33  right PF0, after the left one is drawn
    lda LaneR1,x        ; 37
    ldx #0              ; 39
    nop                 ; 41
    sta PF1             ; 44  right PF1
    dey                 ; 46
    tya                 ; 48
    clc                 ; 50
    adc now             ; 53
    stx PF2             ; 56  PF2 off before the right half draws it
    lsr                 ; 58
    lsr                 ; 60
    and #31             ; 62
    tax                 ; 64
    lda rows,x          ; 68
    tax                 ; 70
    cpy #$FF            ; 72
    sta WSYNC           ; 75
    bne FieldLoop       ; 3
PG_FIELD_END
    lda #0
    sta PF0
    sta PF1
    sta PF2
    lda #$21
    sta CTRLPF
    rts

; Lanes: Y lines showing lane mask X in colour A. Uses Y + 1 lines.
Lanes
    sta COLUPF
    lda #0
    sta CTRLPF
    sta WSYNC
    jmp LaneLoop        ; 3
PG_LANE_START
LaneLoop                ; 3
    lda #0              ; 5
    sta PF0             ; 8
    lda LaneL1,x        ; 12
    sta PF1             ; 15
    lda LaneL2,x        ; 19
    sta PF2             ; 22
    lda LaneR0,x        ; 26
    nop                 ; 28
    nop                 ; 30
    sta PF0             ; 33
    lda LaneR1,x        ; 37
    nop                 ; 39
    nop                 ; 41
    sta PF1             ; 44
    lda #0              ; 46
    nop                 ; 48
    nop                 ; 50
    sta PF2             ; 53
    dey                 ; 55
    sta WSYNC           ; 58
    bne LaneLoop        ; 3
PG_LANE_END
    lda #0
    sta PF0
    sta PF1
    sta PF2
    lda #$21
    sta CTRLPF
    rts

; Catcher: the lane the joystick points at (all three at the beginner
; setting), bright for a moment after a hit. Uses 7 lines.
Catcher
    ldx #2
    lda oneLane
    bne CatchColour
    lda joyNow
    asl                 ; right -> carry
    bcc CatchNotRight
    ldx #4
    bne CatchColour
CatchNotRight
    asl                 ; left -> carry
    bcc CatchColour
    ldx #1
CatchColour
    lda #CATCHCOL
    ldy hitFlash
    beq CatchDraw
    lda #FLASHCOL
CatchDraw
    ldy #6
    jmp Lanes

; ===========================================================================
; Tables
; ===========================================================================

KernLo
    .byte <(KTitle-1), <(KMenu-1), <(KSing-1), <(KPlay-1), <(KResult-1)
KernHi
    .byte >(KTitle-1), >(KMenu-1), >(KSing-1), >(KPlay-1), >(KResult-1)

; Playfield values for lane masks 0-7 (bit 0 low, 1 middle, 2 high)
    align 32
LaneL1                  ; left PF1: low lane pixels 10-11 = bits 1,0
    .byte $00, $03, $00, $03, $00, $03, $00, $03
LaneL2                  ; left PF2: low 12-15 = bits 0-3, middle 17-19 = bits 5-7
    .byte $00, $0F, $E0, $EF, $00, $0F, $E0, $EF
LaneR0                  ; right PF0: middle 20-22 = bits 4-6
    .byte $00, $00, $70, $70, $00, $00, $70, $70
LaneR1                  ; right PF1: high 24-29 = bits 7-2
    .byte $00, $00, $00, $00, $FC, $FC, $FC, $FC

KERNEL_END
    include "shared.inc"
