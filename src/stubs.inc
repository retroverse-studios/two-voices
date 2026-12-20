; stubs.inc: small routines at $F000, the same in every bank (see common.inc).

    org STUBS

; Power-on: the console may start in any bank. Go to the logic bank.
Start
    sei
    cld
    sta LOGIC_HOT
    jmp RESET_ADDR

; FetchByte: A = the byte at (fptr),y in bank X. Returns in the logic bank.
; Leaves X and Y alone.
FetchByte
    lda HOTBASE,x
    lda (fptr),y
    sta LOGIC_HOT
    rts

; CallKernel: draw the 192 visible lines. The kernels are in bank 0.
CallKernel
    lda HOTBASE
    jsr KERNEL_ENTRY
    sta LOGIC_HOT
    rts
