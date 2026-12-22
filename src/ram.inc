; ram.inc: the 128 bytes of RAM, shared by every bank.
;
; The 2600 has 128 bytes, and the stack lives at the top of them. The
; screens never run at once, so SING, LISTEN, PLAY, the result, the start
; screens and the chooser share one area ("the union" at U).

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
quiet     ds 1         ; 1 = half volume (the start screens' preview)
prevLo    ds 1         ; frames left of a preview; 0 = play to the end
prevHi    ds 1
mute      ds 1         ; PLAY: 1 = the melody's current note was not hit
mBank     ds 1         ; the bank holding the tune now playing
fetchX    ds 1         ; FetchMusic keeps X here

; ---- control ----
frame     ds 1
now       ds 1         ; PLAY's clock: 0 when the music starts
screen    ds 1         ; SC_TITLE ... SC_START
song      ds 1         ; chosen song, 0-based
mode      ds 1         ; SING, PLAY or LISTEN (M_...): the title's row, the start screen
opts      ds 1         ; LEVEL, PLAYLIST, STICK and the difficulty switch (layout.inc)
verse     ds 1         ; verse being sung, 0-based
vIndex    ds 1         ; the same verse in the volume's verse tables
joyPrev   ds 1         ; joystick bits last frame (1 = pressed)
btnPrev   ds 1         ; fire, Reset, Select last frame
joyNow    ds 1         ; joystick bits this frame
newBtn    ds 1         ; buttons newly pressed this frame
picSel    ds 1         ; the chosen picture: an item of the chooser (0 = AUTO);
                       ; bit 7 = a sprite shown BIG rather than as tiles
beat      ds 1         ; frames since a melody note started (stops at 255)
frameHi   ds 1         ; counts each time frame wraps (every 256 frames)
tmp       ds 4         ; scratch
fptr      ds 2         ; pointer for FetchByte

; ---- kernel ----
gptr      ds 12        ; six pointers to the six 8-pixel columns of a text line
lc        ds 1         ; text: line counter
ktmp      ds 3         ; kernel scratch

; ---- the union ----
U         ds 55

; Text slots: which line of words each place on screen shows
; (bank, low byte, high byte of its picture). SING, the start screens and
; the result.
slotB     = U          ; 4 slots
slotL     = U+4
slotH     = U+8

; LISTEN uses SING's bytes (it plays every verse) and these: slots 1-3
; hold the title's lines, and
lsT       = U+52       ; the title's time left under the picture, in 2 frames

; The start screens: the row chosen, and fire's hold count (steps of 16
; frames since a fresh press, 0 = none). The PICTURE row's name is drawn
; into nameBuf (below) by the chooser bank's code, and shown as text slot
; 12: its bank is stRow (0-3, any bank will do: the name is in RAM), its
; address stNmL and stNmH.
stRow     = U+12
holdS     = U+13
stPl      = U+14       ; the kernel's copy of PLAYLIST's value line (CL_...)
stNmL     = U+16       ; (slotL + 12)
stNmH     = U+20       ; (slotH + 12)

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
oneLane   = U+42       ; bit 7: EASY, everything in the middle lane
                       ; bits 0-2: the catcher's lane (1 low, 2 middle, 4 high)
                       ; bits 3-6: fire held, in steps of 16 frames since a
                       ; fresh press (0 = not since one)
countin   = U+43       ; 1 = notes are falling but the music has not started
hitFlash  = U+44       ; frames left of the catcher's flash
hits      = U+45
streak    = U+46
best      = U+47
hdrBuf    = U+48       ; 6 wide-font codes: the score line at the top (48-53)
missRun   = U+54       ; notes missed in a row
fieldCol  = tmp+3      ; the falling notes' colour this frame (set at the end of
                       ; vertical blank, read by the kernel)

; RESULT: four lines of big digits (24 codes), after PLAY's rows are done
wideBuf   = U+12       ; U+12 to U+35; hits, streak and best stay put
resLine   = U+36       ; FINISHED or STOPPED (a fixed line, CL_...)

; ---- pictures ----
; The picture kernels' working bytes. Block A (PKA) is tmp to ktmp+2, 22
; bytes the program and the text kernel use at other times: the picture band
; is drawn first, before any text, and set up last in vertical blank. Block
; B (PKB) is U+29 to U+54, which the title, SING and LISTEN leave free
; (LISTEN keeps its title clock, lsT, in PKB+23).
PKA       = tmp
PKB       = U+29

