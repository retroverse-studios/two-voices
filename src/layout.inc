; layout.inc: fixed addresses shared by every bank.
;
; The cartridge is 8K (F8, two 4K banks), 16K (F6, four) or 32K (F4,
; eight). config.inc gives HOTBASE and LOGIC_HOT for the size built. The last
; bank holds the program and the music (the "logic bank"). Bank 0 holds the
; screen-drawing code (the "kernels"). Lines of words fill the space left in
; every bank. Every bank starts with the same few small routines at the same
; addresses (common.inc), so the program can switch bank in the middle of a
; routine and carry on with the next instruction in the other bank.

STUBS        = $F000     ; stubs.inc, identical in every bank
CORE         = $F020     ; common.inc: the part that draws a line of words
KERNEL_ENTRY = $F0A0     ; bank 0: the screen kernels start here
RESET_ADDR   = $F0A0     ; logic bank: the program starts here
PIC_ENTRY    = $F0A0     ; picture banks: a picture kernel, Y = which one
PIC_LOGIC    = $F0A3     ; picture banks: a routine for the program, Y = which one

; The picture banks: the sprite library with its kernels, and the
; volume's scenes and the patterns with theirs.
SPRBANK   = 1
SCNBANK   = 2
PKBANK    = 3           ; the chooser: its controls, names and pages

; Screens. The first three show the picture band.
SC_TITLE  = 0
SC_SING   = 1
SC_LISTEN = 2           ; the picture over the whole screen, the song played
SC_PLAY   = 3
SC_RESULT = 4
SC_PICK   = 5           ; the picture chooser
SC_START  = 6           ; a mode's start screen (mode says which)

; The modes (mode): the title's row, and which start screen shows
M_SING    = 0
M_PLAY    = 1
M_LISTEN  = 2

; opts: the settings, kept until the console is switched off.
;   bits 0-1  LEVEL: 0 EASY, 1 NORMAL, 2 HARD
;   bits 2-3  PLAYLIST (LISTEN): 0 ONE, 1 ALL, 2 LOOP ALL, 3 LOOP ONE
;   bits 4-5  STICK (PLAY's catcher): 0 STEP (a push moves it a lane and it
;             stays), 1 HOLD (it follows the stick: left low, centre
;             middle, right high), 2 CATCH (as STEP, and a note in its lane
;             plays by itself as it reaches the line; no fire)
;   bit 6     the left difficulty switch as last read (1 = A)
LV_EASY   = 0
LV_NORMAL = 1
LV_HARD   = 2
PL_ONE    = 0
PL_ALL    = 4
PL_LOOP   = 8
PL_LOOPONE = 12
ST_HOLD   = $10
ST_CATCH  = $20
OPT_START = LV_NORMAL | PL_LOOP     ; STICK starts at STEP
; Fire held this many steps of 16 frames, from a fresh press, goes back:
; PLAY to its start screen, a start screen to the title (about 2 seconds)
HOLD_STEPS = 8

; The start screens' rows (RowKind in rows.inc says which a mode has)
RK_SONG   = 0
RK_PIC    = 1
RK_LEVEL  = 2
RK_STICK  = 3
RK_PLIST  = 4
RK_START  = 5
OPTX      = 50          ; x of the marker beside the chosen row

; Picture kernels (Y for PicCall)
K_SCENE   = 0           ; scene bank: a playfield scene with two sprites
K_PATTERN = 1           ; scene bank: rainbow, circles, flash
K_PAIR    = 0           ; sprite bank: tiles or one big sprite
K_PARADE  = 1           ; sprite bank: the title's parade
K_GRID    = 2           ; sprite bank: one row of the chooser's grid

; Picture routines for the program (Y for PicLogic)
L_PREP    = 0           ; sprite or scene bank: set up this frame's band
L_PARADE  = 1           ; sprite bank: set up the title's parade
L_PICKIN  = 0           ; chooser bank: the chooser's controls
L_PICKGO  = 1           ; chooser bank: open the chooser
L_NAMESET = 2           ; chooser bank: start drawing picSel's name
L_NAMEDRAW = 3          ; chooser bank: draw two more letters of it

; Tiles drift right from TILEX to TILEX+15; a big sprite sits at BIGX
; (four times as wide, 32 pixels: in the middle).
TILEX     = 32
BIGX      = 64

; The picture band, in lines. Its rows are steps of two lines, and in SING
; and LISTEN each step has one or two more lines (the picture is the same,
; taller).
BAND_BIG  = 80          ; title: 40 steps of 2 lines
BAND_SING = 120         ; SING: 40 steps of 3 lines
BAND_LTIT = 168         ; LISTEN with the title under it: 42 steps of 4 lines
BAND_LFUL = 188         ; LISTEN: 47 steps of 4 lines, the whole screen

; The band's kinds (bandT), set each frame for the picture banks
BT_TITLE  = 0
BT_SING   = 1
BT_LTITLE = 2
BT_LFULL  = 3

; LISTEN shows the song's title under the picture at the start, a line at
; a time. lsT counts down once every two frames: LS_LINE a line.
LS_LINE   = 60
PARADE_H  = 32          ; the title's parade: 16 rows of 2 lines

; The chooser's grid: six pictures 16 apart from x GRIDX (players 0 and 1
; at three copies each, 32 apart). A grid row is 4 lines to set up, 16 rows
; of 2 lines, a blank line, then 2 lines with the cursor under the chosen
; picture.
GRIDX     = 36
GRID_H    = 39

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
WARNCOL   = $46          ; the falling notes flash this colour before PLAY stops
