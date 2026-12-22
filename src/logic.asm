; ---------------------------------------------------------------------------
; logic.asm: Two Voices, the program (the last bank of the cartridge).
;
; Two Voices is a series of singalong cartridges. Each volume is built from
; songs/<volume>.txt by tools/songc.py, which writes music.inc (the tunes,
; here) and the words (in the display banks).
;
; Screens: the title (it picks the mode), a start screen for each mode
; (its settings), SING (words and a bouncing ball), LISTEN (the picture over
; the whole screen), PLAY (press fire on the beat), the result of a PLAY
; and the picture chooser.
;
; Frame: 262 lines, NTSC.
;   3 lines vertical sync
;   37 lines vertical blank, timed by the RIOT timer: music, PLAY, the ball,
;      placing the players and the ball
;   192 lines of picture: the kernel, in the display banks (display.asm)
;   30 lines overscan, timed by the RIOT timer: controls, the score
; ---------------------------------------------------------------------------

    processor 6502
    include "hw.inc"
    include "layout.inc"
    include "config.inc"
    include "ram.inc"

; The RIOT timer drops its first count straight after it is set, so a wait
; of N intervals of 64 cycles ends after (N - 1) x 64. These values were
; measured: 262 lines a frame in the studio's checker and in vcsemu.
VBTIME    = 44
OSTIME    = 35

VERSEGAP  = 45          ; frames of silence between verses and after a song
SINGVOL   = 12          ; melody start volume (the bass uses 11)

    seg Code
    include "common.inc"

    org RESET_ADDR

Reset
    sei
    cld
    ldx #0
    txa
    tay
ClearMem
    dex
    txs
    pha
    bne ClearMem        ; clears the TIA and RAM; leaves the stack at $FF
    lda SWCHB           ; the settings start at NORMAL and LOOP ALL, whatever
    and #$40            ; the left difficulty switch says; it acts when it
    ora #OPT_START      ; is moved
    sta opts
    jsr GoTitle

; ===========================================================================
MainLoop
    lda #2
    sta VBLANK
    sta VSYNC
    sta WSYNC
    sta WSYNC
    sta WSYNC
    lda #0
    sta VSYNC
    lda #VBTIME
    sta TIM64T

    inc frame
    bne MLNoHi
    inc frameHi         ; the pictures' slow clock
MLNoHi
    inc now
    lda beat            ; frames since a melody note started
    cmp #$FF
    beq MLBeat
    inc beat
MLBeat
    lda hitFlash
    beq MLNoFlash
    lda screen
    cmp #SC_PLAY
    bne MLNoFlash
    dec hitFlash
MLNoFlash

    ; PLAY: the music starts when the clock reaches 0
    lda screen
    cmp #SC_PLAY
    bne MLMusic
    lda countin
    beq MLMusic
    lda now
    bne MLMusic
    lda #0
    sta countin
    jsr InitMusic
