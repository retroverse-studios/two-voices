# Two Voices, specification

Two Voices is a series of singalong cartridges for the Atari 2600: songs everyone knows, played on the console's two sound channels, with the words on screen and a bouncing ball to follow. Each cartridge is a volume, built from the same engine and its own song file. The first is *Two Voices: Christmas*.

Part A is the design for version 2, the singalong series, agreed on 20 December 2026. Part B is version 1, the 4K carol player, as built; its music engine, song format and tuning search carry over into version 2 unless Part A says otherwise. When version 2 is built, this document is rewritten as built.

---

# Part A: version 2, the singalong series (design)

## A1. Decisions

| Decision | Choice |
| --- | --- |
| Series | One engine, one song file per volume (`songs/<volume>.txt`), one ROM per volume (`build/two-voices-<volume>.bin`) |
| First volume | Christmas: the six carols of version 1, plus *Deck the Den*, new words to Deck the Halls from Third Voice |
| Second volume | Sea Shanties, to prove the series (see A9) |
| Cartridge | 8K, F8 bank switching. 16K F6 if a volume needs it. No ARM chip, no extra RAM |
| TV | NTSC, exactly 262 lines a frame, checked by an independent emulator as well as the project's own |
| Songs | Public domain only: words and tune. Our own words (Deck the Den) are CC BY-NC-SA 4.0 |
| Modes | SING (words and bouncing ball) and PLAY (press on the beat, like Guitar Hero) |
| Words | Two lines of up to 12 characters each, in a narrow font |

## A2. Screens

1. **Title.** The series name and the volume name (TWO VOICES / CHRISTMAS), the volume's picture (the Christmas tree for Christmas), and a short tune. Fire or Game Reset goes to the menu.
2. **Menu.** One song at a time: its number ("3 OF 7"), its title on two lines, and the mode, SING or PLAY. Joystick up and down choose the song, left and right choose the mode, fire starts. The menu plays the first bar or two of the chosen song, quietly.
3. **Sing.** The volume's picture, smaller, above the words. The words of the current line on two text lines; the ball arcs from syllable to syllable, landing on each as its note starts. The next line appears as the last syllable of the current one is sung.
4. **Play.** Notes fall towards a hit line (A6). The score and streak show at the top.
5. **End of song.** In SING, back to the menu with the next song chosen. In PLAY, the result: notes hit out of total, as a percentage, and the longest streak, until fire is pressed.

Game Reset returns to the menu from anywhere. Game Select moves to the next song in the menu.

## A3. Text

- Two text lines, each up to 12 characters, centred. Upper-case letters, digits and `' , . ! ? -`.
- The font is 3 or 4 pixels wide with a gap, so 12 characters fit the 48-pixel area the 2600 can draw with its two players at three copies each (the standard 48-pixel routine).
- The song compiler renders every line of text, titles and words alike, to 48-pixel bitmaps in ROM. The cartridge only copies bitmaps to the screen; it never builds text at run time. The compiler also records the horizontal centre of each syllable on its line, for the ball.
- If 12 narrow characters are not clearly readable in Stella, fall back to 6 wide characters a line and split long words over the two lines by syllable. Screenshots of both go in the journal.

## A4. Words in the song file

```
song: Jingle Bells
time: 4/4
tempo: 20
melody:
  ...
chords:
  ...
words:
  Dash-ing through the snow / in a one horse o-pen sleigh / ...
verse:
  A day or two a-go / ...
end
```

- One syllable for each melody note, in order; rests take none. `-` joins the syllables of one word; `_` holds the previous syllable over another note.
- `/` ends a text line. A line longer than 12 characters is an error, as is a syllable count that does not match the notes.
- `verse:` adds another verse: the song plays its melody once more with these words. As many verses as fit.
- The compiler reports any mismatch with the bar and note where it happened.

## A5. The ball

- The 2600's ball object, in a band above the active text line.
- Each syllable's note start sets a target: the syllable's centre. The ball flies from the last target to the next in an arc whose height follows a table, landing as the note starts.
- Held syllables (`_`) keep the ball on the syllable, bouncing small.
- Its colour is fixed per volume.

## A6. PLAY mode

