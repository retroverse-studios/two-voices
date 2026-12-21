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

; Title: the picture, the series and volume names, the parade, "PRESS FIRE".
KTitle
    ldy #4
    jsr Blank
    jsr PicBand
    ldy #4
    jsr Blank
    ldx #CL_SERIES
    lda #SERIESCOL
    jsr TextC
    ldx #CL_VOLUME
    lda #VOLUMECOL
    jsr TextC
    ldy #4
    jsr Blank
    jsr Parade
    ldy #4
    jsr Blank
    ldx #CL_PRESSFIRE
    lda #HINTCOL
    jsr TextC
    ldy #TITLE_REST
    jsr Blank
    rts
TITLE_REST = 192 - 4 - (BAND_BIG + 8) - 4 - 12 - 12 - 4 - (PARADE_H + 14) - 4 - 12

; Menu: a small picture; the first row, the song ("SONG 3 OF 7" and its
; title); the second row, the mode between arrows.
KMenu
    ldy #18
    jsr Blank
    jsr PicBand
    ldy #12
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
    ldy #16
    jsr Blank
    ldx mode            ; CL_MSING + mode
    lda ModeLine,x
    tax
    lda #MODECOL
    jsr TextC
    ldy #MENU_REST
    jsr Blank
    rts
MENU_REST = 192 - 18 - (BAND_MENU + 8) - 12 - 12 - 4 - 36 - 16 - 12

; Sing: the picture, taller, then two lines of words, each with the ball's
; band above it.
KSing
    ldy #2
    jsr Blank
    jsr PicBand
    ldy #3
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
    ldy #SING_REST
    jsr Blank
    rts
SING_REST = 192 - 2 - (BAND_SING + 8) - 3 - 17 - 12 - 17 - 12

; Listen: the picture over the whole screen. At the start of a song the
; band stops 20 lines short and the title shows under it, a line at a
; time (slots 1 to 3, by the time left, lsT). The first line is blank: the
; way here from the start of the frame is too long for the band's first.
KListen
    ldy #1
    jsr Blank
    ldx picBank
    ldy picKern
    jsr PicCall         ; BAND_LTIT + 2 or BAND_LFUL + 2 lines
    lda bandT
    cmp #BT_LFULL
    beq KLFull
    jsr RepoText        ; 6
    ldx #1
    lda lsT
    cmp #2*LS_LINE+1
    bcs KLLine
    inx
    cmp #LS_LINE+1
    bcs KLLine
    inx
KLLine
    lda #TITLECOL
    jsr Text            ; 12
    ldy #192-1-2-BAND_LTIT-6-12
    jmp Blank
KLFull
    ldy #192-1-2-BAND_LFUL
    jmp Blank

; Options: the heading, then LEVEL, PICTURE, AFTER and BACK. The chosen
; line is bright, with the ball beside it.
KOpts
    lda #MODECOL
    sta COLUPF          ; the ball's colour
    ldy #24
    jsr Blank
    ldx #CL_OPTIONS
    lda #NUMCOL
    jsr TextC
    ldy #16
    jsr Blank
    lda opts
    and #3
    clc
    adc #CL_LVEASY
    tax
    ldy #OR_LEVEL
    jsr OptLine
    ldy #8
    jsr Blank
    ldx #CL_PICTURE
    ldy #OR_PIC
    jsr OptLine
    ldy #8
    jsr Blank
    lda opts
    lsr
    lsr
    and #3
    clc
    adc #CL_AFSTOP
    tax
    ldy #OR_AFTER
    jsr OptLine
    ldy #8
    jsr Blank
    ldx #CL_BACK
    ldy #OR_BACK
    jsr OptLine
    ldy #OPTS_REST
    jsr Blank
    rts
OPTS_REST = 192 - 24 - 12 - 16 - 4 * 13 - 3 * 8

; OptLine: fixed line X for the options' line Y. Uses 13 lines: one to
; choose the colour and the marker, then the text.
OptLine
    sta WSYNC
    lda #HINTCOL
    cpy optRow
    bne OLDim
    lda #2
    sta ENABL
    lda #MODECOL
OLDim
    jsr TextC
    lda #0
    sta ENABL
    rts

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

; Result: the title, FINISHED or STOPPED, then notes hit, out of, score
; and best streak.
KResult
    ldy #6
    jsr Blank
    ldx #0
    lda #TITLECOL
    jsr Text
    ldy #3
    jsr Blank
    ldx resLine
    lda #MODECOL
    jsr TextC
    ldy #6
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
RESULT_REST = 192 - 6 - 12 - 3 - 12 - 6 - 4 * 24 - 3 * 3 - 8 - 12

; The picture chooser: the page's name, three rows of six pictures with a
; cursor under one, then the name of the one under the cursor, TILE or BIG,
; and a hint.
KPick
    ldy #3
    jsr Blank
    ldx pkHead
    lda #NUMCOL
    jsr TextC
    ldy #2
    jsr Blank
    lda #GRIDX
    sta ktmp
    lda #GRIDX+16
    sta ktmp+1
    jsr Repo
    lda #0              ; three grid rows (unrolled: each must start in
    sta pkGR            ; the line the one before returned in)
    ldx #SPRBANK
    ldy #K_GRID
    jsr PicCall
    inc pkGR
    ldx #SPRBANK
    ldy #K_GRID
    jsr PicCall
    inc pkGR
    ldx #SPRBANK
    ldy #K_GRID
    jsr PicCall
    jsr RepoText
    ldy #2
    jsr Blank
    ldx #0
    lda #TITLECOL
    jsr Text
    ldy #2
    jsr Blank
    ldx pkOptL
    lda #MODECOL
    ldy pkRow
    bne KPickOpt
    lda #HINTCOL
