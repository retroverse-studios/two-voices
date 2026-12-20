# Two Voices, specification

Two Voices is a series of singalong cartridges for the Atari 2600: songs everyone knows, played on the console's two sound channels, with the words on screen and a bouncing ball to follow. Each cartridge is a volume, built from one engine and its own song file. There are two volumes: *Two Voices: Christmas* and *Two Voices: Sea Shanties*.

This document describes version 2 as built, 20 December 2026, with the full songs added the same day (every traditional verse, 32K cartridges). It is the reference for changing or extending the project. `README.md` covers playing and building it. Version 1 was a 4K cartridge that played six carols with a Christmas tree on screen; its music engine, song format and tuning search carried over into version 2 and are described here as they now stand.

---

## 1. Decisions

| Decision | Choice |
| --- | --- |
| Series | One engine, one song file per volume (`songs/<volume>.txt`), one ROM per volume (`build/two-voices-<volume>.bin`) |
| Volumes | Christmas (seven songs) and Sea Shanties (five songs), both 32K |
| Cartridge | The smallest that holds the volume: 8K (F8), 16K (F6) or 32K (F4). No ARM chip, no extra RAM |
| Verses | Every traditional verse of every song. A verse whose words do not fit the tune can have a tune of its own: the same notes, split or joined |
| TV | NTSC, exactly 262 lines a frame, checked in two emulators |
| Songs | Public domain only, words and tune. Our own words (Deck the Den) are CC BY-NC-SA 4.0 |
| Modes | SING (words and a bouncing ball) and PLAY (press fire on the beat) |
| Words | Lines up to 48 pixels wide, about 12 letters, in a narrow font |

## 2. Platform

| Item | Value |
| --- | --- |
| CPU | 6507 (6502 core), 1.19 MHz NTSC |
| RAM | 128 bytes ($80 to $FF), shared with the stack |
| ROM | 8K as two 4K banks (F8), 16K as four (F6) or 32K as eight (F4), each bank at $F000 to $FFFF |
| Bank switching | Reading or writing $1FF8 to $1FF9 (F8), $1FF6 to $1FF9 (F6) or $1FF4 to $1FFB (F4) selects bank 0 to the last |
| Video | NTSC, 262 lines a frame, 60 frames a second |
| Audio | TIA, 2 channels, each with AUDC (waveform), AUDF (5-bit divider), AUDV (volume) |
| Audio clock | 3,579,545 / 114 = 31,399.5 Hz |

TIA pitch for a pure-tone waveform is `31399.5 / (divisor x (AUDF + 1))`.

| AUDC | Waveform | Divisor | Range (AUDF 31 to 0) | Used for |
| --- | --- | --- | --- | --- |
| 4 | Square | 2 | 490.6 Hz to 15.7 kHz | Melody |
| 12 | Square | 6 | 163.5 Hz to 5.23 kHz | Melody and bass |
| 6 | Pulse, 18 high / 13 low | 31 | 31.7 Hz to 1013 Hz | Bass |

AUDC 4 and 12 sound the same, so the compiler mixes them in the melody to get more pitches to choose from.

---

## 3. Screens and controls

| Screen | What it shows | Sound |
| --- | --- | --- |
| Title | The volume's picture, TWO VOICES, the volume's name, PRESS FIRE | The pickup and first four bars of song 1, once |
| Menu | Small picture, SONG 3 OF 7, the title on two lines, SING or PLAY, a hint | The pickup and first two bars of the chosen song, at half volume |
| SING | Small picture; two lines of words, each with a band above it for the ball; the first line of the song's title, dim, below | The song, verse after verse, 45 frames apart |
| PLAY | The score line (hits and streak in big digits), three lanes of falling notes, the catcher | One verse of the song; a missed note's melody is silent |
| Result | The song's title, then hits, notes, percentage and longest streak in big digits | None |

| Input | Title | Menu | SING | PLAY | Result |
| --- | --- | --- | --- | --- | --- |
| Joystick up / down | | Previous / next song (wraps) | | | |
| Joystick left / right | | SING / PLAY | | Choose lane | |
| Fire | Menu | Start | | Hit the note | Menu |
| Game Select | Menu, next song | Next song | Menu, next song | Menu, next song | Menu, next song |
| Game Reset | Menu | Menu | Menu | Menu | Menu |
| Left difficulty | | | | A: three lanes. B: one lane, fire only | |

