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

; Title: the picture, the series and volume names, the parade, and the
; mode between arrows ("< SING >").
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
    ldx mode            ; CL_MSING + mode
    lda ModeLine,x
    tax
    lda #MODECOL
    jsr TextC
    ldy #TITLE_REST
    jsr Blank
    rts
TITLE_REST = 192 - 4 - (BAND_BIG + 8) - 4 - 12 - 12 - 4 - (PARADE_H + 14) - 4 - 12

; Sing: the picture, taller, then two lines of words, each with the ball's
; band above it.
KSing
    ldy #2
    jsr Blank
    jsr PicBand
    jsr BallSing        ; 3: the ball from the snow back to the words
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

; A mode's start screen: the mode's name, then its rows (rows.inc), each
; followed by a gap, then FIRE TO PICK when the PICTURE row is chosen and
; holds a sprite. The chosen row is bright, with the ball beside it.
KStart
    lda #MODECOL
    sta COLUPF          ; the marker's colour
    ldy #1
    jsr Blank
    ldx #CL_BLANK       ; the hint, for the end (ktmp+1)
    ldy stRow
    jsr KSKindY         ; A = the chosen row's kind
    cmp #RK_PIC
    bne KSHint
    lda picSel
    and #$7F
    cmp #FIRSTSPR
    bcc KSHint
    ldx #CL_FIRECHOOSE
KSHint
    stx ktmp+1
    ldy #5
    jsr Blank
    lda opts            ; PLAYLIST's value line (stPl)
    lsr
    lsr
    and #3
    clc
    adc #CL_PLONE
    sta stPl
    ldx mode            ; half the room left over goes above, so the
    ldy StartTop,x      ; screen sits in the middle
    jsr Blank
    ldx mode
    lda HeadLine,x
    tax
    lda #NUMCOL
    jsr TextC           ; 12
    ldy #6
    jsr Blank
    lda #0
    sta ktmp+2          ; the row being drawn
KSRow
    ldy ktmp+2
    jsr KSDraw          ; 1 + the row's lines
    inc ktmp+2
    ldy #ROWGAP-1
    jsr Blank
    ldx mode
    lda ktmp+2
    cmp NRows,x
    bne KSRow
    ldy #1
    jsr Blank
    ldx ktmp+1
    lda #HINTCOL
    jsr TextC           ; 12
    ldx mode
    ldy StartRest,x
    jmp Blank

; KSKindY: A = the kind of row Y of this mode's start screen.
KSKindY
    tya
    ldy mode
    clc
    adc Mode4,y
    tay
    lda RowKind,y
    rts

; KSDraw: row Y, by its kind. Ends the line it is called in, so the row
; starts early in the next.
KSDraw
    ldx mode            ; 3
    tya                 ; 5
    clc                 ; 7
    adc Mode4,x         ; 11
    tax                 ; 13
    ldy RowKind,x       ; 17
    lda RowHi,y         ; 21
    pha                 ; 24
    lda RowLo,y         ; 28
    pha                 ; 31
    ldy ktmp+2          ; 34  Y = the row, for RowMark
    sta WSYNC
    rts

; The rows. Each starts early in a line; Y = its place on the screen.
KRSong                  ; SONG 3 OF 7, then the title: 13 + 36 lines
    sta WSYNC
    jsr RowMark
    ldx #0
    jsr Text
    lda #0
    sta ENABL
    ldx #1
    lda #TITLECOL
    jsr Text
    ldx #2
    lda #TITLECOL
    jsr Text
    ldx #3
    lda #TITLECOL
    jmp Text
KRPic                   ; PICTURE, then its name: 13 + 12 lines
    ldx #CL_PICTURE
    jsr RowLine
    ldx #12             ; its name, drawn in RAM (stNmL)
    lda #TITLECOL
    jmp Text
KRPlist                 ; PLAYLIST, then its value: 13 + 12 lines
    ldx #CL_PLAYLIST
    jsr RowLine
    ldx stPl
    lda #TITLECOL
    jmp TextC