MLMusic
    lda screen
    pha
    jsr Music
    pla                 ; the end of a song may have changed the screen (and
    cmp screen          ; set up the start screen's name): nothing more this
    bne MLPos           ; frame, or vertical blank runs too long
    cmp #SC_PLAY
    bne MLNotPlay
    jsr LeadTick
    jsr Expire
    jmp MLPos
MLNotPlay
    cmp #SC_SING
    bne MLNotSing
    jsr BallTick
    jmp MLPos
MLNotSing
    cmp #SC_LISTEN
    bne MLNotListen
    jsr ListenTick
    jmp MLPos
MLNotListen
    cmp #SC_START
    bne MLPos
    ldx #PKBANK         ; the PICTURE row's name, two letters a frame
    ldy #L_NAMEDRAW
    jsr PicLogic
MLPos
    jsr SetupFrame
    lda screen
    cmp #SC_PLAY
    bne WaitVBlank
    jsr NoteColour      ; last: it leaves the colour in fieldCol (tmp+3)

WaitVBlank
    lda INTIM
    bne WaitVBlank
    sta WSYNC
    lda #0
    sta VBLANK

    jsr CallKernel      ; 192 lines

    lda #2
    sta VBLANK
    lda #OSTIME
    sta TIM64T
    jsr ReadInput
    jsr ScreenInput
    lda screen
    cmp #SC_PLAY
    bne WaitOverscan
    jsr Header
WaitOverscan
    lda INTIM
    bne WaitOverscan
    sta WSYNC
    jmp MainLoop

; ===========================================================================
; SetupFrame: players for text, colours, and the three objects' positions.
; ===========================================================================
SetupFrame
    lda #3              ; three copies, close: the 48-pixel text
    sta NUSIZ0
    sta NUSIZ1
    lda #1
    sta VDELP0
    sta VDELP1
    lda #$21            ; mirrored playfield, ball 4 pixels wide
    sta CTRLPF
    lda #SKYCOL
    sta COLUBK
    lda #0
    sta REFP0
    sta REFP1
    ldx screen
    cpx #SC_PLAY        ; the title, SING and LISTEN start with the picture
    bcs SFText          ; band: set it up, players where it wants
    jsr PicSetup
    ldx #0
    lda picX0
    jsr PosObject
    ldx #1
    lda picX1
    jsr PosObject
    lda #0
    ldx picBank         ; a scene: the missiles and the ball for its snow
    cpx #SCNBANK
    bne SFBall
    ldx #2
    lda snX0
    jsr PosObject
    ldx #3
    lda snX1
    jsr PosObject
    lda snXB
    jmp SFBall
SFText
    ldx #0
    lda #P0X
    jsr PosObject
    ldx #1
    lda #P0X+8
    jsr PosObject
    lda #0
    ldx screen
    cpx #SC_PICK
    bne SFNotPick
    lda pkX             ; the chooser's cursor
SFNotPick
    cpx #SC_START
    bne SFBall
    lda #OPTX           ; the start screen's marker
SFBall
    ldx #4
    jsr PosObject
    sta WSYNC
    sta HMOVE
    rts

; PicSetup: the picture band for this frame. picSel 0 is AUTO: the
; volume's first scene on the title; in SING and in LISTEN, a scene for
; each song in turn. picSel 1 is CYCLE: a new picture every 1024
; frames (about 17 seconds), changed between frames: the scenes, the
; patterns, then CYCSPR sprites, every CYCSTEP-th, as tiles and BIG by
; turns. picItem gets the item, with bit 7 for BIG. The title also sets up
; its parade.
PicSetup
    ldx screen          ; the band's kind, for the picture banks
    lda ScrBand,x
    cpx #SC_LISTEN
    bne PSKind
    ldy lsT             ; LISTEN with the title under the band
    beq PSKind
    lda #BT_LTITLE
PSKind
    sta bandT
    lda screen
    bne PSNotTitle
    ldx #SPRBANK
    ldy #L_PARADE
    jsr PicLogic
    lda screen
PSNotTitle
    lda picSel          ; bit 7 kept: BIG
    cmp #2
    bcs PSItem          ; a picture chosen
    lsr
    bcc PSAuto          ; (carry clear for PSScene)
    lda frameHi         ; CYCLE: step frameHi / 4, mod NCYCLE
    lsr
    lsr
PSCMod
    cmp #NCYCLE
    bcc PSCGot
    sbc #NCYCLE
    bcs PSCMod
PSCGot
    cmp #CYCPICS
    bcc PSScene         ; a scene or a pattern: item step + 2
    sbc #CYCPICS
    tax                 ; the sprite's turn, 0 to CYCSPR-1
    lsr
    lda #0
    ror                 ; odd turns BIG; carry clear
    adc #FIRSTSPR
PSCSpr
    dex
    bmi PSItem
    adc #CYCSTEP
    bcc PSCSpr
PSAuto
    lda screen
    beq PSScene         ; the title: the first scene
    lda song
PSMod
    cmp #NSCENES
    bcc PSScene
    sbc #NSCENES
    bcs PSMod
PSScene
    adc #2              ; (carry clear) scenes are items 2 on
PSItem
    sta picItem
    ldx #SCNBANK
    cmp #FIRSTSPR
    bcc PSBank
    ldx #SPRBANK
PSBank
    ldy #L_PREP
    jmp PicLogic

; PosObject: A = x (0-159), X = object (0 = P0, 1 = P1, 2 = M0, 3 = M1,
; 4 = ball).
; Divide by 15 for the coarse position, the remainder for HMOVE. Cycle
; counts matter: SEC comes before WSYNC and HMP0 is written with a 5-cycle
; store.
PosObject
    sec
    sta WSYNC
PosDivide
    sbc #15
    bcs PosDivide
    eor #7
    asl
    asl
    asl
    asl
    sta.wx HMP0,x
    sta RESP0,x
    rts

; ===========================================================================
; Controls
; ===========================================================================
ReadInput
    lda SWCHA
    eor #$FF
    and #$F0            ; bit 7 right, 6 left, 5 down, 4 up (1 = pressed)
    sta joyNow
    lda joyPrev
    eor #$FF
    and joyNow
    sta tmp+2           ; directions newly pushed
    lda joyNow
    sta joyPrev
    lda SWCHB
    eor #$FF
    and #$03            ; bit 0 Reset, bit 1 Select
    sta tmp+3
    lda INPT4
    eor #$FF
    and #$80            ; bit 7 fire
    ora tmp+3
    sta tmp+3
    lda btnPrev
    eor #$FF
    and tmp+3
    sta newBtn
    lda tmp+3
    sta btnPrev
    ; the left difficulty switch acts when it is moved: to B, EASY; to A,
    ; NORMAL. PLAY's start screen sets LEVEL too; the last change counts.
    lda SWCHB
    eor opts
    and #$40
    beq RINoFlip
    lda opts
    eor #$40
    and #$FC
    sta opts
    and #$40
    beq RINoFlip        ; B: EASY (0)
    inc opts            ; A: NORMAL (1)
RINoFlip
    rts

; ScreenInput: Reset goes to the title from anywhere; Select picks the next
; song (on the title, the next mode); then each screen's own controls. The
; joystick can do what the switches do: right and left play the next or
; the previous song in SING and LISTEN; fire goes back to the start screen
; from SING and LISTEN, fire held for about 2 seconds from PLAY, and from a
; start screen to the title.
ScreenInput
    lda newBtn
    lsr
    bcc SINoReset
    jmp GoTitle
SINoReset
    lsr
    ldx screen
    bcc SINoSelect
    lda SelHi,x         ; Select, by screen
    pha
    lda SelLo,x
    pha
    rts
SINoSelect
    lda SIHi,x          ; each screen's own controls
    pha
    lda SILo,x
    pha
    rts

; Select: the next song, in the same mode
SelSong                 ; SING and LISTEN: it plays
    jsr NextSongIdx
    lda screen
    jmp GoSong
SelPlay                 ; PLAY: from its start
    jsr NextSongIdx
    jmp GoPlay
SelStart                ; the start screen, the chooser, the result
    jsr NextSongIdx
    jmp GoStart

SIPick
    ldx #PKBANK
    ldy #L_PICKIN
    jsr PicLogic
    bne SIPkBack
SIRts
    rts
SIPkBack
    ldx mode            ; a picture chosen: back to the PICTURE row
    lda PicRow,x
    jmp GoStartRow

; The title: left and right choose the mode, fire goes to its start screen.
SITitle
    lda newBtn
    bmi SIStartGo
    lda tmp+2           ; directions newly pushed
    asl
    bcs TitleNext
    asl
    bcc SIRts
    dec mode            ; left
    bpl SIRts
    lda #2
    sta mode
    rts
TitleNext               ; right, or Select
    inc mode
    lda mode
    cmp #3
    bcc SIRts
    lda #0
    sta mode
    rts
SIResult
    lda newBtn
    bpl SIDone
SIStartGo
    jmp GoStart
SISong                  ; SING and LISTEN
    lda newBtn
    bmi SIStartGo
    lda tmp+2
    asl
    bcc SISNoRight
    jsr NextSongIdx
    jmp SISAgain
SISNoRight
    asl
    bcc SIDone
    jsr PrevSongIdx
SISAgain
    lda screen          ; the same screen, the new song
    jmp GoSong
SIPlay
    jsr Stopped         ; too many misses in a row: the song stops
    bcc SIPlayOn
    jmp GoResult
SIPlayOn
    jsr PlayLane
    lda newBtn
    bpl SIPHeld
    lda oneLane         ; a fresh press: the hold count starts at 1
    and #$87
    ora #$08
    sta oneLane
    bmi SIPFire         ; EASY: fire plays, whatever STICK says
    lda opts
    and #ST_CATCH
    bne SIPAuto         ; CATCH: fire does not play
SIPFire
    jmp Judge
SIPHeld
    lda btnPrev
    bpl SIPAuto         ; fire not held
    lda oneLane
    and #$78
    beq SIPAuto         ; not held since a fresh press
    lda frame
    and #15
    bne SIPAuto
    lda oneLane         ; a step every 16 frames
    clc
    adc #$08
    sta oneLane
    and #$78
    cmp #(HOLD_STEPS+1)*8
    bcs SIStartGo
SIPAuto
    ; CATCH (not at EASY): a note in the catcher's lane plays by itself
    ; when it reaches the line, the middle of NORMAL's window
    bit oneLane
    bmi SIDone
    lda opts
    and #ST_CATCH
    beq SIDone
    ldx #3
    jmp JudgeX
SIDone
    rts

; A start screen. Fire counts from a fresh press and acts when it is let
; go: on PICTURE holding a sprite it opens the chooser, on any other row it
; starts the mode. Held about 2 seconds it goes to the title instead. Up
; and down choose a row, left and right change its value.
SIStart
    lda newBtn
    bpl SSNoPress
    lda #1              ; a fresh press
    sta holdS
    rts
SSNoPress
    lda holdS
    beq SSStick         ; no press to count
    lda btnPrev
    bmi SSHeld
    lda #0              ; let go: act
    sta holdS
    jsr RowNow
    cmp #RK_PIC
    bne SSGo
    lda picSel
    and #$7F
    cmp #FIRSTSPR
    bcc SSGo
    jmp GoPick
SSGo
    ldx mode            ; SING, PLAY or LISTEN
    lda MGoHi,x
    pha
    lda MGoLo,x
    pha
    rts
SSHeld
    lda frame           ; a step every 16 frames
    and #15
    bne SSStick
    inc holdS
    lda holdS
    cmp #HOLD_STEPS+1
    bcc SSStick
    jmp GoTitle
SSStick
    lda tmp+2           ; directions newly pushed
    asl
    bcs SSRight
    asl
    bcs SSLeft
    asl
    bcs SSDown
    asl
    bcc SSDone
    lda stRow           ; up
    beq SSDone
    dec stRow
SSDone
    rts
SSDown
    ldx mode
    ldy stRow
    iny
    tya
    cmp NRows,x
    bcs SSDone
    sty stRow
    rts
SSRight
    ldx #1
    bne SSChange
SSLeft
    ldx #$FF
SSChange
    stx tmp             ; 1 or -1
    jsr RowNow
    cmp #RK_PIC
    beq SSPic
    bcc SSSong          ; RK_SONG
    cmp #RK_START
    bcs SSDone
    ; LEVEL, STICK or PLAYLIST: a field of opts, stepped round
    sbc #RK_LEVEL-1     ; (carry clear)
    tay
    lda opts
    and FMask,y         ; the value, in place
    ldx tmp
    bmi SSVDown
    cmp FLast,y
    bcs SSVFirst        ; past the last: round to the first
    adc FStep,y         ; (carry clear)
    bcc SSVSet
SSVFirst
    lda #0
    beq SSVSet
SSVDown
    cmp #0
    bne SSVSub
    lda FLast,y         ; before the first: round to the last
    bne SSVSet
SSVSub
    sec
    sbc FStep,y
SSVSet
    sta tmp+1
    lda FMask,y
    eor #$FF
    and opts
    ora tmp+1
    sta opts
    rts
SSSong                  ; the previous or next song; its preview starts
    lda tmp
    bmi SSPrev
    jsr NextSongIdx
    jmp SSSame
SSPrev
    jsr PrevSongIdx
SSSame
    lda stRow
    jmp GoStartRow
SSPic                   ; AUTO, CYCLE, the scenes, the patterns, the sprites
    lda picSel
    and #$7F
    cmp #FIRSTSPR
    bcc SSPNotSpr
    lda #FIRSTSPR       ; any sprite stands in the sprites' place
SSPNotSpr
    clc
    adc tmp
    bpl SSPNotLow
    lda #FIRSTSPR       ; left from AUTO: the sprites (the first, as tiles)
SSPNotLow
    cmp #FIRSTSPR+1
    bcc SSPSet
    lda #0              ; right from the sprites: AUTO
SSPSet
    sta picSel
    ldx #PKBANK         ; its name
    ldy #L_NAMESET
    jmp PicLogic

; RowNow: A = the kind of the start screen's chosen row (RK_...).
RowNow
    lda stRow
    ldx mode
    clc
    adc Mode4,x
    tax
    lda RowKind,x
    rts

NextSongIdx
    inc song
    lda song
    cmp #NUMSONGS
    bcc NSIDone
    lda #0
    sta song
NSIDone
    rts

PrevSongIdx
    dec song
    bpl PSIDone
    lda #NUMSONGS-1
    sta song
PSIDone
    rts

; ===========================================================================
; Screens
; ===========================================================================

; Title: plays the start of the first song once. The song chosen is kept.
GoTitle
    lda #SC_TITLE
    sta screen
    lda #0
    sta quiet
    sta mute
    ldx SV0             ; song 1's first verse
    jsr InitMusicV
    lda #<INTRO_FRAMES
    sta prevLo
    lda #>INTRO_FRAMES
    sta prevHi
    rts

; A start screen (mode says which), at row A (GoStart: the first, SONG):
; the chosen song's number and title, its first bars played quietly, and
; the PICTURE row's name.
GoStart
    lda #0
GoStartRow
    sta stRow
    lda #SC_START
    sta screen
    lda #0
    sta holdS
    sta mute
    ldx song
    lda SNumB,x
    sta slotB
    lda SNumL,x
    sta slotL
    lda SNumH,x
    sta slotH
    jsr TitleSlots
    jsr InitMusic
    lda #1
    sta quiet
    ldx song
    lda SPrevL,x
    sta prevLo
    lda SPrevH,x
    sta prevHi
    ldx #PKBANK
    ldy #L_NAMESET
    jmp PicLogic

; The picture chooser (bank 3 has its controls).
GoPick
    lda #SC_PICK
    sta screen
    ldx #PKBANK
    ldy #L_PICKGO
    jmp PicLogic

; TitleSlots: slots 1-3 = the song's title lines.
TitleSlots
    ldx song
    lda ST1B,x
    sta slotB+1
    lda ST1L,x
    sta slotL+1
    lda ST1H,x
    sta slotH+1
    lda ST2B,x
    sta slotB+2
    lda ST2L,x
    sta slotL+2
    lda ST2H,x
    sta slotH+2
    lda ST3B,x
    sta slotB+3
    lda ST3L,x
    sta slotL+3
    lda ST3H,x
    sta slotH+3
    rts

; SING: verse by verse, with the words. LISTEN: the same verses, with the
; picture over the screen and the title under it at first.
GoListen
    lda #SC_LISTEN
    bne GoSong
GoSing
    lda #SC_SING
GoSong
    sta screen
    lda #0
    sta verse
    sta quiet
    sta mute
    sta prevLo
    sta prevHi
    ldx song
    lda SV0,x
    sta vIndex
    lda screen
    cmp #SC_LISTEN
    bne GSStart
    jsr TitleSlots      ; slots 1-3: the title's lines
    lda #3*LS_LINE
    sta lsT
GSStart
    jmp StartVerse

; ListenTick: the title under the picture, a line every LS_LINE x 2
; frames; it ends early when the next line is blank.
ListenTick
    lda lsT
    beq LTkDone
    lda frame
    lsr
    bcs LTkDone
    dec lsT
    lda lsT
    ldx #2
    cmp #2*LS_LINE
    beq LTkNext
    inx
    cmp #LS_LINE
    bne LTkDone
LTkNext                 ; slot X is the next line: is it blank?
    lda slotL,x
    cmp #BLANK_L
    bne LTkDone
    lda slotH,x
    cmp #BLANK_H
    bne LTkDone
    lda slotB,x
    cmp #BLANK_B
    bne LTkDone
    lda #0
    sta lsT
LTkDone
    rts

; PLAY: notes start falling LEAD frames before the music.
GoPlay
    lda #SC_PLAY
    sta screen
    lda #0
    ldx #54
GPClear
    sta U,x
    dex
    bpl GPClear
    sta musicOn
    sta mute
    sta quiet
    sta prevLo
    sta prevHi
    sta AUDV0
    sta AUDV1
    sta outv
    sta outv+1
    ldx song            ; the lead reads the first verse's melody
    lda SV0,x
    tax
    lda VMusB,x
    sta mBank
    lda VMelL,x
    sta leadL
    lda VMelH,x
    sta leadH
    ldx song
    lda #1
    sta leadCnt
    sta countin
    lda SLanL,x
    sta lanL
    lda SLanH,x
    sta lanH
    lda SLanB,x
    sta lanB
    lda opts            ; the catcher starts in the middle lane;
    and #3              ; at EASY it stays there
    beq GPEasy
    lda #2
    bne GPThree
GPEasy
    lda #$82
GPThree
    sta oneLane
    lda #256-LEAD-1     ; the first lead step happens at now = -LEAD
    sta now
    rts

; Result of a PLAY: hits, out of, score, best streak.
GoResult
    lda #SC_RESULT
    sta screen
    lda #0
    sta musicOn
    sta mute
    sta AUDV0
    sta AUDV1
    ldx song
    lda ST1B,x
    sta slotB
    lda ST1L,x
    sta slotL
    lda ST1H,x
    sta slotH
    jsr Stopped
    lda #CL_FINISHED
    bcc GRLine
    lda #CL_STOPPED
GRLine
    sta resLine
    lda hits
    ldx #wideBuf
    jsr Wide6
    ldx song
    lda STotal,x
    ldx #wideBuf+6
    jsr Wide6
    jsr Percent
    ldx #wideBuf+12
    jsr Wide6
    lda WideLoTab+11    ; "%"
    sta wideBuf+16
    lda best
    ldx #wideBuf+18
    jmp Wide6

; ===========================================================================
; Music engine (as version 1): two streams of (frames, tone) pairs, 0 ends.
; ===========================================================================

; InitMusic: start the chosen song's first verse from its first note.
InitMusic
    ldx song
    lda SV0,x
    tax
; InitMusicV: start the tune of verse X (an index into the verse tables).
; Each verse names its tune: the bank it is in and its two streams.
InitMusicV
    lda VMusB,x
    sta mBank
    lda VMelL,x
    sta ptrLo
    lda VMelH,x
    sta ptrHi
    lda VBasL,x
    sta ptrLo+1
    lda VBasH,x
    sta ptrHi+1
    lda #1
    sta cnt
    sta cnt+1
    sta musicOn
    lda #0
    sta gap
    sta vol
    sta vol+1
    sta AUDV0
    sta AUDV1
    rts

Music
    lda musicOn
    bne MusicGo
MusicSilent
    lda #0
    sta AUDV0
    sta AUDV1
    sta outv
    sta outv+1
    rts
MusicGo
    lda prevLo          ; a preview stops after a set number of frames
    ora prevHi
    beq MusicNoLimit
    lda prevLo
    bne MusicDecLo
    dec prevHi
MusicDecLo
    dec prevLo
    lda prevLo
    ora prevHi
    bne MusicNoLimit
    lda #0
    sta musicOn
    beq MusicSilent
MusicNoLimit
    lda gap
    beq MusicPlay
    dec gap
    bne MusicSilent
    jmp StreamEnded
MusicPlay
    ldx #0
    jsr UpdateChannel
    ldx #1
    ; fall through

UpdateChannel           ; X = channel
    dec cnt,x
    bne UCSustain
    lda ptrLo,x
    sta tmp
    lda ptrHi,x
    sta tmp+1
    ldy #0
    jsr FetchMusic
    bne UCNote
    lda #1              ; end of the stream: hold silence
    sta cnt,x
    lda #0
    sta vol,x
    cpx #0
    bne UCWrite
    lda #VERSEGAP
    sta gap
    jmp UCWrite
UCNote
    sta cnt,x
    iny
    jsr FetchMusic
    sta tone,x
    clc
    lda ptrLo,x
    adc #2
    sta ptrLo,x
    bcc UCNoCarry
    inc ptrHi,x
UCNoCarry
    ldy tone,x
    beq UCRest
    lda ToneC,y
    sta AUDC0,x
    lda ToneF,y
    sta AUDF0,x
    lda StartVol,x
    sta vol,x
    cpx #0
    bne UCWrite
    jsr NoteOn          ; a melody note starts
    ldx #0
    jmp UCWrite
UCRest
    lda #0
    sta vol,x
    jmp UCWrite
UCSustain
    lda frame
    and #3
    bne UCWrite
    lda vol,x
    cmp FloorVol,x
    beq UCWrite
    bcc UCWrite
    dec vol,x
UCWrite
    lda vol,x
    ldy cnt,x
    cpy #3
    bcs UCQuiet
    lda #0              ; the last 2 frames of a note are silent
UCQuiet
    ldy quiet
    beq UCMute
    lsr
UCMute
    cpx #0
    bne UCOut
    ldy mute
    beq UCOut
    lda #0
UCOut
    sta AUDV0,x
    sta outv,x
    rts

; StreamEnded: the pause after the last note is over.
StreamEnded
    lda screen
    cmp #SC_SING
    beq SEVerse
    cmp #SC_LISTEN
    bne SENotSing
SEVerse
    inc verse
    inc vIndex
    ldx song
    lda verse
    cmp SVerses,x
    bcs SESongDone
    jmp StartVerse
SESongDone
    lda screen
    cmp #SC_LISTEN
    bne SEStart         ; SING: the start screen, the next song chosen
    lda opts            ; LISTEN: what PLAYLIST says
    and #PL_LOOPONE
    cmp #PL_LOOPONE
    beq SEAgain         ; LOOP ONE: the same song again
    cmp #PL_LOOP
    beq SELoop          ; LOOP ALL: the next song, round
    cmp #PL_ALL
    bne SEStart         ; ONE: back
    ldx song            ; ALL: on to the next song, but not past the last
    inx
    cpx #NUMSONGS
    bcs SEStart
SELoop
    jsr NextSongIdx
SEAgain
    jmp GoListen
SEStart
    jsr NextSongIdx
    jmp GoStart
SENotSing
    cmp #SC_PLAY
    bne SEStop
    jmp GoResult
SEStop
    lda #0
    sta musicOn
    rts

; NoteOn: a melody note has just started. tmp points at its event; cnt is
; its length.
NoteOn
    lda #0
    sta beat
    lda screen
    cmp #SC_SING
    beq LyricNoteOn
    cmp #SC_PLAY
    bne NODone
    lda now             ; PLAY: silent unless this note was hit early
    lsr
    lsr
    and #31
    sta curSlot
    tax
    lda rows,x
    beq NOHit
    lda #1
NOHit
    sta mute
NODone
    rts

; ===========================================================================
; SING: the words and the ball
;
; The words stream has one byte for each melody note:
;   bits 0-5  x of the syllable's centre on its line (0-47)
;   bit 6     this note holds the syllable before (the ball bounces in place)
;   bit 7     this note starts a new line of words
;   $FF       end of the verse
; ===========================================================================

LyricNoteOn
    ; frames until the next note: this note, plus a rest after it
    lda cnt
    sta toNext
    ldy #2
    jsr FetchMusic      ; next event's length; 0 = this was the last note
    beq LNTime
    iny
    jsr FetchMusic      ; next event's tone
    bne LNTime
    dey
    jsr FetchMusic      ; a rest: add its length
    clc
    adc toNext
    bcc LNSum
    lda #255
LNSum
    sta toNext
LNTime
    lda toNext
    cmp #16
    bcc LNFlight
    lda #16
LNFlight
    sta flightLen

    jsr FetchLyric
    cmp #$FF
    beq LNNoNext
    sta tmp+3
    bpl LNSameLine
    inc lineK           ; a new line: the slot just finished shows the one after
    jsr LoadNextLine
LNSameLine
    lda tmp+3
    and #$3F
    sta ballFrom
    lda lineK
    and #1
    sta ballBand
    jsr PeekLyric       ; where the ball goes next
    cmp #$FF
    beq LNNoNext
    sta tmp+3
    and #$3F
    sta ballTo
    lda #0
    sta hopSmall
    bit tmp+3
    bvc LNNotHeld
    inc hopSmall
LNNotHeld
    lda ballBand
    bit tmp+3
    bpl LNBand
    eor #1
LNBand
    sta toBand
    rts
LNNoNext
    lda #0
    sta flightLen
    sta toNext
    rts

; StartVerse: words and music from the top of verse vIndex.
StartVerse
    ldx vIndex
    lda VLyrL,x
    sta lyrL
    lda VLyrH,x
    sta lyrH
    lda VLyrB,x
    sta lyrB
    lda VLinL,x
    sta linL
    lda VLinH,x
    sta linH
    lda VLinB,x
    sta linB
    lda #0
    sta lineK
    sta flightLen
    sta toNext
    sta hopSmall
    sta ballBand
    sta toBand
    lda screen          ; LISTEN keeps the title in slots 1-3
    cmp #SC_LISTEN
    beq SVNoWords
    lda #0
    jsr LoadLineInto
    lda #1
    jsr LoadLineInto
SVNoWords
    jsr PeekLyric
    and #$3F
    sta ballFrom
    sta ballTo
    ldx vIndex
    jmp InitMusicV

; LoadNextLine: the slot not being sung gets the next line in the list.
LoadNextLine
    lda lineK
    clc
    adc #1
    and #1
    ; fall through
; LoadLineInto: slot A = the next entry of the line list. Each entry is
; two bytes: bank x 16 + the low four bits of the page, then the low byte
; of the address. Pictures are always in $F000-$FFFF, so the page's top four
; bits are F. $FF ends the list.
LoadLineInto
    sta tmp+2
    lda linL
    sta fptr
    lda linH
    sta fptr+1
    ldx linB
    ldy #0
    jsr FetchByte
    ldx tmp+2
    cmp #$FF
    bne LLIGot
    lda #BLANK_B        ; past the last line: a blank line
    sta slotB,x
    lda #BLANK_L
    sta slotL,x
    lda #BLANK_H
    sta slotH,x
    rts
LLIGot
    pha
    ora #$F0
    sta slotH,x
    pla
    lsr
    lsr
    lsr
    lsr
    sta slotB,x
    ldx linB
    iny
    jsr FetchByte
    ldx tmp+2
    sta slotL,x
    lda linL
    clc
    adc #2
    sta linL
    bcc LLIDone
    inc linH
LLIDone
    rts

; FetchLyric: A = the next byte of the words stream; moves on one.
FetchLyric
    jsr PeekLyric
    inc lyrL
    bne FLDone
    inc lyrH
FLDone
    rts

; PeekLyric: A = the next byte of the words stream.
PeekLyric
    lda lyrL
    sta fptr
    lda lyrH
    sta fptr+1
    ldx lyrB
    ldy #0
    jmp FetchByte

; BallTick: where the ball is this frame. It sits on a syllable, then in
; the last frames before the next syllable (up to 16) it hops there along
; an arc, landing as that syllable's note starts.
BallTick
    lda flightLen
    beq BTSit
    lda toNext
    cmp flightLen
    bcs BTSit           ; not time to hop yet, or the note has just started
BTFly
    lda flightLen       ; progress = (flightLen - toNext) * 16 / flightLen
    sec
    sbc toNext
    asl
    asl
    asl
    asl
    ldx #0
BTDiv
    cmp flightLen
    bcc BTDivDone
    sbc flightLen
    inx
    bne BTDiv
BTDivDone
    stx tmp             ; 0-15
    lda Arc,x
    ldy hopSmall
    beq BTHeight
    lsr
    lsr
BTHeight
    sta tmp+1
    lda ballTo
    sec
    sbc ballFrom
    bcc BTLeft
    jsr MulFrac
    clc
    adc ballFrom
    jmp BTSetX
BTLeft
    lda ballFrom
    sec
    sbc ballTo
    jsr MulFrac
    sta tmp+2
    lda ballFrom
    sec
    sbc tmp+2
BTSetX
    sta tmp+2
    lda toBand
    sta ballSlot
    jmp BTOut
BTSit
    lda ballFrom
    sta tmp+2
    lda #0
    sta tmp+1
    lda ballBand
    sta ballSlot
BTOut
    lda #BANDH-BALLH
    sec
    sbc tmp+1
    sta ballLine
    lda tmp+2
    clc
    adc #BALLX0
    sta ballPos
    lda toNext
    beq BTDone
    dec toNext
BTDone
    rts

; MulFrac: A = (A * tmp) / 16, for A up to 47 and tmp up to 15.
MulFrac
    sta tmp+3
    lda #0
    sta fptr            ; product, 16 bits (fptr is free here)
    sta fptr+1
    ldx tmp
    beq MFShift
MFAdd
    lda fptr
    clc
    adc tmp+3
    sta fptr
    bcc MFNoCarry
    inc fptr+1
MFNoCarry
    dex
    bne MFAdd
MFShift
    lda fptr+1
    asl
    asl
    asl
    asl
    sta tmp+3
    lda fptr
    lsr
    lsr
    lsr
    lsr
    ora tmp+3
    rts

; ===========================================================================
; PLAY
;
; rows[s] holds the lane bit (1 low, 2 middle, 4 high) of the note due in
; the 4-frame slot s (mod 32) of the clock "now". A second reader of the
; melody (the lead) runs LEAD frames ahead and fills rows; the kernel draws
; rows as falling blocks; fire clears a block; a slot left full 10 frames
; after it was due counts as a miss.
; ===========================================================================

LeadTick
    lda leadDone
    bne LTDone
    dec leadCnt
    bne LTDone
    lda leadL
    sta tmp
    lda leadH
    sta tmp+1
    ldy #0
    jsr FetchMusic
    bne LTEvent
    inc leadDone
LTDone
    rts
LTEvent
    sta leadCnt
    iny
    jsr FetchMusic      ; tone, 0 = rest
    sta tmp
    lda leadL
    clc
    adc #2
    sta leadL
    bcc LTNoCarry
    inc leadH
LTNoCarry
    lda tmp
    beq LTDone
    jsr NextLane
    bit oneLane
    bpl LTLane
    lda #2              ; beginner: everything in the middle lane
LTLane
    sta tmp
    lda now
    clc
    adc #LEAD
    lsr
    lsr
    and #31
    tax
    lda rows,x
    ora tmp
    sta rows,x
    rts

; NextLane: A = the next note's lane bit (1, 2 or 4).
NextLane
    lda laneLeft
    bne NLHave
    lda lanL
    sta fptr
    lda lanH
    sta fptr+1
    ldx lanB
    ldy #0
    jsr FetchByte
    sta laneByte
    inc lanL
    bne NLNoCarry
    inc lanH
NLNoCarry
    lda #4
    sta laneLeft
NLHave
    dec laneLeft
    lda laneByte
    and #3
    tax
    lsr laneByte
    lsr laneByte
    lda LaneBit,x
    rts

; Expire: a note not hit 10 frames after its slot began is a miss.
Expire
    lda now
    sec
    sbc #10
    lsr
    lsr
    and #31
    tax
    lda rows,x
    beq EXDone
    lda #0
    sta rows,x
    sta streak
    inc missRun
EXDone
    rts

; Judge: fire was pressed. Look for a note in the joystick's lane in the
; four slots from 6 frames ago onwards; at HARD, three from 4 frames ago.
; JudgeX with X = 3 (CATCH): only the slot from 2 frames ago.
Judge
    lda opts
    and #3
    tax
JudgeX
    lda #7              ; beginner: any note
    bit oneLane
    bmi JMask
    lda oneLane         ; the catcher's lane
    and #7
JMask
    sta tmp
    lda now
    sec
    sbc JEarly,x
    lsr
    lsr
    sta tmp+1
    ldy JSlots,x
JLoop
    lda tmp+1
    and #31
    tax
    lda rows,x
    and tmp
    bne JHit
    inc tmp+1
    dey
    bne JLoop
    rts
JHit
    lda #0
    sta rows,x
    sta missRun
    cpx curSlot
    bne JNotNow
    sta mute            ; the note already sounding is heard from now
JNotNow
    inc hits
    inc streak
    lda streak
    cmp best
    bcc JFlash
    sta best
JFlash
    lda #8
    sta hitFlash
    rts

; PlayLane: the catcher's lane, each frame of PLAY (not at EASY). HOLD:
; where the stick points. STEP: each new push left or right moves it one
; lane, round from low to high and high to low; it stays when let go.
PlayLane
    lda oneLane
    bmi PLDone
    lda opts
    and #ST_HOLD
    beq PLStep
    lda joyNow          ; HOLD
    ldx #2
    asl
    bcc PLHNotRight
    ldx #4
    bne PLHSet
PLHNotRight
    asl
    bcc PLHSet
    ldx #1
PLHSet
    txa
    bne PLSet
PLStep
    lda tmp+2           ; newly pushed: bit 7 right, bit 6 left
    asl
    bcc PLNotRight
    lda oneLane         ; up a lane: 1, 2, 4, then 1
    and #7
    asl
    cmp #8
    bcc PLSet
    lda #1
    bne PLSet
PLNotRight
    asl
    bcc PLDone
    lda oneLane         ; down a lane: 4, 2, 1, then 4
    and #7
    lsr
    bne PLSet
    lda #4
PLSet
    sta tmp
    lda oneLane
    and #$F8
    ora tmp
    sta oneLane
PLDone
    rts

; Stopped: carry set if the notes missed in a row have reached the
; level's limit (never at EASY).
Stopped
    lda opts
    and #3
    beq StNo
    tax
    lda missRun
    cmp StopAt,x
    rts
StNo
    clc
    rts

; NoteColour: the falling notes' colour, by the streak (a step every 10
; notes); flashing from WarnAt misses in a row, before PLAY stops.
NoteColour
    lda opts
    and #3
    beq NCStreak
    tax
    lda missRun
    cmp WarnAt,x
    bcc NCStreak
    lda frame
    and #8
    beq NCStreak
    lda #WARNCOL
    bne NCSet