Inputs act once per press. After the last verse in SING the menu returns with the next song chosen. After PLAY the result stays until fire is pressed.

---

## 4. Text

- Every line of text, titles and words alike, is drawn by the compiler as a 48 x 5 pixel picture and stored in ROM. The cartridge never builds text while it runs; it copies a picture to the screen.
- On screen a line is the usual 48-pixel display: both players set to three copies close together, with vertical delay, rewritten in a 76-cycle loop. Each of the five rows is two lines tall, so a line of words is 10 lines plus 2 to set up.
- The font is proportional: most letters 3 pixels wide, M and W 5, N 4, I and punctuation 1, with a 1-pixel gap and a 3-pixel gap between words. A line holds 48 pixels, about 12 letters. Characters: A to Z, 0 to 9 and `' , . ! ? - &`.
- A word too long for a line can break at a syllable: it carries on at the start of the next line and the first part ends with a hyphen.
- A fallback font of six wide letters a line was drawn up and compared (`preview/christmas/font-compare.png`, made by `tools/font_compare.py`). The narrow font was chosen: it was readable in the emulators' pictures, and the wide font would need about twice as many lines and twice the ROM.
- Big digits (the score, the result) use a separate font of 8-pixel cells, six to a line.

The 48-pixel block's left edge is at x = 58 (`TEXTX`). The studio's checker draws the block correctly with its left edge anywhere from 55 to 61, so 58 is the middle of that range.

---

## 5. Song file format (`songs/<volume>.txt`)

### 5.1 Volume header

```
volume: CHRISTMAS
sky: $80          background colour
ball: $1E         ball and band colour
words: $0E        the line being sung
next: $06         the line coming next
dim: $86          hints and labels
picture:
  ......#.......  yellow      20 or fewer rows of 20 or fewer cells, each
  .....###......  green       with a colour name or $xx; "lights" rows
  ...                         change colour with the melody
```

### 5.2 Songs

```
song: Silent Night
title: SILENT / NIGHT              two lines for the menu
source: where the tune and words come from (can carry on on
  indented lines)
time: 6/8
tempo: 32                          frames per quarter note
melody:
  G4q. A4e G4q | E4h. | ...
chords:
  C | C | G7 | ...
words:
  Si-_-lent night, / ho-ly night, / ...
verse:
  ...
end
```

A song can copy another's melody and chords with `tune: <title>` in place of `time`, `tempo`, `melody` and `chords` (Deck the Den uses Deck the Halls').

Lines starting with `#`, or `#` after a space, are comments. `#` inside a token such as `F#4` is part of the note.

### 5.3 Melody

```
note     := pitch octave duration ["~" duration ...]
pitch    := A-G, optionally # or b
octave   := integer (C4 = middle C)
rest     := R duration
duration := w | h | q | e | s, optionally followed by "."
```

| Token | Sixteenths |
| --- | --- |
| w, h, q, e, s | 16, 8, 4, 2, 1 |
| dotted | x 1.5 (not a dotted sixteenth) |
| `~` | ties lengths into one note: `A5h~e` is 10 |

Every bar must fill the time signature, except that the first bar may be a pickup and the last may be short.

### 5.4 Chords and the bass

One chord per bar, or several with `Name:beats`. `-` is a rest bar (under a pickup). Only the root is used; `m`, `7`, `dim` and the like are accepted and ignored.

| Case | Bass |
| --- | --- |
| One chord, full bar, 4/4 | Root (half), fifth (half) |
| One chord, full bar, 3/4 | Root (half), fifth (quarter) |
| One chord, full bar, 6/8 | Root (dotted quarter), fifth (dotted quarter) |
| One chord, full bar, 2/4 | Root (quarter), fifth (quarter) |
| Several chords | Each root for its length |
| Final bar | Root for the whole bar |

Roots sit in MIDI 41 to 52 (F2 to E3). The fifth is root + 7 if that is at most G3, otherwise root - 5.