- The melody's notes fall in three lanes, low, middle and high, by where each note's pitch sits in the song's range. Each note appears about two seconds before it is due.
- Hold the joystick left for the low lane, centre for the middle, right for the high lane, and press fire as the note reaches the hit line. Within about 6 frames (a tenth of a second) either side is a hit.
- A hit plays the melody note. A miss silences the melody for that note; the bass keeps playing.
- The left difficulty switch at B uses one lane (fire only, for beginners); at A, three lanes.
- Score: hits, streak and the longest streak.

## A7. Sound

As version 1: channel 0 melody, channel 1 bass, the same envelopes, articulation and tuning search (Part B, sections 6 and 10). The tuning report gains each song's words count.

## A8. Checks (`make test`)

Everything in Part B section 12 that still applies, and:

- Every frame on every screen is 262 lines with 192 visible, in the project's emulation **and** in the studio's 2600 checker (`~/.claude/skills/atari-2600/scripts/check.mjs`), which is independent of it.
- The menu changes song and mode as A2 says; SING and PLAY start and end as A2 says.
- In SING, the ball lands on each syllable's centre within a frame of its note starting.
- In PLAY, a perfectly timed fire at each note scores 100%; no input scores 0%; the one-lane switch setting works.
- Every song's words match its notes, and every text line fits.
- Screenshots of every screen, and an MP3 of each song rendered from the cartridge's own sound-register writes.

## A9. Volumes