; the scene kernel (scene bank)
sp0       = PKA        ; pointers to the scene's PF0, PF1 and PF2 columns
sp1       = PKA+2
sp2       = PKA+4
scp       = PKA+6      ; pointer to its colour column (also the patterns')
g0p       = PKA+8      ; the two sprites' pictures
g1p       = PKA+10
o0        = PKA+12     ; sprite 0: row offset, mask and height
o1        = PKA+13
m0        = PKA+14
m1        = PKA+15
h0        = PKA+16
h1        = PKA+17
stp       = PKA+18     ; steps left in the band
idle      = PKA+19     ; lines a step has after its first two (0-2)
npf0      = PKA+20     ; the next step's playfield, colour and sprites
npf1      = PKA+21
npf2      = PKB
ncol      = PKB+1
nxt0      = PKB+2
nxt1      = PKB+3
; the pattern kernel (scene bank) also uses scp, stp, idle, rmp, npf0-2, ncol
prof      = PKA+8      ; pointer to the circle's widths, one a step
phase     = PKA+10     ; added to the step to read the colours
tint      = PKA+11     ; ORed into every colour
; the pair kernel (sprite bank)
pa        = PKA        ; player 0's picture, player 1's, and their colours
pb        = PKA+2
ca        = PKA+4
cb        = PKA+6
pk        = PKA+8      ; the next row to read, counting down (0-15)
pg0       = PKA+9      ; the next row's pictures and colours
pg1       = PKA+10
pc0       = PKA+11
pc1       = PKA+12
prep      = PKA+13     ; lines a row
plines    = PKA+14     ; lines of rows
prc       = PKA+15     ; lines left in this row
ppre      = PKA+16     ; blank lines before the rows and after them
ppost     = PKA+17
; set up in vertical blank for every band
bandBk    = PKB+4      ; background colour behind the band
bandC0    = PKB+5      ; sprite colours, for the scene kernel
bandC1    = PKB+6
bandN0    = PKB+7      ; NUSIZ0 and NUSIZ1
bandN1    = PKB+8
picX0     = PKB+9      ; where players 0 and 1 go for the band
picX1     = PKB+10
picBank   = PKB+11     ; which bank and kernel draw the band
picKern   = PKB+12
; scratch for the set-up routines in the picture banks
ScIdx     = PKB+13     ; scene bank
Steps     = PKB+14
PropWho   = PKB+15
ScAdj     = PKB+16     ; scene bank: added to the props' row offsets
pscr      = PKB+15     ; sprite bank (2 bytes)
spt       = PKB+17     ; sprite bank: a slot's address (2 bytes)
sfa       = PKB+19     ; sprite bank: frame A's address (2 bytes)
; the snow (scene bank): set up last in ScnPrep, read in vertical blank
; and by the scene kernel
snF0      = PKB+13     ; missile 0's flakes: steps where stp AND 7 is this
snF1      = PKB+14     ; missile 1's
snF2      = PKB+15     ; the ball's flake: the step it is on
snC0      = PKB+16     ; player 0's colour on steps without its prop
snX0      = PKB+17     ; x of missile 0, missile 1 and the ball
snX1      = PKB+18
snXB      = PKB+19
spSave    = PKB+20     ; the stack pointer, kept while the scene kernel uses it
rmp       = PKB+21     ; the band's map of steps to picture rows (scenes) or
                       ; to distance from the middle (patterns); 2 bytes
bandT     = PKB+24     ; the band's kind (BT_...), set before the set-up
picItem   = fetchX     ; the item the picture routines set up (fetchX is
                       ; free outside FetchMusic)

; the title's parade (the title uses no other union bytes): the pair
; kernel's first 15 bytes, copied to PKA just before the parade is drawn
parade    = U
parN0     = U+15
parN1     = U+16
parX0     = U+17
parX1     = U+18
parSub    = U+19       ; eighths of a pixel

; the chooser (SC_PICK). Text slot 0 shows the name (drawn into nameBuf,
; in RAM), slot 1 the page's name; the chooser's bytes fill the gaps. The
; start screens use nameBuf, nmI, nmX and nmP too, for the PICTURE row.
pkHead    = U+1        ; the page's name (a fixed line, CL_...)
pkCur     = U+2        ; item under the cursor
pkPage    = U+3        ; page shown
pkCell    = U+6        ; the cursor's place on the page (0-17)
pkRow     = U+7        ; 0: in the grid, 1: on the TILE / BIG line
pkOpt     = U+10       ; 0 = TILE, 1 = BIG
pkGR      = U+11       ; the grid row being drawn
pkCRow    = U+12       ; the grid row with the cursor
pkBase    = U+13       ; the page x 18: where its pictures are in PageLo/Hi
pkCount   = U+14       ; items on the page
pkX       = U+15       ; the cursor's x
pkOptL    = U+16       ; the TILE / BIG line to show (a fixed line, CL_...)
nameBuf   = U+21       ; 30 bytes: the name, as a line of text (to U+50)
nmI       = U+51       ; the name's next letter ($FF: all drawn)
nmX       = U+52       ; where it goes, in pixels from the left
nmP       = U+53       ; the name's letters (2 bytes)