### 5.5 Words

| Mark | Meaning |
| --- | --- |
| space | between words |
| `-` | between syllables of one word |
| `_` | holds the syllable before over one more note (`Si-_-lent`, `say _`) |
| `/` | ends a line of words |
| `\|` | a bar line. Optional; if a song uses any, it must mark every bar. It can sit inside a word (`to-\|night`) |
| word ending in `-` | the word carries on at the start of the next line, shown with a hyphen |

`words:` is the first verse; each `verse:` adds one more, sung to the melody again.

A verse can have a tune of its own: a `melody:` (and, if its bars differ, `chords:`) after the verse's words. It is for verses whose syllables do not fit the first tune, and keeps the same notes, split or joined: Jingle Bells' verses 2 to 4 turn some whole notes into a dotted half and a quarter for their extra syllables, Spanish Ladies' verse 4 starts with two eighth notes in place of a quarter. All of a song's tunes are tuned together (6.1), so they share one key. PLAY uses the first verse's tune.

The compiler stops with a message naming the song, verse, bar and note when:

- the syllables and the melody's notes differ in number (rests take no syllable);
- with bar marks, a bar's syllables and notes differ;
- a line is wider than 48 pixels.

---

## 6. Compiler (`tools/songc.py`)

1. Parse the song file; check every bar.
2. Build the bass from the chords (5.4).
3. Fit each song to TIA pitches (6.1), all its tunes together.
4. Lengths to frames: `frames = sixteenths x tempo / 4`. Merge rests next to each other; split rests over 255 frames; refuse notes over 255 frames.
5. One shared tone table of the distinct (AUDC, AUDF) pairs.
6. Match the words to the notes (5.5); draw each distinct line of text once and record the centre of each syllable.
7. Sort each song's melody notes into three PLAY lanes by pitch: the lowest third of the song's range, the middle third, the top third.
8. Lay out the data in the banks (section 7) and write `config.inc`, `shared.inc`, `music.inc`, `bank<N>.inc`, `meta.json` (for the tests) and `report.md`.

### 6.1 Tuning search

For each song (all its tunes at once), try every combination of:

| Parameter | Range |
| --- | --- |
| Transposition | -12 to +12 semitones |
| Bass octave | -12, 0, +12 semitones from the melody |
| Detune of the whole song | -50 to +50 cents in 2-cent steps |

Combinations with a melody note outside 150 to 1200 Hz, or a bass note outside 50 to 270 Hz, are skipped. For the rest, each note goes to the nearest tone (melody from AUDC 4 and 12, bass from AUDC 6 and 12) and the error in cents is measured from the detuned pitch, which is what a listener judges. The lowest cost wins:

```
cost = 2 x mean|melody error| + mean|bass error|
     + 0.6 x max|melody error| + 0.2 x max|bass error|
     + 10 x (max|melody error| - 50), when that is above 0
```

The last term was added in version 2. A melody note more than 50 cents out sounds like a wrong note, and without it the search could accept one for a better average (We Wish You a Merry Christmas had a note 60 cents out in version 1; it is now 34 at worst).

### 6.2 Limits

| Limit | Reason |
| --- | --- |
| 1 to 9 songs a volume | One digit on the menu |
| 255 tones | A tone is one byte |
| 255 frames a note | A duration is one byte |
| 255 melody notes in a song's first tune | PLAY counts in one byte |
| Melody notes at least 4 frames apart | PLAY's 4-frame slots (section 11) |
| Tempo divides every note length | Durations are whole frames |
| 48 pixels a line | The text display |

---

## 7. Cartridge layout

Each bank is 4K and appears at $F000 to $FFFF. Bank 0 holds the screen-drawing code; the last bank (the logic bank) holds the program; the bank before it starts with the music. Words fill every gap.