| Volume | Songs | Picture |
| --- | --- | --- |
| Christmas | Jingle Bells, We Wish You a Merry Christmas, Deck the Halls, Good King Wenceslas, Silent Night, Hark! The Herald Angels Sing, Deck the Den | The tree and star |
| Sea Shanties | Drunken Sailor, Spanish Ladies, Blow the Man Down, Leave Her Johnny, Shenandoah | A ship on the waves |
| Later | Western and campfire (Home on the Range, Red River Valley, Clementine, Streets of Laredo); party (Auld Lang Syne, For He's a Jolly Good Fellow, When the Saints Go Marching In); classics with words (Ode to Joy); instrumental classics and ragtime (In the Hall of the Mountain King, The Entertainer) | |

A song goes in only when both its tune and its words are in the public domain, with the source noted in the song file.

## A10. Instrumentals for the radio

Each song is rendered from the cartridge's own sound-register writes to an MP3, and the Christmas ones go to Third Voice's Seasons album as instrumentals, so Switchbox Radio plays them in December.

---

# Part B: version 1, the 4K carol player (as built)


Version 1.0, December 2026. RetroVerse Studios.

This document specifies the cartridge, its music engine, display kernel, data
formats and toolchain, as built. It is the reference for changing or extending
the project. `README.md` covers using and building it.

---

## 1. Purpose and scope

### 1.1 Purpose

A 4K Atari 2600 cartridge that plays traditional Christmas carols in two-part
harmony (melody and bass) on the TIA, with a simple festive display that reacts
to the music.

### 1.2 In scope

- Six public-domain carols, played in sequence and looped.
- Two-voice playback using TIA channels 0 and 1.
- Joystick and console-switch control of carol selection.
- A playfield Christmas tree, a star and a carol number display.
- A text song format and a compiler that fits songs to TIA pitches.
- A test harness that verifies timing, controls and audio in emulation.

### 1.3 Out of scope (v1.0)

- PAL or SECAM timing and palettes.
- Bank switching (the cart is a plain 4K image).
- Song titles rendered on screen (titles are in the README only).
- Drums or noise percussion.
- Paddle, keypad or AtariVox input.

---

## 2. Platform constraints

| Item | Value |
|------|-------|
| CPU | 6507 (6502 core), 1.19 MHz NTSC |
| RAM | 128 bytes ($80 to $FF), shared with the stack |
| ROM | 4096 bytes at $F000 to $FFFF, no bank switching |
| Video | NTSC, 262 lines per frame, 60 Hz |
| Audio | TIA, 2 channels, each with AUDC (4-bit waveform), AUDF (5-bit divider), AUDV (4-bit volume) |
| Audio clock | 3,579,545 / 114 = 31,399.5 Hz (two audio clocks per scanline) |

TIA pitch for a pure-tone waveform is:

```
frequency = 31399.5 / (divisor * (AUDF + 1))
```

| AUDC | Waveform | Divisor | Range (AUDF 31 to 0) | Used for |
|------|----------|---------|----------------------|----------|
| 4 | Square | 2 | 490.6 Hz to 15.7 kHz | Melody |
| 12 | Square | 6 | 163.5 Hz to 5.23 kHz | Melody and bass |
| 6 | Pulse, 18 high / 13 low | 31 | 31.7 Hz to 1013 Hz | Bass |

AUDC 4 and 12 have identical timbre, so the compiler mixes them freely within
the melody to gain extra pitch choices.

---

## 3. Functional requirements

| ID | Requirement |
|----|-------------|
| F1 | On power-up or RESET the cart starts carol 1 immediately. |
| F2 | Carols play in order 1 to N, with 90 frames (1.5 s) of silence between them, then repeat from carol 1. |
| F3 | Channel 0 plays the melody; channel 1 plays the bass. |
| F4 | Every note is articulated: its last 2 frames are silent so repeated notes are distinct. |
| F5 | Volume decays from a start level to a floor level, one step every 4 frames. Melody 12 to 7, bass 11 to 8. |
| F6 | Joystick right or SELECT moves to the next carol, wrapping from N to 1. |
| F7 | Joystick left moves to the previous carol, wrapping from 1 to N. |
| F8 | Fire restarts the current carol from its first note. |
| F9 | RESET returns to carol 1. |
| F10 | All controls are edge triggered: holding an input acts once. |
| F11 | Changing carol silences both channels and restarts both streams together. |
| F12 | The display shows a tree, a star, the current carol number and two volume meters, every frame. |
| F13 | The tree's light strings change colour with each new melody note. |
| F14 | The star's brightness follows the melody's current volume. |

---

## 4. Frame structure

Every frame is exactly 262 scanlines.

| Phase | Lines | Timed by | Work done |
|-------|-------|----------|-----------|
| VSYNC | 3 | 3 x `STA WSYNC` | none |
| VBLANK | 37 | RIOT `TIM64T` = 43 (2752 cycles) | music update, star colour, sprite positioning (3 lines) |
| Visible kernel | 192 | `STA WSYNC` per line | display only |
| Overscan | 30 | RIOT `TIM64T` = 35 (2240 cycles) | frame counter, input handling |

Music runs once per frame, so all durations are in frames (1/60 s).

---

## 5. Display specification

### 5.1 Kernel layout (192 visible lines)

| Section | Lines | Objects | Notes |
|---------|-------|---------|-------|
| Sky | 12 | background only | COLUBK = $80 |
| Star | 16 | P1, double width | 8 rows x 2 lines, x = 72 |
| Tree | 120 | reflected playfield | 15 bands x 8 lines |
| Trunk | 12 | playfield | half-width 2 |
| Snow | 6 | playfield | 4 lines full width, 2 clear |
| Carol number | 16 | P0, double width | 8 rows x 2 lines, x = 72 |
| Melody meter | 4 | playfield | half-width = channel 0 volume |
| Gap | 2 | none | |
| Bass meter | 4 | playfield | half-width = channel 1 volume |

### 5.2 Tree band (8 lines)

| Band line | Content |
|-----------|---------|
| 0 | Set PF0/PF1/PF2 from the band's width, COLUPF = tree green, clear GRP1 |
| 1 to 5 | Tree green |
| 6 to 7 | Light string: COLUPF = `LightCol[(band + melodyTone) & 7]` |

Band half-widths, top to bottom: `1 2 3 4 | 3 5 6 7 8 | 5 7 9 10 11 12`
(three tiers).

### 5.3 Playfield width tables

`CTRLPF` = 1 (reflected), so one set of PF0/PF1/PF2 values draws a bar
centred on the screen. `PFTab0/1/2[w]` give a bar of half-width `w`
playfield pixels (4 colour clocks each), for `w` = 0 to 20. The same tables
draw the tree, trunk, snow and volume meters.

### 5.4 Timing rules

- All PF0, PF1, PF2 and COLUPF writes in the kernel complete before colour
  clock 68 (inside horizontal blank). Values are preloaded into registers or
  zero-page temporaries before `STA WSYNC` so the stores happen in the first
  20 cycles of the line.
- Sprites are positioned once per frame in VBLANK by `PosObject`
  (divide-by-15 coarse position plus HMOVE fine adjust). The routine's cycle
  counts are load-bearing: `SEC` precedes `STA WSYNC`, and HMP0 is written
  with `sta.wx` (5-cycle absolute,X).

### 5.5 Colours (NTSC)

| Element | Value |
|---------|-------|
| Sky | $80 |
| Tree | $C4 |
| Trunk | $F2 |
| Snow | $0C |
| Digit | $0E |
| Star | $10 OR (melody volume AND $0E) |
| Melody meter | $46 |
| Bass meter | $A6 |
| Lights | $46 $1C $86 $0E $56 $AA $38 $DA |

---

## 6. Music engine specification

### 6.1 Per-channel state (RAM)

| Variable | Meaning |
|----------|---------|
| `ptrLo,x` / `ptrHi,x` | Address of the next event in the channel's stream |
| `cnt,x` | Frames remaining in the current event |
| `vol,x` | Envelope volume |
| `outv,x` | Volume actually written to AUDV this frame |
| `tone,x` | Current tone index |

### 6.2 Per-frame update (`Music`, then `UpdateChannel` for X = 0, 1)

1. If `gap` is non-zero: decrement it; while still non-zero, write volume 0
   to both channels and return. When it reaches 0, call `NextSong`.
2. For each channel, decrement `cnt`. If it reaches 0, read the next event:
   - Duration 0: end of stream. Hold `cnt` = 1 and volume 0. On channel 0
     only, set `gap` = 90.
   - Otherwise: store the duration in `cnt`, read the tone index, advance the
     pointer by 2. Tone 0 sets volume 0 (rest). Any other tone writes
     `AUDC = ToneC[i]`, `AUDF = ToneF[i]` and sets `vol` to `StartVol`.
3. If no new event: on frames where `frame AND 3 = 0`, decrement `vol` while
   it is above `FloorVol`.
4. Write `AUDV` = `vol`, or 0 if `cnt` < 3 (articulation gap). Copy the value
   to `outv` for the meters and star.

### 6.3 Stream format

Each channel of each carol is a byte stream:

```
duration, tone, duration, tone, ..., 0
```

| Field | Range | Meaning |
|-------|-------|---------|
| duration | 1 to 255 | Frames the event lasts; 0 ends the stream |
| tone | 0 to 255 | Index into `ToneC` / `ToneF`; 0 is a rest |

Both channels of a carol must have the same total length. The compiler
guarantees this.

### 6.4 Tables (generated in `music.inc`)

| Label | Contents |
|-------|----------|
| `NUMSONGS` | Number of carols (1 to 9) |
| `Ch0Lo`, `Ch0Hi` | Melody stream address per carol |
| `Ch1Lo`, `Ch1Hi` | Bass stream address per carol |
| `ToneC`, `ToneF` | AUDC and AUDF per tone index; index 0 is unused |
| `SongNMel`, `SongNBass` | The streams |

---

## 7. Input specification

Read once per frame in overscan.

| Source | Bits | Pressed when |
|--------|------|--------------|
| `SWCHA` | bit 7 = P0 right, bit 6 = P0 left | bit is 0 |
| `SWCHB` | bit 0 = RESET, bit 1 = SELECT | bit is 0 |
| `INPT4` | bit 7 = P0 fire | bit is 0 |

Inputs are inverted to "1 = pressed", ANDed with the inverse of the previous
frame's state to get newly pressed bits, then stored as the new previous
state (`joyPrev`, `btnPrev`). Order of handling: right, else left; then fire,
RESET, SELECT.

---

## 8. Memory map

### 8.1 RAM

| Address | Name | Size | Use |
|---------|------|------|-----|
| $80 | `song` | 1 | Current carol, 0-based |
| $81 | `ptrLo` | 2 | Stream pointer low byte, per channel |
| $83 | `ptrHi` | 2 | Stream pointer high byte, per channel |
| $85 | `cnt` | 2 | Frames left in event, per channel |
| $87 | `vol` | 2 | Envelope volume, per channel |
| $89 | `outv` | 2 | Volume written this frame, per channel |
| $8B | `tone` | 2 | Current tone index, per channel |
| $8D | `gap` | 1 | Frames left in the pause between carols |
| $8E | `frame` | 1 | Frame counter |
| $8F | `joyPrev` | 1 | Joystick state last frame |
| $90 | `btnPrev` | 1 | Fire / RESET / SELECT state last frame |
| $91 | `starCol` | 1 | Star colour this frame |
| $92 | `tmp` | 2 | Scratch and indirect pointer |
| $94 | `fontPtr` | 2 | Address of current carol's digit graphic |

22 bytes used. The stack starts at $FF and uses at most 4 bytes (two nested
`JSR`s).

### 8.2 ROM

| Address | Contents |
|---------|----------|
| $F000 | Reset, memory clear, one-time TIA setup |
| $F020 | Main loop: VSYNC, VBLANK, kernel, overscan |
| $F183 | `ReadInput` |
| $F1E2 | `NextSong`, `PrevSong`, `InitSong` |
| $F232 | `Music`, `UpdateChannel` |
| $F2C3 | `PosObject` |
| $F2D6 | Player constants, light colours, tree widths |
| $F2F1 | Playfield width tables |
| $F330 | Star graphic |
| $F338 | Digit font 1 to 9 |
| $F380 | Music tables and streams (`music.inc`) |
| $F8F6 to $FFFB | Free (1798 bytes) |
| $FFFC | Reset vector |
| $FFFE | IRQ/BRK vector |

Addresses are from the current build and move if the code changes;
`build/carols.lst` is authoritative.

---

## 9. Song file format (`songs/carols.txt`)

### 9.1 Structure

```
song: <title>
time: <beats>/<unit>          4/4, 3/4 or 6/8
tempo: <frames per quarter>
melody:
  <bar> | <bar> | ...
chords:
  <bar> | <bar> | ...
end
```

Lines starting with `#` (or `#` after a space) are comments. `#` inside a
token such as `F#4` is part of the note.

### 9.2 Melody tokens

```
note  := pitch octave duration
pitch := A-G, optionally followed by # or b
octave:= integer (C4 = middle C)
rest  := R duration
duration := w | h | q | e | s, optionally followed by "."
```

| Token | Length in sixteenths |
|-------|---------------------|
| w | 16 |
| h | 8 |
| q | 4 |
| e | 2 |
| s | 1 |
| dotted | x 1.5 (dotted sixteenth not allowed) |

Every bar must fill the time signature, except that the first bar may be a
pickup and the last may be short.

### 9.3 Chord tokens

- One chord per bar, or several split evenly.
- `Name:beats` sets a chord's length in beats (quarters in x/4, eighths in
  x/8).
