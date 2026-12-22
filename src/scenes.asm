; ---------------------------------------------------------------------------
; scenes.asm: the scenes and patterns bank (bank 2).
;
; Holds the volume's scenes (tools/picc.py writes scndata.inc from
; scenes/<volume>.txt), the mazes and the patterns' tables, and two kernels:
;
;   KScene    a mirrored playfield picture of 20 rows, a colour a row, with
;             two sprites over it (snow, smoke, a gull, the moon), and snow
;             drawn with the missiles and the ball
;   KPattern  the playfield as a circle (or the whole band) of colours:
;             rainbow bars, circles growing out and in, a pulse and a flash
;             on each note
;
; Both draw the band in steps: the first line of a step sets the playfield,
; its colour and the sprites; the rest of the step works out the next step.
; A step is two lines, and `idle` more (one in SING, two in LISTEN), so the
; same picture can be drawn taller. The step counter (stp) counts down to
; 0. A map (rmp) gives each step its row of the picture: two steps a row,
; with more of the top and bottom rows in LISTEN. The band's kind (bandT)
; picks the steps, the extra lines and the map (the Bt tables at the end).
; ---------------------------------------------------------------------------

    processor 6502
    include "hw.inc"
    include "layout.inc"
    include "config.inc"
    include "ram.inc"

    seg Code
    include "common.inc"

    org PIC_ENTRY
    jmp ScnKernel           ; PIC_ENTRY
    jmp ScnLogic            ; PIC_LOGIC

ScnKernel
    lda ScKHi,y
    pha
    lda ScKLo,y
    pha
    rts
ScnLogic
    lda ScLHi,y
    pha
    lda ScLLo,y
    pha
    rts