| Address | Every bank | Bank 0 | Middle banks | Music bank (the one before the last) | Logic bank |
| --- | --- | --- | --- | --- | --- |
| $F000 | Start-up stubs, `FetchByte`, `CallKernel` | | | | |
| $F020 to $F075 | The text core (`TextGo`), then `FetchMusic` | | | | |
| $F080 | | Kernels, then the big-digit font, picture and tables | Words | The music: every tune's two streams | Program, music engine, PLAY, the tables |
| after that | | Words | Words | Words | Words |
| $FFF4 to $FFFB | Hotspots (F4 uses all eight; F6 $FFF6 to $FFF9; F8 $FFF8 and $FFF9) | | | | |
| $FFFC to $FFFF | Reset and IRQ vectors | | | | |

In 8K the music bank is bank 0, after the kernels. Data ends at $FFF4 in every size.

- `src/common.inc` is the same in every bank, at the same addresses. Code there can switch bank in the middle and carry on at the next instruction in the other bank. The kernel in bank 0 calls `TextGo`, which switches to the bank holding the line's picture, draws the line, and switches back to bank 0 before it returns.
- `FetchMusic` reads one byte of a tune for the music engine: it switches to the bank in `mBank`, reads `(tmp),y`, and switches back to the logic bank. Each verse's tables give its tune's bank and the addresses of its two streams, so no bank number is fixed in the code.
- A line of words is 30 bytes (six 8-pixel columns of 5 rows, bottom row first) and never crosses a page, so the drawing loop takes the same time on every line.
- A song's words stream (one byte a note), its line list and its lanes are packed into the space left at the ends of pages.
- Every piece of data is found through a bank number and an address in a table (titles, words, line lists, lanes, tunes). A line list gives a line's bank in 4 bits, so a volume's words can reach 16 banks of 4K (64K).

### 7.1 The build (`tools/build.py`)

1. A dry run assembles the program with the data in a dummy place, to measure how long the kernels, the shared tables, the common code and the program are.
2. The compiler places the music, then the words, into the free ranges of an 8K layout. If they do not fit, it tries 16K, then 32K.
3. The real build assembles one source per bank (`build/<volume>/bank<N>_main.asm`) with dasm, or `tools/asm2600.py` if dasm is missing.
4. Checks: no text line crosses a page; the common code is identical in every bank and ends before $F080; the cartridge has the bank-switching signature Stella uses to recognise F8, and no bytes that Stella or 6502.ts would take for another type (E0, 3F, UA at 8K; E7 at 16K; F4SC, 3E, 3F, CTY, DPC+, CDF at 32K).
5. Output: `build/two-voices-<volume>.bin`, `build/two-voices-<volume>.md` (the report), and `build/<volume>/` (generated sources, symbols, `meta.json`).

---

## 8. Frame

Every frame is exactly 262 lines.

| Part | Lines | Timed by | Work |
| --- | --- | --- | --- |
| Vertical sync | 3 | `STA WSYNC` x 3 | |
| Vertical blank | 37 | RIOT `TIM64T` = 44 | Music, PLAY's lead reader, the ball, placing the players and the ball |
| Picture | 192 | The kernel | Display only |
| Overscan | 30 | RIOT `TIM64T` = 35 | Controls, judging PLAY, the score |

The RIOT timer drops its first count straight after it is set, so a wait of N counts of 64 cycles ends after (N - 1) x 64 cycles. 44 and 35 were measured: 262 lines in both emulators.

---

## 9. Display (`src/display.asm`)

The kernel for each screen is a list of sections. Each section is called early in a line, uses a fixed number of lines, and returns early in a later line. A screen's sections add up to exactly 192 lines.

| Section | Lines | What it draws |
| --- | --- | --- |
| `Blank` | Y | Background only |
| `Picture` | 1 + rows x lines a row | The volume's picture in the playfield, mirrored; rows marked as lights take the melody's note colour |
| `Text`, `TextC` | 12 | One line of text in a colour |
| `Wide` | 12 | Six big digits |
| `Band` | 17 | The band above a line of words, with the ball in it if it is there |
| `Field` | LEAD + 1 | PLAY's falling notes |
| `Lanes` | Y + 1 | Lane markers |
| `Catcher` | 7 | The lane the joystick points at; bright for a moment after a hit |

Players are placed once a frame in vertical blank by `PosObject` (divide by 15 for the coarse position, the remainder for HMOVE). Its cycle counts matter: `SEC` comes before `STA WSYNC`, and HMP0 is written with a 5-cycle store.

---

