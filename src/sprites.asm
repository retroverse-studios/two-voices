; ---------------------------------------------------------------------------
; sprites.asm: the sprite library's bank (bank 1).
;
; Holds the volume's sprites (tools/picc.py writes sprdata.inc from
; sprites/*.txt) and the kernels that draw them:
;
;   KPair    the picture band as tiles (six across, rows of them) or as one
;            big sprite; also the title's parade
;   KGrid    one row of the chooser's grid: six different sprites
;
; and the routines that set the band and the parade up in vertical blank.
;
; Each frame of a sprite is a 16-byte slot, bottom row first, with zeros
; above the sprite's own rows. Slot 0 is blank. Slots start on a multiple
; of 16, so none crosses a page and the kernels' reads take the same time
; for every sprite. A sprite's colours (one a row, bottom first) are
; stored without the zeros: rows above the sprite have no pixels to colour.
; ---------------------------------------------------------------------------

    processor 6502
    include "hw.inc"
    include "layout.inc"
    include "config.inc"
    include "ram.inc"

    seg Code
    include "common.inc"

    org PIC_ENTRY
    jmp SprKernel           ; PIC_ENTRY
    jmp SprLogic            ; PIC_LOGIC

SprKernel
    lda SKHi,y
    pha
    lda SKLo,y
    pha
    rts
SprLogic
    lda SLHi,y
    pha
    lda SLLo,y
    pha
    rts

; ===========================================================================
; KGrid: one row of the chooser: the six pictures of grid row pkGR on the
; page (pkBase), each 16 rows of 2 lines, then the cursor under the chosen
; one. Ends 38 lines and returns early in the 39th (GRID_H), with the ball
; still on: the next section's first line turns it off.
;
; Players 0 and 1 are at GRIDX and GRIDX+16 (KPick put them there), three
; copies each, 32 apart, without vertical delay. Each line the loop gives
; each player a new picture between its copies: the stores end at cycles
; 18 and 26 (first copies), then 41, 44, 50 and 56. (The timing follows
; the arcade floor in the Keepers game.)
; ===========================================================================
KGrid
    sta WSYNC               ; line 1
    lda #0                  ; the last row's cursor off
    sta ENABL
    lda #6                  ; three copies, 32 apart
    sta NUSIZ0
    sta NUSIZ1
    lda #0
    sta VDELP0
    sta VDELP1
    lda #GRIDCOL0
    sta COLUP0
    lda #GRIDCOL1
    sta COLUP1
    lda #$31                ; the ball 8 wide: the cursor
    sta CTRLPF
    lda #CURSORCOL
    sta COLUPF
    lda pkGR                ; X = pkBase + 6 x the grid row
    asl
    adc pkGR
    asl
    adc pkBase
    tax
    lda PageLo,x
    sta gptr
    lda PageHi,x
    sta gptr+1
    sta WSYNC               ; line 2
    lda PageLo+1,x
    sta gptr+2
    lda PageHi+1,x
    sta gptr+3
    lda PageLo+2,x
    sta gptr+4
    lda PageHi+2,x
    sta gptr+5
    lda PageLo+3,x
    sta gptr+6
    lda PageHi+3,x
    sta gptr+7
    sta WSYNC               ; line 3
    lda PageLo+4,x
    sta gptr+8
    lda PageHi+4,x
    sta gptr+9
    lda PageLo+5,x
    sta gptr+10
    lda PageHi+5,x
    sta gptr+11
    sta WSYNC               ; line 4: wait to cycle 70, where the loop starts
PG_GRID_START
    ldx #13
GridWait
    dex
    bne GridWait            ; 2 + 64 = 66
    ldy #15                 ; 68
    nop                     ; 70
; Each pass is one line, 76 cycles, starting at cycle 70 of the line
; before. Two passes a row: GridA, then GridB, which steps to the next row.
GridA
    lda (gptr+8),y          ; 75   the fifth picture, kept for later
    sta ktmp                ; 2
    lda (gptr+10),y         ; 7    the sixth
    sta ktmp+1              ; 10
    lda (gptr),y            ; 15   the first
    sta GRP0                ; 18
    lda (gptr+2),y          ; 23   the second
    sta GRP1                ; 26
    lda (gptr+6),y          ; 31   the fourth
    tax                     ; 33
    lda (gptr+4),y          ; 38   the third
    sta GRP0                ; 41   after player 0's first copy
    stx GRP1                ; 44   after player 1's first copy
    lda ktmp                ; 47
    sta GRP0                ; 50   after player 0's second copy
    lda ktmp+1              ; 53
    sta GRP1                ; 56   after player 1's second copy
    nop                     ; 58
    nop                     ; 60
    nop                     ; 62
    nop                     ; 64
    nop                     ; 66
    nop                     ; 68
    nop                     ; 70
GridB
    lda (gptr+8),y          ; 75
    sta ktmp                ; 2
    lda (gptr+10),y         ; 7
    sta ktmp+1              ; 10
    lda (gptr),y            ; 15
    sta GRP0                ; 18
    lda (gptr+2),y          ; 23
    sta GRP1                ; 26
    lda (gptr+6),y          ; 31
    tax                     ; 33
    lda (gptr+4),y          ; 38
    sta GRP0                ; 41
    stx GRP1                ; 44
    lda ktmp                ; 47
    sta GRP0                ; 50
    lda ktmp+1              ; 53
    sta GRP1                ; 56
    dey                     ; 58
    nop                     ; 60
    nop                     ; 62
    nop                     ; 64
    jmp GridNext            ; 67  (3 cycles that keep dey's flags)
GridNext
    bpl GridA               ; 70
PG_GRID_END
    lda #0                  ; 71
    sta GRP0                ; 74
    sta GRP1                ; 1 of line 37
    ldx #0                  ; the cursor, under the chosen picture, if it
    lda pkGR                ; is in this grid row
    cmp pkCRow
    bne GridNoCursor
    ldx #2
GridNoCursor
    sta WSYNC               ; line 37: blank
    stx ENABL               ; lines 38 and 39: the cursor
    sta WSYNC
    rts                     ; the caller's next line ends line 39 and
                            ; turns the ball off as the next line starts

; ===========================================================================
; KPair: two players, each with a picture and a colour a row. ppre blank
; lines, then plines lines of rows, prep lines a row, then ppost blank
; lines. Every row's first line sets the players from pg0-pc1 as it
; starts; its second line reads the next row into them. Rows count down
; and wrap within the 16-row slot, so tiles repeat every 16 rows.
; Uses 2 + ppre + plines + ppost lines.
; ===========================================================================
KPair
    sta WSYNC               ; line 1 (the call took most of it)
    lda bandBk
    sta COLUBK
    lda bandN0
    sta NUSIZ0
    sta REFP0               ; bit 3: turned round
    lda bandN1
    sta NUSIZ1
    sta REFP1
    lda #0
    sta VDELP0
    sta VDELP1
    sta GRP0
    sta GRP1
    ldy ppre
    sta WSYNC               ; line 2
    beq PairTop
PairPre
    sta WSYNC
    dey
    bne PairPre
PairTop                     ; a row's first line
    lda pg0
    sta GRP0
    lda pg1
    sta GRP1
    lda pc0
    sta COLUP0
    lda pc1
    sta COLUP1              ; 24 (27 after a branch, 33 after PairPre)
    lda prep
    sta prc
    dec plines
    beq PairEnd
    dec prc
    sta WSYNC
    ldy pk                  ; the row's second line: read the next row
    lda (pa),y
    sta pg0
    lda (pb),y
    sta pg1
    lda (ca),y
    sta pc0
    lda (cb),y
    sta pc1
    dey
    tya
    and #15
    sta pk
    dec plines
    beq PairEnd
    dec prc
    sta WSYNC               ; (the flags are dec prc's)
    beq PairTop
PairIdle
    dec plines
    beq PairEnd
    dec prc
    sta WSYNC
    beq PairTop
    bne PairIdle
PairEnd
    sta WSYNC
    lda #0
    sta GRP0
    sta GRP1
    ldy ppost
    beq PairDone
PairPost
    sta WSYNC
    dey
    bne PairPost
PairDone
    rts

; ===========================================================================
; Routines for the program (PicLogic)
; ===========================================================================

; SprPrep: the band shows sprite picItem - FIRSTSPR, as six tiles or BIG
; (picSel bit 7). The band's lines depend on its kind (bandT).
SprPrep
    lda #SPRBANK
    sta picBank
    lda #K_PAIR
    sta picKern
    lda #SKYCOL
    sta bandBk
    lda #0
    sta ppre
    sta ppost
    lda picItem
    sec
    sbc #FIRSTSPR
    tax                     ; X = the sprite
    lda SprCL,x             ; colours, the same for both players
    sta ca
    sta cb
    lda SprCH,x
    sta ca+1
    sta cb+1
    lda #2
    sta prep
    lda SprA,x
    jsr SlotPtr
    lda spt
    sta sfa
    lda spt+1
    sta sfa+1
    lda SprB,x
    jsr SlotPtr             ; frame A in sfa, frame B in spt
    ldy bandT
    lda TileLin,y
    sta plines
    lda picSel
    bmi SPBig

; Tiles: six across, rows of them every 16 rows; they drift right a pixel
; every 4 frames and hop up a row as each note starts. Two-frame sprites
; show frame A on player 0 and B on player 1, swapping every 16 frames.
    lda #6
    sta bandN0
    sta bandN1
    lda frame
    and #16
    bne SPSwap
    lda sfa
    sta pa
    lda sfa+1
    sta pa+1
    lda spt
    sta pb
    lda spt+1
    sta pb+1
    jmp SPTileX
SPSwap
    lda sfa
    sta pb
    lda sfa+1
    sta pb+1
    lda spt
    sta pa
    lda spt+1
    sta pa+1
SPTileX
    lda frame
    lsr
    lsr
    and #15
    clc
    adc #TILEX
    sta picX0
    adc #16
    sta picX1
    ldy #15                 ; the first row: the top of the slot
    lda beat
    cmp #6
    bcs SPRow
    ldy #14                 ; a note has just started: up a row
    jmp SPRow

; Big: one player four times as wide, its rows prep lines tall, centred in
; the band. Frames A and B take turns every 32 frames.
SPBig
    lda #7
    sta bandN0
    lda #0
    sta bandN1
    lda #BIGX
    sta picX0
    sta picX1
    lda frame
    and #32
    beq SPBigA
    lda spt
    sta sfa
    lda spt+1
    sta sfa+1
SPBigA
    lda sfa
    sta pa
    lda sfa+1
    sta pa+1
    lda #<SLOTS             ; player 1: the blank slot
    sta pb
    lda #>SLOTS
    sta pb+1
    ldy bandT
    lda SprH,x              ; rows
    clc
    adc BigBase,y           ; the tables for this band
    tax
    lda BigRep,x
    sta prep
    lda BigLin,x
    sta plines
    lda BigTop,x
    pha
    lda BigBand,y           ; the blank lines: half above, half below
    sec
    sbc plines
    tax
    lsr
    sta ppre
    txa
    sec
    sbc ppre
    cpy #BT_LTITLE          ; LISTEN with its title under the band: the
    bne SPBigPost           ; band is 20 lines shorter at the bottom
    sbc #BAND_LFUL-BAND_LTIT ; (carry set)
SPBigPost
    sta ppost
    pla
    tay
    ; fall through

; SPRow: the first row (Y) into pg0-pc1, and pk to the row after it.
SPRow
    lda (pa),y
    sta pg0
    lda (pb),y
    sta pg1
    lda (ca),y
    sta pc0
    lda (cb),y
    sta pc1
    dey
    tya
    and #15
    sta pk
    rts

; SlotPtr: spt = the address of slot A. Keeps X.
SlotPtr
    pha
    lsr
    lsr
    lsr
    lsr
    sta spt+1
    pla
    asl
    asl
    asl
    asl
    clc
    adc #<SLOTS
    sta spt
    lda spt+1
    adc #>SLOTS
    sta spt+1
    rts

; ParPrep: the title's parade, in the parade block (parade, in the union;
; bank 0 copies it to the pair kernel's bytes just before it is drawn).
; Parade p = (frameHi / 2) mod NPARADES, so each shows for about 8
; seconds: player 0 shows sprite ParA with its copies (ParN0), player 1
; sprite ParB with ParN1, ParGap pixels to the right. They move ParSpd
; eighths of a pixel a frame, and step (frame A, frame B) every 8 frames.
ParPrep
    lda frameHi
    lsr
PPMod
    cmp #NPARADES
    bcc PPGot
    sbc #NPARADES
    bcs PPMod
PPGot
    tax
    stx pscr
    lda ParSpd,x
    clc
    adc parSub
    tay
    and #7
    sta parSub
    tya
    lsr
    lsr
    lsr
    clc
    adc parX0
    cmp #160
    bcc PPX
    sbc #160
PPX
    sta parX0
    clc
    adc ParGap,x
    cmp #160
    bcc PPX1
    sbc #160
PPX1
    sta parX1
    lda ParN0,x
    sta parN0
    lda ParN1,x
    sta parN1
    lda #2
    sta parade+13           ; prep
    lda #PARADE_H
    sta parade+14           ; plines
    lda ParA,x
    ldy #0
    jsr ParSprite
    ldx pscr
    lda ParB,x
    ldy #2
    jsr ParSprite
    ldy #15                 ; the first row (15) into the block, pk = 14
    lda (parade),y
    sta parade+9
    lda (parade+2),y
    sta parade+10
    lda (parade+4),y
    sta parade+11
    lda (parade+6),y
    sta parade+12
    lda #14
    sta parade+8
    rts

; ParSprite: sprite A for player Y/2: its picture to parade+Y, its colours
; to parade+4+Y.
ParSprite
    sty pscr+1
    tax
    lda SprCL,x
    sta parade+4,y
    lda SprCH,x
    sta parade+5,y
    lda frame
    and #8
    beq PSA
    lda SprB,x
    jmp PSB
PSA
    lda SprA,x
PSB
    jsr SlotPtr
    ldy pscr+1
    lda spt
    sta parade,y
    lda spt+1
    sta parade+1,y
    rts

; By the band's kind (BT_...): its lines for tiles; for BIG, where its
; tables start and its lines (LISTEN with its title takes 20 off the end).
TileLin .byte BAND_BIG, BAND_MENU, BAND_SING, BAND_LTIT, BAND_LFUL
BigBase .byte 0-1, 16-1, 32-1, 48-1, 48-1    ; (heights start at 1)
BigBand .byte BAND_BIG, BAND_MENU, BAND_SING, BAND_LFUL, BAND_LFUL

SKLo    .byte <(KPair-1), <(KPair-1), <(KGrid-1)
SKHi    .byte >(KPair-1), >(KPair-1), >(KGrid-1)
SLLo    .byte <(SprPrep-1), <(ParPrep-1)
SLHi    .byte >(SprPrep-1), >(ParPrep-1)

SPRITES_CODE_END
    include "sprdata.inc"
SPRITES_END