; (SnowSet comes before the kernel so that the kernel's loop sits in one page.)
; SnowSet: A = the snow's colour (0: no snow), Y = the ball's x. The flakes'
; steps and places for this frame (section 3.5 of the specification), and
; player 0's colour where its prop is not drawn (snC0). Missile 0 falls a
; step every 4 frames, missile 1 every 8, both repeating every 8 steps;
; the ball falls through the top 16 steps of the band, a step every 4
; frames. They sway a pixel every 64 frames.
SnowSet
    sta snC0
    tax
    bne SnOn
    lda bandC0              ; no snow: player 0 keeps its colour,
    sta snC0
    lda #$FF                ; no flake ever on
    sta snF0
    sta snF1
    sta snF2
    rts
SnOn
    lda frame
    lsr
    lsr
    tax                     ; X = frame / 4
    eor #$FF
    and #7
    sta snF0
    txa
    clc
    adc #5
    and #15
    eor #$FF
    sec
    adc stp                 ; the top step, less (frame / 4 + 5) mod 16
    sta snF2
    txa
    lsr
    eor #$FF
    clc
    adc #3
    and #7
    sta snF1
    lda frame               ; the sway: 0-3, a step every 64 frames
    asl
    rol
    rol
    rol
    and #3
    tax
    lsr                     ; missile 0: half as far, through the middle
    sec                     ; of player 0's prop (the lit windows), so that
    adc picX0               ; its flakes pass behind it (on the prop's
    adc #4                  ; lines player 0's colour is the prop's; a
                            ; missile shows a pixel left of a player)
    sta snX0
    txa
    sty snXB
    clc
    adc snXB
    sta snXB
    txa
    eor #$FF
    sec
    adc #SNOWX1
    sta snX1
    lda bandN0              ; the missiles 2 pixels wide
    ora #$10
    sta bandN0
    lda bandN1
    ora #$10
    sta bandN1
    rts

; ===========================================================================
; KScene: uses 2 + (2 + idle) x (steps) lines. The first step's values are
; worked out in vertical blank (ScnPrep), player 0's colour too. In the
; loop X holds sprite 1's next row and A sprite 0's.
;
; The snow (a scene with "snow:"): the missiles and the ball are switched
; on and off in each step's last extra line (SING and LISTEN; the title's
; band has none, so no snow there). The stack pointer points at ENABL: PHP
; writes the processor's flags there and, one byte down each time, to ENAM1
; and ENAM0; bit 1 of the flags is the zero flag, which is the enable bit.
; Each compare sets it for one object. Player 0's colour is set every step,
; late in the step's last line: its prop's colour on steps where the prop
; is drawn, the snow's colour on the others, so missile 0's flakes are
; snow-coloured.
; ===========================================================================
KScene
    sta WSYNC               ; line 1
    lda bandBk
    sta COLUBK
    lda bandN0
    sta NUSIZ0
    sta REFP0
    lda bandN1
    sta NUSIZ1
    sta REFP1
    lda bandC1
    sta COLUP1
    lda #0
    sta VDELP0
    sta VDELP1
    lda #$11                ; mirrored playfield, the ball 2 pixels wide
    sta CTRLPF
    tsx                     ; the stack points at the enable registers
    stx spSave
    ldx #ENABL
    txs
    ldx nxt1
    lda nxt0
    ldy ncol
    sta WSYNC               ; line 2
    jmp ScLineA             ; (3 cycles, as the loop's jump takes)
PG_SCENE_START
ScOff1                      ; (from 25) sprite 1 has no row on the next step
    lda #0                  ; 27
    beq ScSet1              ; 30
ScOff0                      ; (from 50) nor sprite 0: the snow's colour
    lda #0                  ; 52
    ldy snC0                ; 55
    nop                     ; 57
    jmp ScSet0              ; 60
; The step's extra lines (X of them), after its first line. The last one
; switches the snow's flakes for the step, then the next step is worked
; out as below, starting a cycle later (36).
ScIdle
    sta WSYNC
    dex
    bne ScIdle              ; 4: X is 0
    ldy stp                 ; 7
    cpy snF2                ; 10  the ball: on its one step
    php                     ; 13  ENABL
    tya                     ; 15
    and #7                  ; 17
    cmp snF1                ; 20  missile 1: every 8 steps
    php                     ; 23  ENAM1
    cmp snF0                ; 26  missile 0: every 8 steps
    php                     ; 29  ENAM0
    ldx #ENABL              ; 31
    txs                     ; 33
    jmp ScCalc              ; 36
ScLineA                     ; (3 cycles in: the branch)
    sta GRP0                ; 6
    stx GRP1                ; 9
    sty COLUPF              ; 12
    lda npf0
    sta PF0                 ; 18
    lda npf1
    sta PF1                 ; 24
    lda npf2
    sta PF2                 ; 30
    ldx idle                ; 33
    bne ScIdle              ; 35  (36 to the extra lines)
ScCalc                      ; 35, or 36 from the extra lines
    dec stp                 ; 40  the next step
    bmi ScEnd               ; 42  past step 0: the band is done
    ldy stp                 ; 45
    lda (rmp),y             ; 50  its row of the picture
    tay                     ; 50
    lda (sp0),y
    sta npf0
    lda (sp1),y
    sta npf1
    lda (sp2),y
    sta npf2
    lda (scp),y
    sta ncol                ; 84: the second line, cycle 8
    lda stp                 ; sprite 1's row: (stp + o1) & m1, if under h1
    clc
    adc o1
    and m1
    cmp h1
    bcs ScOff1              ; 24
    tay
    lda (g1p),y             ; 31
ScSet1
    tax                     ; 33 at most (cycles in the second line)
    lda stp                 ; sprite 0
    clc
    adc o0
    and m0
    cmp h0
    bcs ScOff0              ; 49
    tay
    lda (g0p),y             ; 56
    ldy bandC0              ; 59  the prop's colour
ScSet0
    nop                     ; 61 (62 from ScOff0)
    sty COLUP0              ; 64 or 65: right of x 115 in this line, so
                            ; the prop's pixels here keep their colour
    ldy ncol                ; 68 at most
    sta WSYNC               ; 71 (72 from the extra lines)
    jmp ScLineA
PG_SCENE_END
; Past step 0 the next step's tables are not read: with Y at $FF they could
; cross pages and make the line too long. The step's second line still ends
; with a WSYNC, as in the loop.
ScEnd
    sta WSYNC
    sta WSYNC
    lda #0                  ; the line after the band
    sta GRP0
    sta GRP1
    sta PF0
    sta PF1
    sta PF2
    sta ENAM0
    sta ENAM1
    sta ENABL
    ldx spSave
    txs
    rts

; SetFrame: sp0-sp2 = playfield frame A.
SetFrame
    tay
    lda FrP0L,y
    sta sp0
    lda FrP0H,y
    sta sp0+1
    lda FrP1L,y
    sta sp1
    lda FrP1H,y
    sta sp1+1
    lda FrP2L,y
    sta sp2
    lda FrP2H,y
    sta sp2+1
    rts

; (SetFrame is here so that the pattern kernel's loop sits in one page.)

; ===========================================================================
; KPattern: uses 2 + (2 + idle) x (steps) lines. Each step's playfield is the
; middle w columns (w from the circle's table, prof), mirrored; its colour
; comes from the colour table (scp) at the step plus phase, ORed with tint.
; ===========================================================================
KPattern
    sta WSYNC               ; line 1
    lda bandBk
    sta COLUBK
    lda #0
    sta GRP0
    sta GRP1
    sta VDELP0
    sta VDELP1
    lda #$21
    sta CTRLPF
    ldy ncol
    sta WSYNC               ; line 2
    jmp PtLineA
PG_PAT_START
PtIdle                      ; as ScIdle
    sta WSYNC
    dex
    bne PtIdle              ; 4: X is 0
    ldx #4                  ; 6
PtIdleD
    dex
    bne PtIdleD             ; 25
    jmp PtCalc              ; 28
PtLineA                     ; (3 in)
    sty COLUPF              ; 6
    lda npf0
    sta PF0                 ; 12
    lda npf1
    sta PF1                 ; 18
    lda npf2
    sta PF2                 ; 24
    ldx idle
    bne PtIdle              ; 29
PtCalc
    dec stp
    ldy stp
    lda (rmp),y             ; how far the next step is from the middle
    tay
    lda (prof),y
    tax                     ; the circle's half width there, in columns
    lda PfW0,x
    sta npf0
    lda PfW1,x
    sta npf1
    lda PfW2,x
    sta npf2
    lda stp
    clc
    adc phase
    tay
    lda (scp),y
    ora tint
    sta ncol
    tay
    bit stp
    sta WSYNC
    bpl PtLineA
PG_PAT_END
    lda #0
    sta PF0
    sta PF1
    sta PF2
    rts

; ===========================================================================
; ScnPrep (PicLogic): set up this frame's band for picItem, a scene
; (2 to NSCENES+1) or a pattern (FIRSTPAT on).
; ===========================================================================
ScnPrep
    lda #SCNBANK
    sta picBank
    ldx bandT
    lda BtSteps,x           ; steps less one
    sta stp
    lda BtIdle,x
    sta idle
    lda BtAdj,x
    sta ScAdj
    lda picItem
    cmp #FIRSTPAT
    bcc SPScene
    sbc #FIRSTPAT
    cmp #PAT_MAZE
    bne SPNotMaze
    jmp SPMaze
SPNotMaze
    jmp SPPattern

; ---- a scene --------------------------------------------------------------
SPScene
    sec
    sbc #2
    tax                     ; X = the scene
    stx ScIdx
    lda ScSky,x
    sta bandBk
    ; its playfield frame: by its rule, masked to its number of frames
    lda ScFRule,x
    jsr Ticker
    and ScFMask,x
    clc
    adc ScFr0,x
    jsr SetFrame
    ; its colours: by its rule, masked to its number of colour columns
    ldx ScIdx
    lda ScCRule,x
    jsr Ticker
    and ScCMask,x
    clc
    adc ScCol0,x
    tay
    lda ColVL,y
    sta scp
    lda ColVH,y
    sta scp+1
    ; the two sprites
    ldx ScIdx
    ldy ScPr0,x
    ldx #0
    jsr PropSet
    ldx ScIdx
    ldy ScPr1,x
    ldx #1
    jsr PropSet
    ldx ScIdx
    lda ScSnow,x            ; its snow's colour, or 0
    ldy ScSnowX,x
    jsr SnowSet
    lda #K_SCENE
    sta picKern
    jmp FirstStep

; ---- the maze: a scene whose frames reveal it path by path ----------------
; Every 32 frames a step: steps 0 to MAZE_LEVELS-1 open more of it, the
; rest of 16 hold it whole, then the next maze.
SPMaze
    lda #MAZESKY
    sta bandBk
    lda frameHi
    asl
    asl
    asl
    sta Steps
    lda frame
    lsr
    lsr
    lsr
    lsr
    lsr
    ora Steps               ; A = the step
    pha
    and #15
    cmp #MAZE_LEVELS
    bcc SPMLevel
    lda #MAZE_LEVELS-1
SPMLevel
    sta Steps
    pla
    lsr
    lsr
    lsr
    lsr                     ; which maze: the 16-step count, mod NMAZES
SPMMod
    cmp #NMAZES
    bcc SPMGot
    sbc #NMAZES
    bcs SPMMod
SPMGot
    tax
    lda MazeFr0,x
    clc
    adc Steps
    jsr SetFrame
    lda #<MazeCol
    sta scp
    lda #>MazeCol
    sta scp+1
    ldy #0
    ldx #0
    jsr PropSet
    ldy #0
    ldx #1
    jsr PropSet
    lda #0
    jsr SnowSet
    lda #K_SCENE
    sta picKern
    jmp FirstStep

; Ticker: A = a count for rule A: 0 still (0), 1 the melody's note,
; 2 every 8 frames, 3 every 16, 4 every 32, 5 the note and every 8 frames
; (a flicker that follows the tune). Keeps X.
Ticker
    tay
    beq TkDone              ; 0: still
    lda tone
    dey
    beq TkDone              ; 1: the note
    lda frame
    lsr
    lsr
    lsr
    dey
    beq TkDone              ; 2: every 8
    dey
    bne TkNot16
    lsr                     ; 3: every 16
    rts
TkNot16
    dey
    bne TkMix
    lsr                     ; 4: every 32
    lsr
    rts
TkMix
    clc                     ; 5: the note and every 8
    adc tone
TkDone
    rts

; PropSet: sprite X (0 or 1) of the band is prop Y (0 = none): a picture
; from PrA / PrB (taking turns when frame AND PrAnim is not 0), PrH rows
; tall, at x PrX (drifting right if PrMove), its rows at steps given by
; PrO and PrM, in colour PrCol, with copies PrNus. A prop that falls (snow)
; repeats every 16 steps and moves down a step every 4 frames.
PropSet
    lda #0
    sta h0,x                ; none: no rows
    cpy #0
    bne PSShow
    rts
PSShow
    lda PrH,y
    sta h0,x
    lda PrM,y
    sta m0,x
    lda PrCol,y
    sta bandC0,x
    lda PrNus,y
    sta bandN0,x
    lda PrFall,y
    beq PSStill
    lda frame               ; falling: down a step every 4 frames
    lsr
    lsr
    cpx #0
    beq PSFall0
    clc
    adc #7                  ; sprite 1's snow is out of step with sprite 0's
PSFall0
    clc
    adc PrO,y
    clc
    adc ScAdj
    sta o0,x
    lda frame               ; and it sways
    lsr
    lsr
    lsr
    lsr
    lsr
    and #3
    clc
    adc PrX,y
    jmp PSX
PSStill
    lda PrO,y
    clc
    adc ScAdj
    sta o0,x
    lda PrX,y
    sta Steps
    lda PrMove,y
    beq PSFixed
    lda frame               ; drifting: once across every 256 frames
    lsr
    lsr
    lsr
    sta PropWho
    lda frame
    lsr
    clc
    adc PropWho
    clc
    adc Steps
    jmp PSX
PSFixed
    lda Steps
PSX
    cmp #160
    bcc PSXok
    sbc #160
PSXok
    sta picX0,x
    ; the picture
    lda frame
    and PrAnim,y
    beq PSPicA
    lda PrBL,y
    sta Steps
    lda PrBH,y
    jmp PSPic
PSPicA
    lda PrAL,y
    sta Steps
    lda PrAH,y
PSPic
    cpx #0
    bne PSPic1
    sta g0p+1
    lda Steps
    sta g0p
    rts
PSPic1
    sta g1p+1
    lda Steps
    sta g1p
    rts

; FirstStep: the band's first (top) step into npf0-npf2, ncol, nxt0 and
; nxt1, as the kernel works out each later one; and player 0's colour for
; it.
FirstStep
    ldx bandT
    lda BtRowL,x
    sta rmp
    lda BtRowH,x
    sta rmp+1
    ldy stp
    lda (rmp),y
    tay
    lda (sp0),y
    sta npf0
    lda (sp1),y
    sta npf1
    lda (sp2),y
    sta npf2
    lda (scp),y
    sta ncol
    lda #0
    sta nxt0
    sta nxt1
    ldx snC0
    lda stp
    clc
    adc o0
    and m0
    cmp h0
    bcs FSOff0
    tay
    lda (g0p),y
    sta nxt0
    ldx bandC0
FSOff0
    stx COLUP0
    lda stp
    clc
    adc o1
    and m1
    cmp h1
    bcs FSOff1
    tay
    lda (g1p),y
    sta nxt1
FSOff1
    rts

; ---- a pattern ------------------------------------------------------------
; A = the pattern: 0 rainbow, 1 circle out, 2 circle in, 3 pulse, 4 flash.
SPPattern
    pha
    lda #0
    jsr SnowSet
    pla
    tax
    lda #K_PATTERN
    sta picKern
    lda #PATSKY
    sta bandBk
    lda #0
    sta tint
    lda #<Rainbow
    sta scp
    lda #>Rainbow
    sta scp+1
    lda frame               ; the colours move up a step every 2 frames
    lsr
    and #31
    sta phase
    lda frame               ; the circle: radius 0-15, a step every 4 frames
    lsr
    lsr
    and #15
    cpx #PAT_OUT
    beq SPRad
    eor #15
    cpx #PAT_IN
    beq SPRad
    lda beat                ; pulse: big as a note starts, then smaller
    lsr
    cmp #16
    bcc SPPulse
    lda #15
SPPulse
    eor #15
    cpx #PAT_PULSE
    beq SPRad
    lda #16                 ; rainbow and flash: the whole band
SPRad
    tay
    lda ProfL,y
    sta prof
    lda ProfH,y
    sta prof+1
    cpx #PAT_FLASH
    bne SPFirst
    ; flash: the whole band in a colour for the note, fading after it
    lda #<ZeroCol
    sta scp
    lda #>ZeroCol
    sta scp+1
    lda #0
    sta phase
    lda tone
    and #7
    tay
    lda FlashHue,y
    sta tint
    lda beat
    cmp #12
    bcc SPFade
    lda #12
SPFade
    eor #$FF
    sec
    adc #14                 ; 14 - beat, down to 2
    and #$0E
    ora tint
    sta tint
SPFirst
    ldx bandT
    lda BtFoldL,x
    sta rmp
    lda BtFoldH,x
    sta rmp+1
    ldy stp
    lda (rmp),y
    tay
    lda (prof),y
    tax
    lda PfW0,x
    sta npf0
    lda PfW1,x
    sta npf1
    lda PfW2,x
    sta npf2
    lda stp
    clc
    adc phase
    tay
    lda (scp),y
    ora tint
    sta ncol
    rts

; The band's kinds (BT_...): title, SING, LISTEN with its title, LISTEN.
; Steps less one; extra lines a step; added to the props' offsets
; (LISTEN's map has five steps under the picture's bottom row); the maps.
BtSteps .byte 39, 39, 41, 46
BtIdle  .byte 0, 1, 2, 2
BtAdj   .byte 0, 0, 0, $FB
BtRowL  .byte <(RowMapL+5), <(RowMapL+5), <(RowMapL+5), <RowMapL
BtRowH  .byte >(RowMapL+5), >(RowMapL+5), >(RowMapL+5), >RowMapL
BtFoldL .byte <FoldMapT, <FoldMapT, <(FoldMapL+5), <FoldMapL
BtFoldH .byte >FoldMapT, >FoldMapT, >(FoldMapL+5), >FoldMapL

; The snow: missile 1's place before it sways
SNOWX1  = 138

ScKLo   .byte <(KScene-1), <(KPattern-1)
ScKHi   .byte >(KScene-1), >(KPattern-1)
ScLLo   .byte <(ScnPrep-1)
ScLHi   .byte >(ScnPrep-1)

SCENES_CODE_END
    include "scndata.inc"
SCENES_END