## 10. Music engine

### 10.1 State (RAM)

| Variable | Meaning |
| --- | --- |
| `ptrLo,x` / `ptrHi,x` | Next event in channel X's stream |
| `cnt,x` | Frames left in the current event |
| `vol,x` | Envelope volume |
| `outv,x` | Volume written to AUDV this frame |
| `tone,x` | Current tone (the picture's lights follow the melody's) |
| `gap` | Frames of silence left after a verse |
| `musicOn` | 0 = silent |
| `quiet` | 1 = half volume (the menu) |
| `prevLo/Hi` | Frames left of a preview; 0 = play to the end |
| `mute` | PLAY: the melody's current note was not hit |
| `mBank` | The bank holding the tune now playing (`fetchX` keeps X while `FetchMusic` runs) |

### 10.2 Each frame

1. If a preview is running, count it down; at 0, stop.
2. If `gap` is running, count it down with both channels silent. At 0 the next verse starts (SING), the result shows (PLAY), or the music stops.
3. For each channel, count down `cnt`. At 0, read the next event through `FetchMusic`: duration 0 ends the stream and starts the gap of 45 frames; otherwise set AUDC and AUDF from the tone table and the volume to its start (melody 12, bass 11). Tone 0 is a rest.
4. Every 4 frames the volume falls by one, down to 7 (melody) or 8 (bass).
5. The last 2 frames of every note are silent, so repeated notes sound separate.
6. AUDV gets the volume, halved when `quiet` is set, 0 for the melody when `mute` is set.

When a melody note starts, the SING code moves the ball and words on (section 12) and PLAY decides whether to mute it (section 11).

### 10.3 Stream format

Each channel of each tune is `duration, tone, duration, tone, ..., 0`. Duration is 1 to 255 frames; tone indexes `ToneC` and `ToneF` (in the logic bank); 0 is a rest. Both channels of a tune have the same length. Streams that come out the same are stored once (Deck the Den's are Deck the Halls'; the verses of one song with the same tune share it).

Each verse starts its own tune: `StartVerse` loads `VMusB`, `VMelL/H` and `VBasL/H` for the verse. The title, the menu's preview and PLAY use the song's first verse.

---

## 11. PLAY

- The compiler gives each melody note a lane, 2 bits a note, four to a byte.
- Time is counted in 4-frame slots. `rows[s]` (32 slots, a ring) holds the lane bits of the notes due in slot s.
- A second reader of the melody (the lead) runs 112 frames (`LEAD`) ahead of the music and puts each note into its slot. The music starts after a count-in of 112 frames, so the first notes fall from the top.
- The field is 112 lines tall. The line d lines above the hit line shows the notes due d frames from now, so a note falls one line a frame.
- Fire looks for a note in the joystick's lane (left = low, centre = middle, right = high) in the four slots from 6 frames ago onwards. That is a window of about 6 to 9 frames either side of the note. A hit clears the note, adds to hits and streak, and flashes the catcher.
- A note still there 10 frames after its slot started is a miss: the streak goes to 0. If a melody note starts and its slot was not hit, `mute` silences the melody for that note; the bass plays on.
- Left difficulty at B puts every note in the middle lane and fire alone hits.
- The result: hits, total notes, `hits x 100 / notes` as a percentage, and the longest streak.

---

## 12. SING: the words and the ball

### 12.1 Data

| Data | Format |
| --- | --- |
| Words stream, one per verse | One byte a melody note: bits 0-5 the syllable's centre on its line (0 to 47), bit 6 holds the syllable before, bit 7 starts a new line. $FF ends the verse |
| Line list, one per verse | Two bytes a line: bank x 16 + the low 4 bits of the page, then the low byte of the address. $FF ends |
| Verse tables (logic bank) | For each verse: the words stream's and line list's bank and address (`VLyrB/L/H`, `VLinB/L/H`) and its tune's bank and two streams (`VMusB`, `VMelL/H`, `VBasL/H`); 11 bytes a verse |
| Text line | 30 bytes: six columns of 5 rows, bottom row first |

### 12.2 Screen