KRLevel                 ; LEVEL and its value: 13 lines
    lda opts
    and #3
    clc
    adc #CL_LVEASY
    tax
    jmp RowLine
KRStick                 ; STICK and its value: 13 lines
    lda opts
    lsr
    lsr
    lsr
    lsr
    and #3
    clc
    adc #CL_STSTEP
    tax
    jmp RowLine
KRStart                 ; START: 13 lines
    ldx #CL_START
    ; fall through

; RowLine: fixed line X for row Y. Uses 13 lines: one to choose the colour
; and the marker, then the text.
RowLine
    sta WSYNC
    jsr RowMark
    jsr TextC
    lda #0
    sta ENABL
    rts

; RowMark: A = row Y's colour: bright, with the marker on, if it is chosen.
RowMark
    lda #HINTCOL
    cpy stRow
    bne RMDim
    lda #2
    sta ENABL
    lda #MODECOL
RMDim
    rts

ROWGAP  = 4
; Lines a row takes (RK_ order), and what is left at the bottom by mode
RL_SONG = 13 + 36
RL_PIC  = 13 + 12
RL_ONE  = 13
START_TOP = 1 + 9 + 12 + 6 + 1 + 12  ; the heading, and the hint at the end
ST_LEFT0 = 192 - START_TOP - (RL_SONG + RL_PIC + RL_ONE + 3 * ROWGAP)
ST_LEFT1 = 192 - START_TOP - (RL_SONG + 3 * RL_ONE + 4 * ROWGAP)
ST_LEFT2 = 192 - START_TOP - (RL_SONG + RL_PIC + RL_PIC + RL_ONE + 4 * ROWGAP)
StartTop
    .byte 4 + ST_LEFT0 / 2, 4 + ST_LEFT1 / 2, 4 + ST_LEFT2 / 2
StartRest
    .byte ST_LEFT0 - ST_LEFT0 / 2, ST_LEFT1 - ST_LEFT1 / 2, ST_LEFT2 - ST_LEFT2 / 2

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

; BallSing: SING's ball back to where it hops (ballPos), after the picture
; band, which may have used it for snow. Called early in a line; ends it
; and 2 more (3 lines), returning early in the next. The divide starts at
; cycle 0 with stores as long as PosObject's, so the same x puts the ball
; at the same place.
BallSing
    sta WSYNC
    sta HMCLR
    lda ballPos
    sec
    sta WSYNC
PG_BALL_START
BSDiv
    sbc #15
    bcs BSDiv
    eor #7
    asl
    asl
    asl
    asl
    sta HMBL
    nop
    sta.w RESBL
PG_BALL_END
    sta WSYNC
    sta HMOVE
    rts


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

; Catcher: the catcher's lane (the middle one at EASY), bright for a
; moment after a hit. Uses 7 lines.
Catcher
    lda oneLane
    and #7
    tax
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
    .byte <(KTitle-1), <(KSing-1), <(KListen-1), <(KPlay-1)
    .byte <(KResult-1), <(KPick-1), <(KStart-1)
KernHi
    .byte >(KTitle-1), >(KSing-1), >(KListen-1), >(KPlay-1)
    .byte >(KResult-1), >(KPick-1), >(KStart-1)

; By mode (SING, PLAY, LISTEN): the title's row, the start screen's
; heading, and where its rows start in RowKind
ModeLine    .byte CL_MSING, CL_MPLAY, CL_MLISTEN
HeadLine    .byte CL_HSING, CL_HPLAY, CL_HLISTEN
Mode4       .byte 0, 4, 8
; The start screen's rows (RK_ order)
RowLo       .byte <(KRSong-1), <(KRPic-1), <(KRLevel-1), <(KRStick-1)
            .byte <(KRPlist-1), <(KRStart-1)
RowHi       .byte >(KRSong-1), >(KRPic-1), >(KRLevel-1), >(KRStick-1)
            .byte >(KRPlist-1), >(KRStart-1)
    include "rows.inc"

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
