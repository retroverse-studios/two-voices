; common.inc: the same bytes at the same addresses in every bank.
;
; Switching bank swaps the 4K the processor sees in the middle of a
; routine. Because these routines are identical in every bank, the
; instruction after a switch is the same one, just read from the new bank.
; HOTBASE is the address that selects bank 0: $1FF8 for 8K, $1FF6 for 16K,
; $1FF4 for 32K. Reading HOTBASE + n selects bank n. LOGIC_HOT selects the
; last bank, the logic bank.

    include "stubs.inc"

    org CORE

; ---------------------------------------------------------------------------
; TextGo: draw one line of words (called from Text, TextC and Wide in
; display.asm, which set up gptr and jump here at cycle 43 or 47 of a line).
; X = the bank holding the line's picture.
; ---------------------------------------------------------------------------
PG_TEXT_START
TextGo                  ; 43
    lda HOTBASE,x       ; 47  the bank holding this line (same code there)
TextGo2                 ; 47
    ldy #4              ; 49  top row
    lda #9              ; 51
    sta lc              ; 54  ten lines
    ldx #2              ; 56
TextWait
    dex
    bne TextWait        ; 56 + 9 = 65
    nop                 ; 67
    nop                 ; 69
    nop                 ; 71

; The loop: one TV line per pass, exactly 76 cycles, starting at cycle 71
; of the line before. The four quick stores end at cycles 45, 48, 51, 54.
TextLoop
    lda (gptr),y        ; 0  (from 71)
    sta GRP0            ; 3
    lda (gptr+2),y      ; 8
    sta GRP1            ; 11
    lda (gptr+4),y      ; 16
    sta GRP0            ; 19
    lda (gptr+10),y     ; 24
    sta ktmp            ; 27
    lda (gptr+8),y      ; 32
    tax                 ; 34
    lda (gptr+6),y      ; 39
    ldy ktmp            ; 42
    sta GRP1            ; 45
    stx GRP0            ; 48
    sty GRP1            ; 51
    sta GRP0            ; 54
    dec lc              ; 59
    lda lc              ; 62
    bmi TextDone        ; 64 (65 when it leaves)
    lsr                 ; 66
    tay                 ; 68
    jmp TextLoop        ; 71
TextDone                ; 65
    lda #0              ; 67
    sta GRP0            ; 70
    sta GRP1            ; 73
    sta GRP0            ; 76
PG_TEXT_END
    lda HOTBASE         ; back to bank 0, where the kernels are
    rts

; ---------------------------------------------------------------------------
; FetchMusic: A = the byte at (tmp),y in the bank holding the tune (mBank).
; Called from the logic bank, returns to it. Leaves X and Y alone.
; ---------------------------------------------------------------------------
FetchMusic
    stx fetchX
    ldx mBank
    lda HOTBASE,x       ; the tune's bank (the same code there)
    ldx fetchX
    lda (tmp),y         ; sets the flags the callers test
    sta LOGIC_HOT
    rts

; ---------------------------------------------------------------------------
; PicCall: bank 0's screen kernel draws a picture with a kernel in picture
; bank X (Y = which kernel), then comes back to bank 0.
; ---------------------------------------------------------------------------
PicCall
    lda HOTBASE,x
    jsr PIC_ENTRY
    lda HOTBASE
    rts

; PicLogic: the program runs routine Y in picture bank X and comes back to
; the logic bank. A comes back as the routine left it.
PicLogic
    lda HOTBASE,x
    jsr PIC_LOGIC
    sta LOGIC_HOT
    rts

CORE_END