- `-` is a rest bar, used under a pickup.
- Only the root letter and accidental are used; quality suffixes (`m`, `7`,
  `dim`) are accepted and ignored.

### 9.4 Bass generation

| Case | Bass pattern |
|------|--------------|
| One chord, full bar, 4/4 | Root (half), fifth (half) |
| One chord, full bar, 3/4 | Root (half), fifth (quarter) |
| One chord, full bar, 6/8 | Root (dotted quarter), fifth (dotted quarter) |
| Several chords | Each root held for its length |
| Final bar | Root held for the whole bar |
| `-` | Rest |

Roots are placed in MIDI 41 to 52 (F2 to E3). The fifth is root + 7 if that
is at most G3, otherwise root - 5.

---

## 10. Compiler specification (`tools/carolc.py`)

### 10.1 Pipeline

1. Parse the song file and validate every bar.
2. Generate the bass line from the chords.
3. Fit each carol to TIA pitches (10.2).
4. Convert lengths to frames: `frames = sixteenths x tempo / 4`. Merge
   adjacent rests. Split rests over 255 frames; reject notes over 255 frames.
5. Build one shared tone table of distinct (AUDC, AUDF) pairs, sorted.
6. Emit `music.inc` and the tuning report.

### 10.2 Tuning search

For each carol, try every combination of:

