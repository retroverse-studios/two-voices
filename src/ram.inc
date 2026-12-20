; ram.inc: the 128 bytes of RAM, shared by every bank.
;
; The 2600 has 128 bytes, and the stack lives at the top of them. The
; screens never run at once, so SING, PLAY and the result screen share one
; area ("the union" at U).

    seg.u Variables
    org $80

; ---- music engine: channel 0 is the melody, channel 1 the bass ----
ptrLo     ds 2         ; next event in each channel's stream
ptrHi     ds 2
cnt       ds 2         ; frames left in the current event
vol       ds 2         ; envelope volume
outv      ds 2         ; volume written this frame
tone      ds 2         ; current tone index (the tree's lights use the melody's)
gap       ds 1         ; frames of silence left before the next verse or the end
musicOn   ds 1         ; 0 = silent
quiet     ds 1         ; 1 = half volume (the menu's preview)
prevLo    ds 1         ; frames left of a preview; 0 = play to the end
prevHi    ds 1
mute      ds 1         ; PLAY: 1 = the melody's current note was not hit
mBank     ds 1         ; the bank holding the tune now playing
fetchX    ds 1         ; FetchMusic keeps X here

; ---- control ----
frame     ds 1
now       ds 1         ; PLAY's clock: 0 when the music starts
screen    ds 1         ; SC_TITLE ... SC_RESULT
song      ds 1         ; chosen song, 0-based
mode      ds 1         ; 0 = SING, 1 = PLAY
verse     ds 1         ; verse being sung, 0-based
vIndex    ds 1         ; the same verse in the volume's verse tables
joyPrev   ds 1         ; joystick bits last frame (1 = pressed)
btnPrev   ds 1         ; fire, Reset, Select last frame
joyNow    ds 1         ; joystick bits this frame
newBtn    ds 1         ; buttons newly pressed this frame
tmp       ds 4         ; scratch
fptr      ds 2         ; pointer for FetchByte

; ---- kernel ----
gptr      ds 12        ; six pointers to the six 8-pixel columns of a text line
lc        ds 1         ; text: line counter
ktmp      ds 3         ; kernel scratch

; ---- the union ----
U         ds 55

; Text slots: which line of words each place on screen shows
; (bank, low byte, high byte of its picture). SING, the menu and the result.
slotB     = U          ; 4 slots
slotL     = U+4
slotH     = U+8

; SING
lyrL      = U+12       ; the words stream: one byte for each melody note
lyrH      = U+13
lyrB      = U+14       ; bank it is in
linL      = U+15       ; the line list: two bytes for each line of words
linH      = U+16
linB      = U+17
lineK     = U+18       ; line being sung; even lines in slot 0, odd in slot 1
ballFrom  = U+19       ; x of the syllable the ball sits on (0-47)
ballTo    = U+20       ; x of the next syllable
ballBand  = U+21       ; band the ball sits in (0 or 1)
toBand    = U+22       ; band of the next syllable
flightLen = U+23       ; frames the hop takes (0 = no next syllable)
toNext    = U+24       ; frames until the next syllable starts
hopSmall  = U+25       ; 1 = the next note holds the same syllable
ballPos   = U+26       ; screen x of the ball
ballLine  = U+27       ; ball's top line within its band
ballSlot  = U+28       ; band the ball is drawn in

; PLAY: notes waiting to be hit, by time. rows[s] holds the lane bit of the
; note due in the 4-frame slot s (mod 32).
rows      = U          ; 32 bytes
leadL     = U+32       ; a second reader of the melody, LEAD frames ahead
leadH     = U+33
leadCnt   = U+34
leadDone  = U+35
lanL      = U+36       ; the lane stream: four 2-bit lanes a byte
lanH      = U+37
lanB      = U+38
laneByte  = U+39
laneLeft  = U+40
curSlot   = U+41       ; slot of the melody note now sounding
oneLane   = U+42       ; 1 = left difficulty at B: everything in the middle lane
countin   = U+43       ; 1 = notes are falling but the music has not started
hitFlash  = U+44       ; frames left of the catcher's flash
hits      = U+45
streak    = U+46
best      = U+47
hdrBuf    = U+48       ; 6 wide-font codes: the score line at the top (48-53)

; RESULT: four lines of big digits (24 codes), after PLAY's rows are done
wideBuf   = U+12       ; U+12 to U+35; hits, streak and best stay put