Two places for words, with the first line of the song's title, dim, under them. The line being sung is bright (`words` colour); the next line is dim (`next`). When the first syllable of a new line is sung, that place becomes the bright one and the other place loads the line after.

### 12.3 The ball

- The 2600's ball object, 4 pixels wide and 4 lines tall, in the 16-line band above the line being sung, in the volume's `ball` colour.
- It sits on the syllable being sung. In the last frames before the next syllable (up to 16) it hops to it along an arc 10 lines high, landing as that note starts. A hop to the next line arcs from one band to the other.
- A held syllable (`_`) makes a small hop in place.
- The ball's x for a syllable centre c is `TEXTX - 1 + c`: the ball shows one pixel left of a player given the same x, measured in both emulators.

---

## 13. RAM

The 128 bytes hold the music engine (19 bytes), control (15), the kernel's pointers and scratch (16), and a 55-byte area shared by the screens, because SING, PLAY and the result never run at once. Variables end at $EC, leaving 20 bytes for the stack. `src/ram.inc` lists every byte.

---

## 14. Toolchain

| Tool | Role |
| --- | --- |
| dasm | The assembler |
| `tools/asm2600.py` | Fallback assembler for the dasm subset used. Its ROM matches dasm's except for unused bytes ($FF from dasm) |
| `tools/songc.py` | Song compiler: parsing, bass, tuning, text, words, lanes, layout |
| `tools/build.py` | Two-pass build of one volume: `python3 tools/build.py <volume>` |
| `tools/m6502.py` | Opcode and cycle table shared by the assembler and the emulator |
| `tools/vcsemu.py` | The project's test emulation: 6502 with cycle counts, RIOT timer, F8, F6 and F4 banks, inputs, a TIA picture of the players, ball and playfield, and sound |
| `tools/test_rom.py` | The checks (section 15), screenshots and sound |
| `tools/check6502.mjs` | Runs a ROM in the studio's 2600 checker (the 6502.ts emulator) with scripted buttons and difficulty switch, for screenshots and line counts |
| `tools/font_compare.py` | The narrow and wide font compared, as a picture |
| `Makefile` | `make`, `make test`, `make preview`, `make stella`; `VOLUMES=` and `VOL=` choose volumes |

Source code uses only unique global labels, so it assembles the same with both assemblers.

---

## 15. Checks (`make test`)

`tools/test_rom.py <volume>` checks, in `tools/vcsemu.py`:

| Check | What passes |
| --- | --- |
| Timer | The RIOT timer counts as the real chip does |
| Lines | Every frame on every screen is 262 lines with 192 visible |
| Menu | Up and down change song and wrap; left and right change mode; Select moves on; the menu shows the chosen song's title; fire starts SING or PLAY; Reset returns to the menu from SING and PLAY |
| SING, verses | Every verse in the song file is sung: the count of `words:` and `verse:` entries, read from the file apart from the compiler, matches the verses SING goes through |
| SING | For every song and every verse, every note is reached; at each note's start the ball is on that syllable's centre, in the right band, and the right line is showing; the picture shows the ball and the words there |
| SING, tunes | In every verse the notes start on the frames that verse's own tune gives |
| Next song | After the last verse, the menu has the next song chosen |
| PLAY, perfect | Fire at every note in the right lane scores 100% |
| PLAY, timing | Fire 4 frames early and 5 frames late still hits every note; 12 frames late hits none (tested on notes far enough from their neighbours) |
| PLAY, lanes | With the joystick centred only the middle-lane notes are hit |
| PLAY, one lane | Difficulty B: fire alone scores 100% |
| PLAY, nothing | No input scores 0%; the melody is silent and the bass plays |
| Result | Stays on screen until fire |

It also runs the ROM in the studio's 2600 checker, a separate emulator by other people, ending on each screen (title, menu, SING, PLAY, result), and checks every frame there is 262 lines. With `tools/check6502.mjs` it checks that 6502.ts reads the cartridge as the scheme it was built for, Select during SING, that the ball is on the first syllable in that emulator's picture, and that PLAY shows three lanes at difficulty A and one at B. If Stella is installed, `stella -rominfo` must read the scheme too.

