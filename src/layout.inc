; layout.inc: fixed addresses shared by every bank.
;
; The cartridge is 8K (F8, two 4K banks) or 16K (F6, four banks). The last
; bank holds the program and the music (the "logic bank"). Bank 0 holds the
; screen-drawing code (the "kernels"). Lines of words fill the space left in
; every bank. Every bank starts with the same few small routines at the same
; addresses (common.inc), so the program can switch bank in the middle of a
; routine and carry on with the next instruction in the other bank.

STUBS        = $F000     ; stubs.inc, identical in every bank
CORE         = $F020     ; common.inc: the part that draws a line of words
KERNEL_ENTRY = $F080     ; bank 0: the screen kernels start here
RESET_ADDR   = $F080     ; logic bank: the program starts here
LOGIC_HOT    = $1FF9     ; reading or writing here selects the last bank

; Screens
SC_TITLE  = 0
SC_MENU   = 1
SC_SING   = 2
SC_PLAY   = 3
SC_RESULT = 4

; Text: the 48-pixel block starts at this x, players 0 and 1 eight apart.
; Measured in the studio's checker: the block draws correctly with its left
; edge at x 55 to 61 (atari-2600 gotchas), so 58, the middle. PosObject
; puts a player exactly at the x it is given.
TEXTX     = 58
P0X       = TEXTX
; The ball's position for syllable centre x = 0: the ball is 4 pixels wide,
; so it starts 2 pixels left of the centre. The ball shows one pixel left
; of where the players show for the same value (measured in both
; emulators), so 1, not 2.
BALLX0    = TEXTX - 1

; The ball
BANDH     = 16           ; lines in the band above each line of words
BALLH     = 4            ; ball height in lines
ARCH      = 10           ; height of a hop in lines

; PLAY
LEAD      = 112          ; notes appear this many frames before they are due