NCStreak
    ldx #0
    lda streak
NCTen
    cmp #10
    bcc NCGot
    sbc #10
    inx
    cpx #4
    bcc NCTen
NCGot
    lda StreakCol,x
NCSet
    sta fieldCol
    rts

; Header: the score line at the top of PLAY: hits, then the streak.
Header
    lda hits
    ldx #hdrBuf
    jsr Num3
    lda streak
    ldx #hdrBuf+3
    jmp Num3

; Wide6: six big-digit cells at zero page X: blank, the number A in three
; cells, blank, blank.
Wide6
    pha
    lda WideLoTab+10
    sta $00,x
    sta $04,x
    sta $05,x
    pla
    inx
    jsr Num3
    rts

; Num3: the number A (0-255) in three cells at zero page X, right-aligned,
; leading zeros blank.
Num3
    ldy #0
N3Hund
    cmp #100
    bcc N3Tens
    sbc #100
    iny
    bne N3Hund
N3Tens
    sty tmp
    ldy #0
N3TenL
    cmp #10
    bcc N3Units
    sbc #10
    iny
    bne N3TenL
N3Units
    sty tmp+1
    tay
    lda WideLoTab,y
    sta $02,x
    ldy tmp
    bne N3HundDigit
    lda WideLoTab+10
    sta $00,x
    ldy tmp+1
    bne N3TensDigit
    sta $01,x
    rts