KPickOpt
    jsr TextC
    ldy #2
    jsr Blank
    ldx #CL_FIRECHOOSE
    lda #HINTCOL
    jsr TextC
    ldy #PICK_REST
    jsr Blank
    rts
PICK_REST = 192 - 3 - 12 - 2 - 4 - 3 * GRID_H - 6 - 2 - 12 - 2 - 12 - 2 - 12

; ---------------------------------------------------------------------------
; Pictures. The picture kernels are in the picture banks (PicCall, in
; common.inc). Before and after them the players are moved: the text needs
; them at TEXTX, three copies close, with vertical delay.
; ---------------------------------------------------------------------------

; PicBand: the picture band (set up in vertical blank: picBank, picKern).
; Uses the band's lines + 2, then 6 to put the players back for text.
PicBand
    ldx picBank
    ldy picKern
    jsr PicCall
    jmp RepoText

; Parade: the title's parade. Its set-up (parade, in the union) is copied
; to the pair kernel's bytes; then the players are moved, the parade drawn
; and the players moved back. Uses 2 + 4 + 2 + PARADE_H + 6 lines.
Parade
    lda parade+0
    sta PKA+0
    lda parade+1
    sta PKA+1
    lda parade+2
    sta PKA+2
    lda parade+3
    sta PKA+3
    lda parade+4
    sta PKA+4
    lda parade+5
    sta PKA+5
    lda parade+6
    sta PKA+6
    lda parade+7
    sta PKA+7
    lda parade+8
    sta PKA+8
    lda parade+9
    sta PKA+9
    lda parade+10
    sta PKA+10
    lda parade+11
    sta PKA+11
    lda parade+12
    sta PKA+12
    lda parade+13
    sta PKA+13
    lda parade+14
    sta PKA+14
    lda #0
    sta ppre
    sta ppost
    lda parN0
    sta bandN0
    lda parN1
    sta bandN1
    lda #SKYCOL
    sta bandBk
    lda parX0
    sta ktmp
    lda parX1
    sta ktmp+1
    sta WSYNC           ; the copy ends in the second line
    jsr Repo
    ldx #SPRBANK
    ldy #K_PARADE
    jsr PicCall
    jmp RepoText

; RepoText: everything back as the text expects it. Called early in a
; line; ends it and 5 more (6 lines), returning early in the next.
RepoText
    sta WSYNC
    lda #3              ; three copies close, not turned round
    sta NUSIZ0
    sta NUSIZ1
    lda #0
    sta ENABL           ; (the chooser's cursor)
    sta REFP0
    sta REFP1
    sta GRP0
    sta GRP1
    sta GRP0
    sta PF0
    sta PF1
    sta PF2
    lda #1
    sta VDELP0
    sta VDELP1
    lda #$21
    sta CTRLPF
    lda #SKYCOL
    sta COLUBK
    sta WSYNC
    lda #P0X
    sta ktmp
    lda #P0X+8
    sta ktmp+1
    ; fall through

; Repo: player 0 to x ktmp, player 1 to x ktmp+1; the ball stays where it
; is. Called early in a line; ends it and 3 more (4 lines). Each player
; has a line of its own to be placed in, so any x (0-159) takes the same
; number of lines. The divide loop starts at cycle 0 of the line, as
; PosObject's does in the logic bank, with stores that take as long as
; its (5 cycles to HMP0, 4 to RESP0), so the same x puts a player at the
; same place.
Repo
    sta HMCLR
    lda ktmp
    sec
    sta WSYNC
PG_REPO_START
RepoDiv0
    sbc #15
    bcs RepoDiv0
    eor #7
    asl
    asl
    asl
    asl
    sta HMP0
    nop
    sta.w RESP0         ; 71 at most (x 159)
    sta WSYNC
    lda ktmp+1
    sec
    sta WSYNC
RepoDiv1
    sbc #15
    bcs RepoDiv1
    eor #7
    asl
    asl
    asl
    asl
    sta HMP1
    nop
    sta.w RESP1
PG_REPO_END
    sta WSYNC
    sta HMOVE
    rts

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
    lda fieldCol        ; by the streak; flashing before PLAY stops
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
    .byte <(KTitle-1), <(KMenu-1), <(KSing-1), <(KListen-1)
    .byte <(KPlay-1), <(KResult-1), <(KPick-1), <(KOpts-1)
KernHi
    .byte >(KTitle-1), >(KMenu-1), >(KSing-1), >(KListen-1)
    .byte >(KPlay-1), >(KResult-1), >(KPick-1), >(KOpts-1)

; The menu's mode line, by mode (SING, PLAY, LISTEN, OPTIONS)
ModeLine    .byte CL_MSING, CL_MPLAY, CL_MLISTEN, CL_MOPTS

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