| Parameter | Range |
|-----------|-------|
| Transposition | -12 to +12 semitones |
| Bass octave | -12, 0, +12 semitones relative to the melody |
| Global detune | -50 to +50 cents in 2-cent steps |

Reject combinations where any melody note falls outside 150 to 1200 Hz or any
bass note outside 50 to 270 Hz. For the rest, map each note to the nearest
available tone (melody from AUDC 4 and 12, bass from AUDC 6 and 12) and
compute errors in cents against the detuned target. Choose the lowest:

```
cost = 2 x mean|melody error| + mean|bass error|
     + 0.6 x max|melody error| + 0.2 x max|bass error|
```

Errors are relative to the carol's own detuned pitch, which is what a
listener judges.

### 10.3 Limits enforced

| Limit | Reason |
|-------|--------|
| 1 to 9 carols | Single-digit display |
| 255 tones | Tone index is one byte |
| 255 frames per note | Duration is one byte |
| Tempo must divide note lengths evenly | Durations are whole frames |

---

## 11. Toolchain

| Tool | Role |
|------|------|
| dasm | Reference assembler: `dasm src/carols.asm -Isrc -f3 -obuild/carols.bin` |
| `tools/asm2600.py` | Fallback assembler for the dasm subset used (labels, `=`, `org`, `seg`, `seg.u`, `ds`, `.byte`, `.word`, `align`, `include`, `.w/.wx/.wy` suffixes, `<` `>` operators, `[ ]` grouping) |
| `tools/m6502.py` | Shared opcode and cycle table (151 official opcodes) |
| `tools/vcsemu.py` | Test emulation: 6502 with cycle counts, WSYNC, VSYNC/VBLANK, RIOT timer, inputs, TIA write log, renderer, audio synthesis |
| `tools/test_rom.py` | Acceptance tests and preview rendering |
| `Makefile` | `make`, `make test`, `make preview`, `make stella`, `make clean` |