N3HundDigit
    lda WideLoTab,y
    sta $00,x
    ldy tmp+1
N3TensDigit
    lda WideLoTab,y
    sta $01,x
    rts

; Percent: A = hits * 100 / the song's notes.
Percent
    lda hits
    sta tmp             ; tmp/tmp+1 = hits * 100
    lda #0
    sta tmp+1
    ldx #2              ; x 4
PcShift4
    asl tmp
    rol tmp+1
    dex
    bne PcShift4
    lda tmp
    sta fptr            ; fptr = hits x 4
    lda tmp+1
    sta fptr+1
    ldx #3              ; x 32
PcShift32
    asl tmp
    rol tmp+1
    dex
    bne PcShift32
    lda tmp             ; hits x 36
    clc
    adc fptr
    sta fptr
    lda tmp+1
    adc fptr+1
    sta fptr+1
    asl tmp             ; x 64
    rol tmp+1
    lda tmp             ; hits x 100
    clc
    adc fptr
    sta tmp
    lda tmp+1
    adc fptr+1
    sta tmp+1
    ldx song            ; divide by the song's notes
    lda STotal,x
    sta tmp+2
    lda #0
    sta tmp+3           ; remainder
    ldx #16
PcDiv
    asl tmp
    rol tmp+1
    rol tmp+3
    lda tmp+3
    bcs PcSub
    cmp tmp+2
    bcc PcNext
