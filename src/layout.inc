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

; Screens. The first four show the picture band.
SC_TITLE  = 0
SC_MENU   = 1
SC_SING   = 2
SC_LISTEN = 3           ; the picture over the whole screen, the song played
SC_PLAY   = 4
SC_RESULT = 5
SC_PICK   = 6           ; the picture chooser
SC_OPTS   = 7           ; the options

; The menu's modes (mode)
M_SING    = 0
M_PLAY    = 1
M_LISTEN  = 2
M_OPTS    = 3

; opts: the settings, kept until the console is switched off.
;   bits 0-1  LEVEL: 0 EASY, 1 NORMAL, 2 HARD
;   bits 2-3  AFTER (what LISTEN does when a song ends): 0 STOP, 1 NEXT, 2 LOOP
;   bit 5     STICK is CATCH: the catcher moves as in STEP, and a note in
;             its lane plays by itself as it reaches the line (no fire)
;   bit 6     the left difficulty switch as last read (1 = A)
;   bit 7     STICK (PLAY's catcher): 0 STEP (a push moves it a lane and it
;             stays), 1 HOLD (it follows the stick: left low, centre middle,
;             right high). Bits 5 and 7 are never both set.
LV_EASY   = 0
LV_NORMAL = 1
LV_HARD   = 2
AF_STOP   = 0
AF_NEXT   = 4
AF_LOOP   = 8
ST_HOLD   = $80
ST_CATCH  = $20
OPT_START = LV_NORMAL | AF_LOOP     ; STICK starts at STEP
; PLAY: fire held this many steps of 16 frames, from a fresh press, goes
; back to the menu (about 2 seconds; the joystick's Reset)
HOLD_STEPS = 8

; The options screen's lines (optRow)
OR_LEVEL  = 0
OR_PIC    = 1
OR_AFTER  = 2
OR_STICK  = 3
OR_BACK   = 4
OPTX      = 50          ; x of the marker beside the chosen line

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

; Tiles drift right from TILEX to TILEX+15; a big sprite sits at BIGX
; (four times as wide, 32 pixels: in the middle).
TILEX     = 32
BIGX      = 64

; The picture band, in lines. Its rows are steps of two lines, and in SING
; and LISTEN each step has one or two more lines (the picture is the same,
; taller).
BAND_BIG  = 80          ; title: 40 steps of 2 lines
BAND_MENU = 40          ; menu: 20 steps of 2 lines
BAND_SING = 120         ; SING: 40 steps of 3 lines
BAND_LTIT = 168         ; LISTEN with the title under it: 42 steps of 4 lines
BAND_LFUL = 188         ; LISTEN: 47 steps of 4 lines, the whole screen

; The band's kinds (bandT), set each frame for the picture banks
BT_TITLE  = 0
BT_MENU   = 1
BT_SING   = 2
BT_LTITLE = 3
BT_LFULL  = 4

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