Source code uses only unique global labels (no dasm `SUBROUTINE` scoping) so
it assembles identically with both assemblers.

---

## 12. Acceptance criteria

`make test` must report PASS for all of:

| ID | Check |
|----|-------|
| T1 | Every frame from frame 2 onward is 262 lines |
| T2 | Every frame has exactly one visible span of 192 lines |
| T3 | Every PF0/PF1/PF2/COLUPF write in the visible span completes by colour clock 68 |
| T4 | With no input, carols play 1 to N then return to 1 |
| T5 | Star and digit are positioned at x = 72 |
| T6 | Right moves to the next carol |
| T7 | Left moves to the previous carol |
| T8 | Left from carol 1 wraps to carol N |
| T9 | SELECT wraps from carol N to carol 1 |
| T10 | RESET returns to carol 1 |
| T11 | Fire restarts the current carol (stream pointer moves back) |

Additionally, before release:

| ID | Check | Status |
|----|-------|--------|
| T12 | Runs in Stella with no frame-rate or scanline warnings | To check |
| T13 | Runs on hardware (Harmony or UnoCart) with a stable picture | To check |
| T14 | Each carol is recognisable by ear | To check |

---

## 13. Known limitations and risks

- **Emulation fidelity.** The test emulator's RESPx/HMOVE model and palette
  are approximations. Sprite position and colours are the most likely things
  to differ in Stella or on hardware (T12, T13).
- **Tuning.** A few notes are 50 to 60 cents off (melody worst cases in
  We Wish You a Merry Christmas and Silent Night; bass in Deck the Halls and
  Silent Night). This is inherent to the TIA's divider table.
- **Transcription.** Melodies were transcribed from common published
  versions. The Jingle Bells verse ending and the Hark! The Herald Angels
  Sing rhythms are the least certain and worth checking by ear.
- **Audio preview.** The WAV/MP3 renderer samples register state once per
  frame and does not model the TIA's polynomial counters beyond the pure-tone
  modes used here.
- **NTSC only.** On a PAL console the picture rolls and pitches shift.

---

## 14. Possible extensions

| Extension | Cost |
|-----------|------|
| Three or four more carols | Fits in the remaining 1.8K |
| Song titles on screen (48-pixel text kernel) | Moderate; needs a new kernel section and font |
| Percussion on channel 1 between bass notes (AUDC 8 noise) | Small engine change and a third stream type |
| PAL build | Different line counts, colours and tone table |
| 8K F8 bank switching for a larger songbook | Moderate |
| Falling snow using missiles or the ball | Moderate kernel work |