PcSub
    sbc tmp+2
    sta tmp+3
    inc tmp
PcNext
    dex
    bne PcDiv
    lda tmp
    rts

; ===========================================================================
; Data
; ===========================================================================
StartVol    .byte SINGVOL, 11   ; melody, bass
FloorVol    .byte 7, 8

; The ball's hop: height in lines at each sixteenth of the way
Arc         .byte 0, 2, 4, 5, 7, 8, 9, 9, 10, 9, 9, 8, 7, 5, 4, 2

LaneBit     .byte 1, 2, 4, 2

; By LEVEL (EASY, NORMAL, HARD): the hit window, misses in a row that stop
; the song and that start the warning (EASY never stops)
JEarly      .byte 6, 6, 4, 2
JSlots      .byte 4, 4, 3, 1
StopAt      .byte 0, 10, 5
WarnAt      .byte 0, 7, 2

; The falling notes' colours as the streak grows: white, yellow, orange,
; red, purple
StreakCol   .byte $0E, $1E, $2C, $44, $58

; The band's kind for each screen with one (title, SING, LISTEN)
ScrBand     .byte BT_TITLE, BT_SING, BT_LFULL

; Each screen's controls and Select (SC_ order); each mode's start (M_
; order) and its PICTURE row (PLAY has none)
SILo        .byte <(SITitle-1), <(SISong-1), <(SISong-1), <(SIPlay-1)
            .byte <(SIResult-1), <(SIPick-1), <(SIStart-1)
SIHi        .byte >(SITitle-1), >(SISong-1), >(SISong-1), >(SIPlay-1)
            .byte >(SIResult-1), >(SIPick-1), >(SIStart-1)
SelLo       .byte <(TitleNext-1), <(SelSong-1), <(SelSong-1), <(SelPlay-1)
            .byte <(SelStart-1), <(SelStart-1), <(SelStart-1)
SelHi       .byte >(TitleNext-1), >(SelSong-1), >(SelSong-1), >(SelPlay-1)
            .byte >(SelStart-1), >(SelStart-1), >(SelStart-1)
MGoLo       .byte <(GoSing-1), <(GoPlay-1), <(GoListen-1)
MGoHi       .byte >(GoSing-1), >(GoPlay-1), >(GoListen-1)
PicRow      .byte 1, 0, 2
Mode4       .byte 0, 4, 8
; The start screen's settings (LEVEL, STICK, PLAYLIST): where each sits in
; opts, its step and its last value
FMask       .byte 3, $30, $0C
FStep       .byte 1, $10, 4
FLast       .byte 2, $20, $0C
    include "rows.inc"

    include "music.inc"

LOGIC_END