It writes the screenshots to `build/<volume>/screens/`, one WAV a song to `build/<volume>/audio/` (made from the cartridge's own sound-register writes), and `timing.json`. `make preview` turns the WAVs into MP3s in `preview/<volume>/` and copies the screenshots there.

---

## 16. Volumes

| Volume | Songs | Picture | Cartridge |
| --- | --- | --- | --- |
| Christmas | Jingle Bells, We Wish You a Merry Christmas, Deck the Halls, Good King Wenceslas, Silent Night, Hark! The Herald Angels Sing, Deck the Den | A tree and star | 32K F4, about 10.6K free |
| Sea Shanties | Drunken Sailor, Spanish Ladies, Blow the Man Down, Leave Her Johnny, Shenandoah | A ship on the waves | 32K F4, about 15K free |
| Later | Western and campfire (Home on the Range, Red River Valley, Clementine, Streets of Laredo); party (Auld Lang Syne, For He's a Jolly Good Fellow, When the Saints Go Marching In); classics with words (Ode to Joy); instrumental classics and ragtime | | |

A song goes in only when both its tune and its words are in the public domain, with the source noted in the song file. Every traditional verse goes in.

Verses on the cartridges:

| Song | Verses | Notes |
| --- | --- | --- |
| Jingle Bells | 4, each with the chorus | Verses 2 and 3 share a tune of their own, verse 4 has another |
| We Wish You a Merry Christmas | 2 | See 17: the figgy-pudding verses |
| Deck the Halls | 3 | |
| Good King Wenceslas | 5 | |
| Silent Night | 3 | Young's translation has three |
| Hark! The Herald Angels Sing | 3 | |
| Deck the Den | 3 | |
| Drunken Sailor | 5 | What shall we do, the long boat, the plug, the scuppers (a tune of its own), the razor |
| Spanish Ladies | 5, each with the chorus (10 in SING) | Verse 4 has a tune of its own |
| Blow the Man Down | 8 couplets, with the chorus after the first and the last (10 in SING) | Couplets 2 and 5 share a tune of their own |
| Leave Her Johnny | 4 | The four given with the *Singing Together* tune |
| Shenandoah | 4 | Verse 4 from Whall, 1910 |


Each song's MP3, rendered from the cartridge's own sound, is kept here with its cartridge: the cartridge is the music, so this repository holds the masters. Third Voice publishes copies in a Two Voices album, one section per volume, so Switchbox Radio can play them between songs: the Christmas ones only in season, the rest all year.

---

## 17. Known limits

- **Space.** Both volumes are 32K F4 with room to spare (about 10.6K and 15K). The music engine reads tunes from another bank through `FetchMusic`, which costs about 20 cycles a byte; the checks show every frame still 262 lines. A volume larger than 32K would need a larger plain scheme, and a line list can only name 16 banks.
- **We Wish You a Merry Christmas.** The cartridge has the first verse and "Oh, bring us some figgy pudding". The other verses usually sung ("We won't go until we get some", "We all like our figgy pudding") were left out: the earliest known printing of the figgy-pudding verses is Arthur Warrell's arrangement of 1935, so their public-domain status is not certain everywhere. The second verse already on the cartridge has the same question.
- **Fitting new verses.** Verses 2 to 4 of Jingle Bells, the scuppers verse of Drunken Sailor, verse 4 of Spanish Ladies and two couplets of Blow the Man Down split or join notes of the tune to fit their words. Holds (`_`) are used where a verse has fewer syllables. Other singers may fit them differently.
- **Tuning.** A few notes sit 25 to 50 cents off, and some bass notes more than 50. That is the TIA's divider table.
- **Transcription.** Tunes and the fitting of words to notes were done from published versions and may not match the way a listener learned a song. Holds (`_`) choose which syllable is stretched over a run of notes; another singer might stretch a different one.
- **Readability.** The 12-letter lines were judged from emulator pictures. A real TV is blurrier.
- **Emulation.** `tools/vcsemu.py` is a simplified TIA. The second emulator, run by every `make test`, is the check on it.
- **Sound preview.** The WAV renderer reads the sound registers once a frame and models only the pure-tone waveforms used here.
- **NTSC only.** On a PAL console the picture rolls and the pitches shift.
