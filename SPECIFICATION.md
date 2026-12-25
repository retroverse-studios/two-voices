# Two Voices, specification

Two Voices is a series of singalong cartridges for the Atari 2600: songs everyone knows, played on the console's two sound channels, with the words on screen and a bouncing ball to follow. Each cartridge is a volume, built from one engine and its own song file. There are thirteen volumes, listed in section 16; the last three, Lullabies, Australian Bush Songs and Popular Classics, were added on 22 December 2026.

This document describes version 2 as built, 20 December 2026, with the full songs added the same day (every traditional verse, 32K cartridges), the pictures added on 21 December 2026 (scenes, patterns, a sprite library, the chooser and the title's parade; section 18), and the screens changed the same day: a menu of two rows, an options screen, LISTEN, a taller picture in SING, and three levels for PLAY (sections 3, 11 and 12). On 22 December 2026 the menu and the options screen gave way to a title that picks the mode and a start screen for each mode, and Christmas's house got falling snow (section 3). It is the reference for changing or extending the project. `README.md` covers playing and building it. Version 1 was a 4K cartridge that played six carols with a Christmas tree on screen; its music engine, song format and tuning search carried over into version 2 and are described here as they now stand.

---

## 1. Decisions

| Decision | Choice |
| --- | --- |
| Series | One engine, one song file per volume (`songs/<volume>.txt`), one ROM per volume (`build/two-voices-<volume>.bin`) |
| Volumes | Christmas (seven songs), Sea Shanties (five songs), Birthday and Party (six songs), Nursery Rhymes (nine songs), Marching (six songs and three play-along pieces), Music Hall (four songs), Around the World (nine songs, WORLD SONGS on the title), Campfire and Folk (eight songs, CAMPFIRE on the title), Hymns and Spirituals (eight songs, HYMNS on the title), Originals (six new songs, ORIGINALS on the title), Lullabies (nine songs), Australian Bush Songs (four songs, BUSH SONGS on the title) and Popular Classics (nine play-along pieces, CLASSICS on the title), all 32K |
| Cartridge | 32K (F4), eight banks of 4K. No ARM chip, no extra RAM. (Before the pictures a volume took the smallest of 8K, 16K and 32K that held it; the pictures need three banks of their own) |
| Verses | Every traditional verse of every song. A verse whose words do not fit the tune can have a tune of its own: the same notes, split or joined |
| TV | NTSC, exactly 262 lines a frame, checked in two emulators |
| Songs | Public domain only, words and tune. Our own words (Deck the Den, and the Originals to come) are CC BY 4.0. A piece can be a tune with no words, to play along with (5.5) |
| Modes | SING (words and a bouncing ball), PLAY (press fire on the beat) and LISTEN (the picture over the whole screen, the songs one after another) |
| Settings | Each mode's start screen has its own: SONG and PICTURE for SING; SONG, LEVEL and STICK for PLAY; SONG, PLAYLIST and PICTURE for LISTEN. The left difficulty switch still sets LEVEL, and acts when it is moved (section 3.3). Settings hold until the console is switched off |
| Pictures | A band at the top of the title, most of the screen in SING and all of it in LISTEN, shows the picture chosen on a start screen: a scene, a pattern, or a sprite from the library as tiles or BIG (section 18) |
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

Changed 22 December 2026: the title picks the mode, each mode has a start screen with only its own settings, and the options screen is gone. Michael found the old menu (up and down for the song, left and right for the mode, settings on a separate screen) confusing.

### 3.1 The screens

| Screen | What it shows | Sound |
| --- | --- | --- |
| Title | The picture band, TWO VOICES, the volume's name, a parade of sprites, and one row: the mode between arrows, `< SING >`, `< PLAY >` or `< LISTEN >` | The pickup and first four bars of song 1, once |
| Start screen | One for each mode. The mode's name, then its rows, one under the other. The chosen row is bright with a marker beside it. Under the rows, FIRE TO PICK when the PICTURE row is chosen and its value is a sprite | The pickup and first two bars of the chosen song, at half volume |
| Picture chooser | As before (section 18.4): the page's name, three rows of six pictures with a cursor, the name of the one under it, TILE or BIG for a sprite, FIRE TO PICK | The start screen's preview carries on |
| SING | The picture, 120 lines tall; under it two lines of words, each with a band above it for the ball | The song, verse after verse, 45 frames apart |
| LISTEN | The picture over the whole screen (188 of the 192 lines). For the first seconds of each song the picture stops 20 lines short and the song's title shows under it, a line at a time, 2 seconds a line | The song, every verse, then what PLAYLIST says |
| PLAY | The score line, three lanes of falling notes (one at EASY), the catcher. The notes' colour shows the streak; they flash red when the song is near stopping | One verse of the song; a missed note's melody is silent |
| Result | The song's title, FINISHED or STOPPED, hits, notes, percentage and longest streak, PRESS FIRE | None |

The start screens' rows:

| Mode | Rows, top to bottom |
| --- | --- |
| SING | SONG, PICTURE, START |
| PLAY | SONG, LEVEL, STICK, START |
| LISTEN | SONG, PLAYLIST, PICTURE, START |

| Row | Lines on screen | Values (left and right step through them and go round) | At power-on |
| --- | --- | --- | --- |
| SONG | SONG 3 OF 7, then the title on up to three lines | Every song on the cartridge | Song 1 |
| PICTURE | PICTURE, then the value's name, drawn into RAM from the chooser's font | AUTO, CYCLE, each of the volume's scenes, the six patterns (RAINBOW, CIRCLE OUT, CIRCLE IN, PULSE, FLASH, MAZE), then the sprites. Stepping onto the sprites chooses the first sprite as tiles, and the row shows its name; fire there opens the chooser for any sprite, TILE or BIG. SING and LISTEN share the choice | AUTO |
| LEVEL | LEVEL and its value on one line | EASY, NORMAL, HARD (section 11) | NORMAL |
| STICK | STICK and its value on one line | STEP, HOLD, CATCH (section 3.3) | STEP |
| PLAYLIST | PLAYLIST, then the value | ONE: the chosen song, then back to the start screen. ALL: from the chosen song to the last, then back. LOOP ALL: on round the whole cartridge until stopped. LOOP ONE: the chosen song again and again | LOOP ALL |
| START | START | | |

Settings are kept until the console is switched off.

### 3.2 Inputs

| Input | Title | Start screen | Chooser | SING | LISTEN | PLAY | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Up / down | | The row above or below (stops at the ends) | A row of pictures; down from the last row to TILE / BIG | | | | |
| Left / right | The mode: SING, PLAY, LISTEN, round | Change the chosen row's value (round). On SONG the preview starts again | The previous or next picture, page after page | The previous or next song, from its start (round) | The previous or next song, title first (round) | Move the catcher (STICK) | |
| Fire, pressed and let go | That mode's start screen | On PICTURE with a sprite: the chooser. On any other row: start the mode with the chosen song | Choose; back to the start screen, on PICTURE | Back to SING's start screen | Back to LISTEN's start screen | Hit the note | PLAY's start screen |
| Fire held about 2 seconds | | Back to the title | | (the press has already gone back) | (the press has already gone back) | Back to PLAY's start screen | |
| Game Select | The next mode | The next song | The start screen, next song | The next song, from its start | The next song, title first | The next song, from the start of PLAY | PLAY's start screen, next song |
| Game Reset | The title | The title | The title | The title | The title | The title | The title |
| Left difficulty | Moved to B: LEVEL is EASY. Moved to A: NORMAL. On any screen | | | | | | |

- Each push or press acts once; holding it does not repeat it.
- A fire press counts only if it started on the screen showing. The press that leaves the title, or the one that stops SING or LISTEN, does nothing on the start screen until it is let go and pressed again. The same holds in PLAY, as before.
- On a start screen fire acts when it is let go, so that a long hold can mean "back". The hold is counted from a fresh press, a step every 16 frames: at 9 steps (113 to 128 frames) it goes to the title, and letting go then does nothing.
- At the end of a song in SING, the start screen comes back with the next song chosen. In LISTEN, PLAYLIST decides: ONE and ALL go back to the start screen with the next song chosen (after the last song, song 1).
- Going back to the title keeps the song and the settings. The title always plays the start of song 1.
- The joystick can do everything the console switches do: Game Select is right in SING and LISTEN and right on the SONG row; Game Reset is fire held on a start screen; the difficulty switch is LEVEL on PLAY's start screen. The switches still work.

### 3.3 STICK and the settings byte

STEP: each new push left or right moves the catcher one lane and it stays; right from the high lane goes round to the low lane, left from the low lane to the high one; each song starts in the middle lane. HOLD: it follows the stick, left low, centre middle, right high. CATCH: it moves as at STEP, and a note in the catcher's lane plays by itself as it reaches the line; fire does not play, and fire held about 2 seconds still goes back. At EASY there is one lane and fire plays, whatever STICK says.

- The settings are one byte, `opts`: bits 0-1 LEVEL (0 EASY, 1 NORMAL, 2 HARD), bits 2-3 PLAYLIST (0 ONE, 1 ALL, 2 LOOP ALL, 3 LOOP ONE), bits 4-5 STICK (0 STEP, 1 HOLD, 2 CATCH), bit 6 the left difficulty switch as last read. A row's value is stepped with three small tables (its mask, its step, its last value), so every row goes round the same way.
- PLAY keeps its state in `oneLane`: bit 7 is EASY (one lane), bits 0-2 the catcher's lane, bits 3-6 how long fire has been held since a fresh press, in steps of 16 frames. At 9 PLAY goes to its start screen. `HOLD_STEPS` sets it.
- The switch is read by change. Each frame the program compares SWCHB bit 6 with bit 6 of `opts`; when it differs, B sets EASY and A sets NORMAL. The last change wins, the switch's or the LEVEL row's. At power-on LEVEL is NORMAL whatever the switch says.
- The start screen keeps its row (`stRow`) and its hold count (`holdS`) in the union; the PICTURE row's name uses the chooser's name buffer and drawing code (bank 3). The name is drawn two letters a frame in vertical blank. The end of a song sends the cartridge to the start screen from the music code, also in vertical blank, and sets the name up there; on that frame nothing else is done after the music, because setting up the name and drawing it in the same vertical blank made the frame too long. No new RAM: the options' row byte and the menu's band are gone.

### 3.4 LISTEN

- It starts like SING, at verse 1, with the song's title in slots 1 to 3. `lsT` counts down from 180, one every 2 frames; the line shown is slot 1 above 120, slot 2 above 60, then slot 3. When the next line is blank the count ends early, so a title of one line shows for 2 seconds, two lines for 4.
- While `lsT` is not 0 the band is 168 lines and the title line sits under it; then the band is 188 lines and the title is gone.
- Every verse plays, 45 frames apart, as in SING. At the end of the last verse PLAYLIST decides (section 3.1). LOOP ALL, ALL and LOOP ONE start their next song with its title.

### 3.5 Snow (the missiles and the ball)

A scene can have `snow: <colour>` (section 18.2). Its flakes are the two missiles and the ball, which no picture uses otherwise, so a scene with two props can still have snow. Christmas's HOUSE is the only scene with it.

- Missile 0 and missile 1 each draw a column of flakes, one flake every 8 steps of the band, so five or six a column; missile 0 repeats across the screen with player 0's copies. Missile 0 falls a step every 4 frames and missile 1 a step every 8. The ball is one flake that falls through the top 16 steps of the band (the sky above the roof) a step every 4 frames, then starts again at the top; at the house it falls into the chimney. The columns sway a pixel every 64 frames.
- Missile 0's column runs through the middle of player 0's prop (the house's lit windows, x 48 and 112), so on the prop's steps, where player 0's colour is the prop's, its flake is hidden in the window. Missile 1's column is at x 138, the ball's at x 78 (`snow: <colour> ball <x>` moves it).
- The flakes are 2 pixels wide and one step tall (3 lines in SING, 4 in LISTEN).
- Missiles take their player's colour and the ball the playfield's. So the scene kernel sets player 0's colour each step, late in the line, past the window's second copy: the prop's colour on the steps where the prop is drawn, the snow colour on the others. Player 1's prop takes the snow scene's own colour (the house's smoke is silver). The scene's empty sky rows take the snow colour, which only the ball shows.
- The scene kernel leaves its loop as soon as it passes step 0, before it reads the next step's tables: with the step at $FF those reads could cross pages, which the four cycles of the colour change no longer left room for (it made Marching's last step a line too long).
- Timing: the flakes are switched on and off in the spare line each step has in SING and LISTEN, with the "PHP to the enable registers" method: the stack pointer points at ENABL, ENAM1 and ENAM0, and PHP writes each compare's zero flag there (bit 1, the enable bit). The title's band has no spare line, so the title shows the house without snow.

---

## 4. Text

- Every line of text, titles and words alike, is drawn by the compiler as a 48 x 5 pixel picture and stored in ROM; the cartridge copies the picture to the screen. The one exception is the name of the picture under the chooser's cursor, which the cartridge draws into RAM from a copy of the same font (section 18.4): a stored line for each of about 80 names would not fit.
- On screen a line is the usual 48-pixel display: both players set to three copies close together, with vertical delay, rewritten in a 76-cycle loop. Each of the five rows is two lines tall, so a line of words is 10 lines plus 2 to set up.
- The font is proportional: most letters 3 pixels wide, M and W 5, N 4, I and punctuation 1, with a 1-pixel gap and a 3-pixel gap between words. A line holds 48 pixels, about 12 letters. Characters: A to Z, 0 to 9, `' , . ! ? - &`, `<` and `>`, and `*`, a note sign for the pieces with no words (5.5).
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
```

The pictures are in their own file, `scenes/<volume>.txt` (section 18.2). An old `picture:` block in a song file is read and ignored.

### 5.2 Songs

```
song: Silent Night
title: SILENT / NIGHT              two lines for the start screen
source: where the tune and words come from (can carry on on
  indented lines)
time: 6/8
tempo: 32                          frames per quarter note
transpose: +2                      optional: fixes the key (6.1)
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

A song can copy another's melody and chords with `tune: <title>` in place of `time`, `tempo`, `melody` and `chords` (Deck the Den uses Deck the Halls'). It takes that song's `transpose` too, unless it has its own.

Lines starting with `#`, or `#` after a space, are comments. `#` inside a token such as `F#4` is part of the note.

### 5.3 Melody

```
note     := pitch octave duration ["~" duration ...] [mark]
mark     := "+" | "-"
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
| `~q` at the start of a bar | ties the note before over the bar line: it sounds on, with no new note and no syllable (added for Marching: `F4q.~q` inside a bar, `\| ~q D5e` across one) |

A mark at the end of a note (`E4q+`, `A5h~e-`) picks the console's tone just above (`+`) or just below (`-`) the pitch, where the compiler would take the nearer of the two. It is for a note that sounds sour, chosen by ear. A note tied over a bar line carries its mark where it starts, and a rest takes none. Added 22 December 2026, with `transpose`, for songs from [Song to Atari](https://song-to-atari.retroverse.studio/). The first ten volumes use neither.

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

**Rounds.** A song with `round: <bars>` (added 21 December 2026, for Row, Row, Row Your Boat and Frere Jacques) is sung as a round. The second voice plays the tune an octave down, coming in that many bars after the first, in place of the bass. In the first verse the chords' bass plays until it comes in; in each later verse it is still finishing the verse before, so every verse of a round has a tune of its own. At the end of the last verse the second voice is cut off with the first. A round's second voice may use the lead's pure tones and range as well as the bass's, so the tuning search can put it in unison with the tune when that is better in tune.

### 5.5 Words

| Mark | Meaning |
| --- | --- |
| space | between words |
| `-` | between syllables of one word |
| `_` | holds the syllable before over one more note (`Si-_-lent`, `say _`) |
| `/` | ends a line of words |
| `\|` | a bar line. Optional; if a song uses any, it must mark every bar. It can sit inside a word (`to-\|night`) |
| word ending in `-` | the word carries on at the start of the next line, shown with a hyphen |
| word ending in `+` | the word runs into the next one: its last syllable and the next word's first are sung on one note, and the screen still shows the space (`sa-je+ ad-do` sings "je ad" on one note, as Italian joins two vowels). It cannot join across a `/` |

`words:` is the first verse; each `verse:` adds one more, sung to the melody again.

A piece with no words (a play-along piece) has `words: none`. The compiler gives it one `*` for each note, eight to a line, a new line at a bar line, so SING shows a row of note signs and the ball hops from note to note; PLAY and LISTEN work as for any song. Marching's Pack Up Your Troubles, The Stars and Stripes Forever and Colonel Bogey are played this way.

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

With `transpose:`, a whole number from -12 to +12, only that transposition is tried; the bass octave and the detune are still searched. The search takes no notice of marks on notes (5.3), so marking one never changes the song's key or detune. The report's melody errors count the marked tones.

The last term was added in version 2. A melody note more than 50 cents out sounds like a wrong note, and without it the search could accept one for a better average (We Wish You a Merry Christmas had a note 60 cents out in version 1; it is now 34 at worst).

### 6.2 Limits

| Limit | Reason |
| --- | --- |
| 1 to 9 songs a volume | One digit on the start screen |
| 255 tones | A tone is one byte |
| 255 frames a note | A duration is one byte |
| 255 melody notes in a song's first tune | PLAY counts in one byte |
| Melody notes at least 4 frames apart | PLAY's 4-frame slots (section 11) |
| Tempo divides every note length | Durations are whole frames |
| 48 pixels a line | The text display |

---

## 7. Cartridge layout

Each bank is 4K and appears at $F000 to $FFFF. Bank 0 holds the screen-drawing code; banks 1 to 3 the pictures; the last bank (the logic bank) holds the program; the bank before it starts with the music. Words fill every gap.

| Address | Every bank | Bank 0 | Bank 1 | Bank 2 | Bank 3 | Banks 4, 5 | Bank 6 (music) | Bank 7 (logic) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $F000 | Start-up stubs, `FetchByte`, `CallKernel` | | | | | | | |
| $F020 to $F089 | The text core (`TextGo`), `FetchMusic`, `PicCall`, `PicLogic` | | | | | | | |
| $F0A0 | | Kernels, then the big-digit font and the fixed lines' table | Sprite kernels and set-up, then the sprites | Scene and pattern kernels and set-up, then the scenes, mazes and patterns' tables | The chooser's controls, then its items, names and letters | Words | The music: every tune's two streams | Program, music engine, PLAY, the tables |
| after that | | Words | Words | Words | Words | Words | Words | Words |
| $FFF4 to $FFFB | Hotspots | | | | | | | |
| $FFFC to $FFFF | Reset and IRQ vectors | | | | | | | |

Data ends at $FFF4.

- `src/common.inc` is the same in every bank, at the same addresses. Code there can switch bank in the middle and carry on at the next instruction in the other bank. The kernel in bank 0 calls `TextGo`, which switches to the bank holding the line's picture, draws the line, and switches back to bank 0 before it returns.
- `FetchMusic` reads one byte of a tune for the music engine: it switches to the bank in `mBank`, reads `(tmp),y`, and switches back to the logic bank. Each verse's tables give its tune's bank and the addresses of its two streams, so no bank number is fixed in the code.
- A line of words is 30 bytes (six 8-pixel columns of 5 rows, bottom row first) and never crosses a page, so the drawing loop takes the same time on every line. Since 22 December 2026 a line can start inside the blank bytes at the end of the line before it, when its own first bytes are blank: a short line centred on the screen has two blank columns at each end, so it shares 10 bytes with each neighbour. The compiler takes next the line that shares the most with the one before, and still keeps every line within a page.
- A song's words stream (one byte a note), its line list and its lanes are packed into the space left at the ends of pages.
- Every piece of data is found through a bank number and an address in a table (titles, words, line lists, lanes, tunes). A line list gives a line's bank in 4 bits, so a volume's words can reach 16 banks of 4K (64K).

### 7.1 The build (`tools/build.py`)

1. A dry run assembles the program with the data in a dummy place, to measure how long the kernels, the shared tables, the common code and the program are.
2. `tools/picc.py` lays the pictures out after the picture banks' code (keeping every table a kernel reads within one page), then the compiler places the music, then the words, into the free ranges of the 32K layout.
3. The real build assembles one source per bank (`build/<volume>/bank<N>_main.asm`) with dasm, or `tools/asm2600.py` if dasm is missing.
4. Checks: no text line crosses a page, and no timed loop (text, PLAY's field and lanes, placing the players, the chooser's grid, the scene and pattern loops) crosses a page; the code and data ends match between the two passes; the common code is identical in every bank and ends before $F0A0; the cartridge has the bank-switching signature Stella uses to recognise F8, and no bytes that Stella or 6502.ts would take for another type (E0, 3F, UA at 8K; E7 at 16K; F4SC, 3E, 3F, CTY, DPC+, CDF at 32K).
5. Output: `build/two-voices-<volume>.bin`, `build/two-voices-<volume>.md` (the report), and `build/<volume>/` (generated sources, symbols, `meta.json`).

---

## 8. Frame

Every frame is exactly 262 lines.

| Part | Lines | Timed by | Work |
| --- | --- | --- | --- |
| Vertical sync | 3 | `STA WSYNC` x 3 | |
| Vertical blank | 37 | RIOT `TIM64T` = 44 | Music, PLAY's lead reader, the ball, setting up the picture band and the parade (in their banks), placing the players and the ball |
| Picture | 192 | The kernel | Display only |
| Overscan | 30 | RIOT `TIM64T` = 35 | Controls (the chooser's in bank 3, which also draws two letters of a name a frame), judging PLAY, the score |

The RIOT timer drops its first count straight after it is set, so a wait of N counts of 64 cycles ends after (N - 1) x 64 cycles. 44 and 35 were measured: 262 lines in both emulators.

---

## 9. Display (`src/display.asm`)

The kernel for each screen is a list of sections. Each section is called early in a line, uses a fixed number of lines, and returns early in a later line. A screen's sections add up to exactly 192 lines.

| Section | Lines | What it draws |
| --- | --- | --- |
| `Blank` | Y | Background only |
| `PicBand` | band + 8 (88 on the title, 128 in SING) | The picture band, drawn by a kernel in bank 1 or 2 (`PicCall`), then `RepoText` |
| `Parade` | PARADE_H + 14 (46) | The title's parade (bank 1), then `RepoText` |
| `Repo` | 4 | Moves both players; each gets a line of its own, so any x takes the same time |
| `RepoText` | 6 | Puts the players, playfield and ball back as the text expects |
| The chooser's grid row | 39 | Six sprites (bank 1, `KGrid`), then the cursor |
| `Text`, `TextC` | 12 | One line of text in a colour |
| `Wide` | 12 | Six big digits |
| `Band` | 17 | The band above a line of words, with the ball in it if it is there |
| `Field` | LEAD + 1 | PLAY's falling notes |
| `Lanes` | Y + 1 | Lane markers |
| `Catcher` | 7 | The catcher's lane (`oneLane` bits 0-2); bright for a moment after a hit |
| A start screen's row | 13, or 25 for PICTURE and PLAYLIST, 49 for SONG | A line before it sets the colour: bright, with the marker (the ball) beside it, if it is the chosen row. PICTURE's name is text slot 12, drawn in RAM |
| `BallSing` | 3 | SING: puts the ball back over the words after the band has used it for snow |

The screens changed on 21 December 2026, in lines from the top:

| Screen | Lines |
| --- | --- |
| Title | The band (80 + 8), the names, the parade, 4, the mode between arrows (12), the rest blank |
| A start screen | 1, 5, a blank to centre it (`StartTop`), the heading (12), 6, each row and a gap of 4, 1, FIRE TO PICK or blank (12), the rest blank (`StartRest`) |
| SING | 2, the band (120 + 8), `BallSing` (3), then twice the ball's band (17) and a line of words (12), 1 |
| LISTEN, title showing | 1, the band (168 + 2), `RepoText` (6), the title line (12), 3 |
| LISTEN | 1, the band (188 + 2), 1 |
| Result | As before, with FINISHED or STOPPED (12) under the title |

The first line of LISTEN is blank because the way from the start of the frame into the band's kernel takes longer than one line.

The scene and pattern kernels draw a band in steps of 2 lines, each followed by 0, 1 or 2 idle lines (`BtSteps` and `BtIdle` in `src/scenes.asm`, by the band's kind `bandT`):

| Band | Steps | Lines a step | Lines |
| --- | --- | --- | --- |
| Title | 40 | 2 | 80 |
| SING | 40 | 3 | 120 |
| LISTEN, title showing | 42 | 4 | 168 |
| LISTEN | 47 | 4 | 188 |

A map gives each step its scene row (20 rows, two steps a row) or pattern row. LISTEN's map (`RowMapL`) has five more steps of the bottom row and two of the top: with the title showing, the band starts five steps in, so the ground grows by 20 lines when the title goes. The patterns' maps (`FoldMapL`, `FoldMapT`, `FoldMapM`) keep each pattern centred in its band. The props' offsets move with the map (`BtAdj`). Tiles and BIG sprites take their lines a row from tables by band (`TileLin`; `BigRep`, `BigLin` and `BigTop` for heights of 1 to 16 rows).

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
| `quiet` | 1 = half volume (the start screens' preview) |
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

Each verse starts its own tune: `StartVerse` loads `VMusB`, `VMelL/H` and `VBasL/H` for the verse. The title, the start screens' preview and PLAY use the song's first verse.

---

## 11. PLAY

- The compiler gives each melody note a lane, 2 bits a note, four to a byte.
- Time is counted in 4-frame slots. `rows[s]` (32 slots, a ring) holds the lane bits of the notes due in slot s.
- A second reader of the melody (the lead) runs 112 frames (`LEAD`) ahead of the music and puts each note into its slot. The music starts after a count-in of 112 frames, so the first notes fall from the top.
- The field is 112 lines tall. The line d lines above the hit line shows the notes due d frames from now, so a note falls one line a frame.
- Fire looks for a note in the catcher's lane. `PlayLane` sets the lane each frame before fire is judged: at HOLD from where the stick points (left = low, centre = middle, right = high), at STEP by one lane for each new push left or right. At EASY and NORMAL it looks in the four slots from 6 frames ago onwards (`JEarly`, `JSlots`); at HARD in three slots from 4 frames ago. The tests measure the window on notes with no other note within 20 frames: at NORMAL a press from 6 frames early to 9 late hits; at HARD from 4 early to 7 late. At CATCH (not at EASY) fire is not judged; instead, every frame, the slot from 2 frames ago is checked in the catcher's lane (`JudgeX` with the fourth entry of `JEarly` and `JSlots`), so a note plays 2 frames after it reaches the line, the middle of NORMAL's window. A hit clears the note, adds to hits and streak, sets the misses in a row (`missRun`) to 0, and flashes the catcher.
- A note still there 10 frames after its slot started is a miss: the streak goes to 0 and `missRun` goes up by one. If a melody note starts and its slot was not hit, `mute` silences the melody for that note; the bass plays on.
- At NORMAL the song stops after 10 misses in a row, at HARD after 5 (`StopAt`), and the result shows STOPPED. EASY never stops early. A song played to the end shows FINISHED.
- From 3 misses before the limit (7 at NORMAL, 2 at HARD; `WarnAt`) the notes flash: red ($46) for 8 frames, their own colour for 8.
- The notes' colour shows the streak: white ($0E) from 0, yellow ($1E) from 10, orange ($2C) from 20, red ($44) from 30, purple ($58) from 40 on (`StreakCol`). A miss sets the streak to 0, so they go white again. `NoteColour` works it out last in vertical blank.
- EASY puts every note in the middle lane, and fire alone hits.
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

The picture, 120 lines tall, then two places for words. (The dim title line that used to sit under them is gone, to give the picture the room.) The line being sung is bright (`words` colour); the next line is dim (`next`). When the first syllable of a new line is sung, that place becomes the bright one and the other place loads the line after.

### 12.3 The ball

- The 2600's ball object, 4 pixels wide and 4 lines tall, in the 16-line band above the line being sung, in the volume's `ball` colour.
- It sits on the syllable being sung. In the last frames before the next syllable (up to 16) it hops to it along an arc 10 lines high, landing as that note starts. A hop to the next line arcs from one band to the other.
- A held syllable (`_`) makes a small hop in place.
- The ball's x for a syllable centre c is `TEXTX - 1 + c`: the ball shows one pixel left of a player given the same x, measured in both emulators.

---

## 13. RAM

The 128 bytes hold the music engine, control, the kernel's pointers and scratch, and a 55-byte area shared by the screens, because the screens never run at once. Variables end at $F0 (the first free byte), leaving 16 bytes for the stack; the deepest the stack goes in the tests is $F3, and `make test` checks it never reaches the variables. `src/ram.inc` lists every byte. The pictures added three bytes of their own: `picSel` (the chosen picture), `beat` (frames since a melody note started) and `frameHi` (a slow clock); everything else they use is shared (section 18.6).

The changes of 21 December 2026 added one byte of its own, `opts` (section 3.3). The rest is shared: in the screen area, `stRow` and `holdS` (the start screen's row and fire's hold count, since 22 December 2026, in place of the options' line), `resLine` (FINISHED or STOPPED), `rmp` (2 bytes, the band's map), `lsT` (LISTEN's title clock), `bandT` (the band's kind) and `missRun` (misses in a row); in the kernels' scratch, `idle` (the band's idle lines a step), `ScAdj` (the props' offset) and `fieldCol` (the notes' colour this frame). The snow (22 December 2026) uses eight bytes of the picture block, which only the scene kernel's set-up uses at other times, and saves the stack pointer there while the scene kernel points it at the enable registers.

---

## 14. Toolchain

| Tool | Role |
| --- | --- |
| dasm | The assembler |
| `tools/asm2600.py` | Fallback assembler for the dasm subset used, run inside the build. Its ROM matches dasm's byte for byte: names are case-sensitive, unused bytes are $FF, and the gaps of `align` and `ds` are zeros |
| `tools/mix.py` | A cartridge of up to nine songs chosen from any volumes, or brought as song files (`--own`), with one volume's pictures (`build/mix/`); `--kit` writes the Build your own page's files and measures each song's size |
| `tools/songc.py` | Song compiler: parsing, bass, tuning, text, words, lanes, layout |
| `tools/spritec.py` | Reads the sprite library (`sprites/*.txt`) and draws its contact sheet (`make sheet`: `preview/sprites.png`) |
| `tools/picc.py` | Picture compiler: a volume's sprites, scenes, mazes, patterns' tables, the chooser's items and pages, the parades |
| `tools/build.py` | Two-pass build of one volume: `python3 tools/build.py <volume>` |
| `tools/m6502.py` | Opcode and cycle table shared by the assembler and the emulator |
| `tools/vcsemu.py` | The project's test emulation: 6502 with cycle counts, RIOT timer, F8, F6 and F4 banks, inputs, a TIA picture of the players (copies, sizes, vertical delay, reflection), ball and playfield, sound, and the deepest stack byte used |
| `tools/test_rom.py` | The checks (section 15), screenshots and sound |
| `tools/check6502.mjs` | Runs a ROM in the studio's 2600 checker (the 6502.ts emulator) with scripted buttons and difficulty switch, for screenshots and line counts |
| `tools/font_compare.py` | The narrow and wide font compared, as a picture |
| `Makefile` | `make`, `make test`, `make preview`, `make stella`; `VOLUMES=` and `VOL=` choose volumes |

Source code uses only global labels, so it assembles the same with both assemblers. Names are case-sensitive in both: the variable `parade` and the routine `Parade` are two names.

---

## 15. Checks (`make test`)

`tools/test_rom.py <volume>` checks, in `tools/vcsemu.py`:

| Check | What passes |
| --- | --- |
| Timer | The RIOT timer counts as the real chip does |
| Lines | Every frame on every screen is 262 lines with 192 visible |
| Title | At power-on the title, mode SING, with a tune; the mode row is drawn at the bottom; right and left step SING, PLAY, LISTEN round both ways with only that mode's row drawn; up and down change nothing; Select steps the mode; fire goes to each mode's start screen, heading at the top, on SONG; Reset from each start screen returns to the title with the mode kept; the title keeps the chosen song and plays its tune at full volume |
| Start screens | At power-on LEVEL NORMAL, PLAYLIST LOOP ALL, STICK STEP, PICTURE AUTO. On each mode's start screen: its rows drawn in order with the song's number and title, the marker beside the chosen row only, FIRE TO PICK only on PICTURE holding a sprite; the first bars play quietly; up and down move the marker and stop at the ends; on SONG right and left change the song round both ways and Select picks the next; LEVEL, STICK and PLAYLIST step through every value round both ways, each value's line drawn; PICTURE steps through AUTO, CYCLE, the scenes, the patterns and the sprites (the first sprite) and round, each name drawn, and is shared by SING and LISTEN. Fire on every row starts the mode when it is let go, not while held; on PICTURE with a sprite it opens the chooser, where Select goes back with the next song. Fire held from a fresh press goes to the title after 105 to 135 frames and starts nothing when let go; held 100 frames and let go, it starts the mode; fire held over from the title does nothing |
| Left difficulty switch | Power-on at B or A: NORMAL. PLAY's start screen sets HARD with the switch at B; moving it to A sets NORMAL (and the screen shows it), to B EASY, and it stays EASY; HARD set again, the switch not moved leaves it; moving it sets NORMAL; PLAY at NORMAL has three lanes; the switch moved to B during PLAY and Select: the next song plays at EASY, one lane |
| CYCLE | CYCLE is item 1, on the first page beside AUTO, with its name drawn, and fire chooses it and goes back to the start screen; on the PICTURE row it sits between AUTO and the first scene; its list is the scenes, the patterns and up to six sprites, every CYCSTEP-th, tiles and BIG by turns; in LISTEN each value of frameHi / 4 shows its picture, round again after the last; in real time the picture changes once as frameHi steps, and goes back to the first when frameHi wraps; over 1100 untouched frames it changes once, at frame 1024; SING and the title show a scene, a pattern, tiles and BIG as frameHi steps; AUTO, a chosen scene, pattern and BIG sprite stay the same whatever frameHi says; every frame 262 lines, and the studio's checker runs LISTEN with CYCLE for 1200 frames, past the first change |
| Chooser | Fire on PICTURE with the sprites opens it at the first sprite with the name drawn; RIGHT steps through every picture on every page and round, each with its page, place and name drawn letter for letter as the compiler would draw it; LEFT to AUTO and from AUTO to the last; fire on a scene chooses it and goes back to the start screen on PICTURE, with its name, and SING shows it; it opens again at the chosen sprite; DOWN to the TILE / BIG line, RIGHT, UP and back, fire: back on PICTURE with the name and FIRE TO PICK, and SING shows the sprite BIG |
| Snow | The scenes without snow and the patterns switch no missile on, in SING and LISTEN; the title with the snowy scene has no snow; in SING and LISTEN missile 0's flakes move down a step every 4 frames and missile 1's every 8, every line of the 8-step round reached, the ball's flake moves near the top, and flakes of the snow's colour are drawn at missile 0's place; every frame 262 lines |
| Every picture | Every scene, pattern and sprite (as tiles and BIG) on the title, in SING, and in LISTEN with the title and without: every frame 262 lines with 192 visible |
| Parades | Each of the volume's parades sets up its own sprites and moves |
| SING's picture | The band is 120 lines: the playfield is written down to its last line; the words are under it; the title is not on the screen |
| LISTEN | The song with the longest title: the band is 168 lines and the title's lines show under it in turn, 120 frames each; then the title is gone and the picture is written to the last lines of the screen. A one-line title shows for 120 frames. PLAYLIST ONE: every verse plays, then the start screen with the next song. ONE from song 1 or the last goes to the start screen with the next song (song 1 after the last); ALL from song 1 plays song 2 and from the last goes to the start screen with song 1; LOOP ALL from song 1 plays song 2, and from the last song song 1, title first; LOOP ONE plays the same song again, title first. Select plays the next song, title first; fire goes to the start screen |
| Stack | Over every run, the stack never reaches the variables |
| SING, verses | Every verse in the song file is sung: the count of `words:` and `verse:` entries, read from the file apart from the compiler, matches the verses SING goes through |
| SING | For every song and every verse, every note is reached; at each note's start the ball is on that syllable's centre, in the right band, and the right line is showing; the picture shows the ball and the words there |
| SING, tunes | In every verse the notes start on the frames that verse's own tune gives |
| Next song | After the last verse, SING's start screen has the next song chosen |
| PLAY, perfect | At STEP, one push left or right 3 frames before each note whose lane differs from the last, and fire at every note, scores 100%; the result says FINISHED. At HOLD, the stick held to each note's lane and fire scores 100%. At CATCH, on every song, one push left or right as each note starts whose lane differs from the last, and no fire, scores 100% |
| Controls | STEP: PLAY starts in the middle lane; right and left, each held 30 frames, move one lane and do not repeat, the catcher stays when let go, and both go round (high to low, low to high). HOLD: right high, centre middle, left low, middle when let go. CATCH: the catcher moves as at STEP; with it left in the middle, with or without fire on every note, only the middle lane's notes play; fire pressed every 5 frames changes nothing; a note whose lane the catcher is not moved to is missed; at EASY, fire on every note scores 100% and no fire scores nothing; fire held goes to PLAY's start screen after 105 to 135 frames. EASY: the stick does not move the one lane. PLAY: twelve short presses and fire held 60 and 100 frames keep playing; fire held from a fresh press goes to PLAY's start screen after 105 to 135 frames, and the start screen does not act on it; Select plays the next song from its start; Reset goes to the title. The result: fire goes to PLAY's start screen with the same song and does not start it; Select goes there with the next song. SING and LISTEN: a press of fire goes to the start screen once, and held it stays there; right, left, and left on song 1, each held 40 frames, start the next, previous and last song once; right on the last song gives song 1; up and down change nothing; Select plays the next song; Reset goes to the title with the song and mode kept. The studio's checker plays PLAY with pushes and fire held to the start screen, and PLAY at CATCH with pushes and fire: 262 lines |
| PLAY, windows | On up to 8 notes that start at the start of a 4-frame slot, with no other note within 20 frames, no two of them next to each other, played off time while the rest are played on time: NORMAL hits 5 frames early and 8 late and misses 8 early and 11 late; HARD hits 3 early and 6 late and misses 6 early and 9 late |
| PLAY, lanes | With the joystick centred only the middle-lane notes are hit (or, where the song has 10 or more notes in a row outside the middle lane, it stops there) |
| PLAY, EASY | Fire alone scores 100% |
| PLAY, misses in a row | No input: NORMAL stops after 10 misses and HARD after 5, before the song's end, and the result says STOPPED; the notes flash from 7 (NORMAL) and 2 (HARD) misses in a row and not before. EASY plays to the end, scores 0%, says FINISHED and never flashes; the melody is silent and the bass plays |
| PLAY, colours | The notes take the streak's colour every frame; after a miss they are white again. On the volume's longest song played perfectly they go white, yellow, orange, red and purple |
| Result | Stays on screen until fire |

It also runs the ROM in the studio's 2600 checker, a separate emulator by other people, ending on each screen (the title, the three start screens, fire held on a start screen, SING, LISTEN with the title and without, PLAY, PLAY at HARD with no input to the result, the result, the chooser, SING and LISTEN each with a scene, the rainbow, the maze, the flash and a sprite as tiles chosen on the PICTURE row, and a sprite BIG chosen in the chooser, and SING and LISTEN with snow where a volume has it), and checks every frame there is 262 lines. With `tools/check6502.mjs` it checks that 6502.ts reads the cartridge as the scheme it was built for, Select and Reset during SING, that the ball is on the first syllable in that emulator's picture, and the left difficulty switch: at A or B from power-on PLAY has three lanes; moved to B, one; moved A, B, then A, three (`--flip`). If Stella is installed, `stella -rominfo` must read the scheme too.

It writes the screenshots to `build/<volume>/screens/`, one WAV a song to `build/<volume>/audio/` (made from the cartridge's own sound-register writes), and `timing.json`. `make preview` turns the WAVs into MP3s in `preview/<volume>/` and copies the screenshots there.

---

## 16. Volumes

| Volume | Songs | Scenes | Cartridge |
| --- | --- | --- | --- |
| Christmas | Jingle Bells, We Wish You a Merry Christmas, Deck the Halls, Good King Wenceslas, Silent Night, Hark! The Herald Angels Sing, Deck the Den | Tree, log fire, snowman, house, Santa | 32K F4, about 1,150 bytes free (see the build report) |
| Sea Shanties | Drunken Sailor, Spanish Ladies, Blow the Man Down, Leave Her Johnny, Shenandoah | Ship, lighthouse | 32K F4, about 4,650 bytes free (see the build report) |
| Birthday and Party (Party Songs) | Happy Birthday to You, For He's a Jolly Good Fellow, Auld Lang Syne, Pop Goes the Weasel, Here We Go Round the Mulberry Bush, When the Saints Go Marching In | Cake, party, fireworks | 32K F4, about 8,400 bytes free (see the build report) |
| Nursery Rhymes (Nursery) | Twinkle Twinkle Little Star, Mary Had a Little Lamb, Row Row Row Your Boat, Hickory Dickory Dock, Frere Jacques, Old MacDonald Had a Farm, London Bridge Is Falling Down, Humpty Dumpty, Baa Baa Black Sheep | Night, farm, river, clock | 32K F4, about 5,200 bytes free (see the build report) |
| Marching | When Johnny Comes Marching Home, The Grand Old Duke of York, The British Grenadiers, Yankee Doodle, It's a Long Way to Tipperary, Over There; play-along pieces with no words: Pack Up Your Troubles, The Stars and Stripes Forever, Colonel Bogey | Parade, hill, bandstand, flags | 32K F4, about 1,800 bytes free (see the build report) |
| Music Hall | Daisy Bell, Oh! I Do Like to Be Beside the Seaside, In the Good Old Summer Time, Waiting at the Church | Stage, pier, bicycle | 32K F4, about 3,200 bytes free (see the build report) |
| Around the World (World Songs) | Sur le Pont d'Avignon, Funiculì Funiculà, Sakura Sakura, Alouette, Molly Malone, Muss i denn, Santa Lucia, La Cucaracha, Loch Lomond, each in its own language in plain capitals | Bridge, Vesuvius, cherry tree, world, Dublin | 32K F4, about 1,300 bytes free (see the build report) |
| Campfire and Folk (Campfire) | Clementine, Home on the Range, Low Bridge (the Erie Canal), On Top of Old Smoky, Red River Valley, Down in the Valley, This Old Man, She'll Be Coming Round the Mountain | Campfire, prairie, canal, mountain | 32K F4, about 900 bytes free (see the build report) |
| Hymns and Spirituals (Hymns) | Amazing Grace, All Things Bright and Beautiful, Michael Row the Boat Ashore, Swing Low Sweet Chariot, Abide with Me, Go Tell It on the Mountain, Down by the Riverside, The Battle Hymn of the Republic | Window, sunrise, riverside, chariot | 32K F4, about 1,150 bytes free (see the build report) |
| Originals | The Odd Sock, Rain on the Roof (a round), Pass It On, Toast It Slow, Sleepy House, The Tidy-Up March: words and tunes by RetroVerse Studios, CC BY 4.0 | Home, rain, party, campfire, bedtime | 32K F4, about 8,500 bytes free (see the build report) |
| Lullabies | Brahms' Lullaby, Rock-a-bye Baby, All Through the Night, Sweet and Low, Golden Slumbers, Sleep Baby Sleep, Bye Baby Bunting, Fais dodo (in French), Lavender's Blue | Night sky, tree top, cradle, moonlit sea, bedtime | 32K F4, about 7,600 bytes free (see the build report) |
| Australian Bush Songs (Bush Songs) | Waltzing Matilda, Click Go the Shears (the 1891 words), Botany Bay, Bound for South Australia | Billabong, shearing shed, campfire, outback | 32K F4, about 3,600 bytes free (see the build report) |
| Popular Classics (Classics) | Play-along pieces with no words: Ode to Joy, Für Elise, The Blue Danube, Can-Can, Morning, The Entertainer, Eine kleine Nachtmusik, In the Hall of the Mountain King, William Tell Overture | Concert, piano, ballroom, opera house | 32K F4, about 11,950 bytes free, but the music bank has 380 (see the build report) |
| Later | Western and campfire (Streets of Laredo, The Fox); classics with words (Ode to Joy, the Toreador Song) | | |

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
| Happy Birthday to You | 1 | The name is shown as <NAME>, held over two notes |
| For He's a Jolly Good Fellow | 2 | The British form ("and so say all of us"), then the American ("which nobody can deny", a tune of its own) |
| Auld Lang Syne | 5, each with the chorus | Burns's five verses; verses 2 and 5 share a tune of their own, verse 3 has another |
| Pop Goes the Weasel | 5 | Tuppenny rice, City Road, every night, spool of thread, cobbler's bench; verses 3 to 5 each have a tune of their own |
| Here We Go Round the Mulberry Bush | 6 | The bush, then Halliwell's five (wash, dry, mend, the gentlemen, the ladies); the gentlemen have a tune of their own |
| When the Saints Go Marching In | 6 | The refrain, four Winsett verses (the sun verse has a tune of its own), the refrain again |
| Twinkle, Twinkle, Little Star | 5 | Jane Taylor's five; each ends by singing its first two lines again. Verses 3 and 4 have tunes of their own |
| Mary Had a Little Lamb | 12 | Hale's three stanzas, two lines to a verse. Verse 1 has the plain tune; the others split its first note |
| Row, Row, Row Your Boat | 3 | The same words three times, as a round |
| Hickory Dickory Dock | 1 | |
| Frere Jacques | 2 | French, then English, as a round |
| Old MacDonald Had a Farm | 6 | Dogs, hens, ducks, cows, pigs and cats, as in 1917 |
| London Bridge Is Falling Down | 11 | Falling down, then building it up until "stone so strong"; four tunes in all |
| Humpty Dumpty | 1 | |
| Baa, Baa, Black Sheep | 1 | |
| When Johnny Comes Marching Home | 4 | Gilmore's four, as in the *Army Song Book*, 1918 |
| The Grand Old Duke of York | 1 | The whole rhyme, sung to the tune twice; a few notes are split to fit the words |
| The British Grenadiers | 2 | The first verse and the siege verse |
| Yankee Doodle | 7, each with the chorus | "Yankee Doodle came to town", then six of the camp ballad's. The verses that start on "And" or "But" have the pickup note; the last splits a note for "moth-er". Four tunes in all |
| It's a Long Way to Tipperary | 3, each with the chorus | |
| Over There | 1, with the chorus | Verse 2 left out (SOURCES.md) |
| Pack Up Your Troubles | Play-along | The refrain, twice, no words |
| The Stars and Stripes Forever | Play-along | The trio, no words |
| Colonel Bogey | Play-along | The first strain, no words; its second half an octave lower |
| Daisy Bell | 3, each with the chorus | All three of the 1892 print's verses |
| Oh! I Do Like to Be Beside the Seaside | 2, each with the chorus | Verses 1 and 3 (William Sykes the burglar); verse 3 has a tune of its own, adding a note in bar 12 and splitting one in bar 16. Verse 2 left out (SOURCES.md) |
| In the Good Old Summer Time | 2, each with the chorus | Both of the 1902 print's verses |
| Waiting at the Church | 2, each with the chorus | Verses 1 and 3; verse 3 has a tune of its own, splitting a note in bars 10 and 14. Verse 2 left out (SOURCES.md) |
| Brahms' Lullaby | 2 | Both of the 1915 print's English verses |
| Rock-a-bye, Baby | 2 | "Rock-a-bye, baby", then "Hush-a-bye, baby", as printed |
| All Through the Night | 2 | Boulton's two verses |
| Sweet and Low | 2 | Tennyson's two; verse 2 has a tune of its own, splitting three held notes |
| Golden Slumbers | 2 | Both verses as the 1918 print gives them |
| Sleep, Baby, Sleep | 2 | Verse 3 left out (SOURCES.md) |
| Bye, Baby Bunting | 1 | The one verse printed |
| Fais dodo | 4 | Weckerlin's three versions: Colin, Virginie, and two Pierrot verses. Verse 1 has a tune of its own, splitting one note |
| Lavender's Blue | 3 | All three of Crane's verses |
| Waltzing Matilda | 4 | All four, each with the chorus; verses 3 and 4 have tunes of their own, splitting or joining notes |
| Click Go the Shears | 5 | Eight of the 1891 print's eleven stanzas, as verse and chorus pairs (SOURCES.md); every verse has a tune of its own |
| Botany Bay | 5 | All five, each with the refrain; the "Whistle" bars left out |
| Bound for South Australia | 8 | The chorus, then eight couplets, each with the answers; five couplets left out (SOURCES.md) |
| Ode to Joy | None (play-along) | The theme with its repeat, twice |
| Für Elise | None (play-along) | A A B A B A, as printed |
| The Blue Danube | None (play-along) | First waltz, second strain, first waltz |
| Can-Can | None (play-along) | The tune twice |
| Morning | None (play-along) | Bars 1 to 8 |
| The Entertainer | None (play-along) | Introduction and the first strain, twice |
| Eine kleine Nachtmusik | None (play-along) | Bars 1 to 10 |
| In the Hall of the Mountain King | None (play-along) | Bars 1 to 24, at one tempo |
| William Tell Overture | None (play-along) | The galop's first strain, twice |


Each song's MP3, rendered from the cartridge's own sound, is kept here with its cartridge: the cartridge is the music, so this repository holds the masters. Third Voice publishes copies in a Two Voices album, one section per volume, so Switchbox Radio can play them between songs: the Christmas ones only in season, the rest all year.

---

## 17. Known limits

- **Space.** All six volumes are 32K F4. The pictures took most of Christmas's spare room, and the options, LISTEN and the taller bands about 1,100 bytes more on each volume, STICK with the joystick's switch controls about 200 more, and CATCH about 90 more: Christmas had about 340 bytes left. On 22 December 2026 the start screens and the snow cost about 400 bytes of code, and the compiler began to let each line of text start inside the blank columns at the end of the line before it, which gave back more than that on every volume: Christmas now has about 1,150 bytes left and Campfire, the fullest, about 900. The build report gives what is left. The music engine reads tunes from another bank through `FetchMusic`, which costs about 20 cycles a byte; the checks show every frame still 262 lines. A volume larger than 32K would need a larger plain scheme, and a line list can only name 16 banks.
- **We Wish You a Merry Christmas.** The cartridge has the first verse and "Oh, bring us some figgy pudding". The other verses usually sung ("We won't go until we get some", "We all like our figgy pudding") were left out: the earliest known printing of the figgy-pudding verses is Arthur Warrell's arrangement of 1935, so their public-domain status is not certain everywhere. The second verse already on the cartridge has the same question.
- **Fitting new verses.** Verses 2 to 4 of Jingle Bells, the scuppers verse of Drunken Sailor, verse 4 of Spanish Ladies, two couplets of Blow the Man Down, and the verses with tunes of their own on Party Songs and Nursery (section 16) split or join notes of the tune to fit their words. Holds (`_`) are used where a verse has fewer syllables. Other singers may fit them differently.
- **Tuning.** A few notes sit 25 to 50 cents off, and some bass notes more than 50. That is the TIA's divider table.
- **Transcription.** Tunes and the fitting of words to notes were done from published versions and may not match the way a listener learned a song. Holds (`_`) choose which syllable is stretched over a run of notes; another singer might stretch a different one.
- **Readability.** The 12-letter lines were judged from emulator pictures. A real TV is blurrier.
- **Emulation.** `tools/vcsemu.py` is a simplified TIA. The second emulator, run by every `make test`, is the check on it.
- **Sound preview.** The WAV renderer reads the sound registers once a frame and models only the pure-tone waveforms used here.
- **NTSC only.** On a PAL console the picture rolls and the pitches shift.

---

## 18. Pictures

Added 21 December 2026. The band at the top of the title, most of the screen in SING and the whole screen in LISTEN shows a picture the player chooses. The title also has a parade of sprites under its name.

### 18.1 The sprite library (`sprites/*.txt`)

The library holds 310 sprites in 27 files; `make sheet` draws them all in `preview/sprites.png`. A volume's cartridge holds the ones its scene file names (section 18.2): Christmas 53, Sea Shanties 70, Party Songs 62, Nursery 36, Marching 34, Music Hall 30, World Songs 32, Campfire 32, Hymns 32, Originals 31, Lullabies 34, Bush Songs 33, Classics 35. The whole library does not fit in one bank.

```
sprite: reindeer      an id, unique in the library
name: REINDEER        its name on the chooser: A to Z, 0 to 9, space and ' . ! ? - &; 48 pixels at most
tags: christmas       one or more of christmas halloween sea party birthday nursery marching music-hall world folk hymns lullaby bush classics home general arcade games icon scene
from: drawn for Two Voices      or the game it came from (SOURCES.md, Pictures)
colour: brown         a colour name or $xx, for rows that name none
frame:                up to 16 rows of 8 characters, X or ., each with a colour if it differs
  ...
frame:                an optional second frame, the same height
  ...
end
```

On the cartridge a frame is a 16-byte slot (bottom row first, padded with zeros, slots 16-aligned so a kernel's reads never cross a page) and a sprite has one column of colours, its own rows only. Columns that are the same as part of another are stored once.

### 18.2 A volume's pictures (`scenes/<volume>.txt`)

The comments at the top of `scenes/christmas.txt` give the format. It names the sprites (by tag or id), the title's parades and the scenes. A scene is 20 rows of 20 playfield cells (mirrored), drawn two lines a row in the title's band, three in SING's and four in LISTEN's, with up to eight frames, up to four colour lists, a background colour and up to two sprites over it ("props"). Frames and colour lists take turns by a rule: still, with the melody's note, every 8, 16 or 32 frames, or flicker (both note and time). A prop can drift right, fall and repeat (snow) and swap its two frames. A scene can also have `snow: <colour> [ball <x>]`: flakes drawn with the missiles and the ball (section 3.5).

| Volume | Scenes |
| --- | --- |
| Christmas | Tree (lights follow the melody, snow), log fire (flames and colours flicker with the music, a stocking), snowman in falling snow, house in snow (lit window, chimney smoke), Santa (snow) |
| Sea Shanties | Ship (rocks on the waves, gulls fly past), lighthouse (waves roll, the lamp follows the melody, a ship sails past) |
| Party Songs | Cake (the candle flames flicker with the music, balloons drift, confetti falls), party (a table with presents under swaying bunting, party hats, balloons), fireworks (bursts over a town at night, their colours follow the melody) |
| Nursery | Night (stars twinkle with the melody, a full moon, a lamb walks the hills), farm (a barn and fence, clouds drift, black sheep walk past, a hen), river (a stone bridge, the water shimmers, a rowing boat and ducks), clock (a clock tower on a brick wall, its hands tick with the tune, a mouse runs down it, Humpty Dumpty on the wall) |
| Marching | Parade (a street of houses under bunting that changes colour with the tune; a drum major leads three guardsmen past), hill (a green hill with a flag on top, clouds drift, soldiers march along the bottom), bandstand (its roof's stripes change with the tune; a bugler and a drummer play in it), flags (four flags wave on their poles; a drum major marks time and a pony trots past) |
| Music Hall | Stage (red curtains and a gold fringe, footlights that flicker with the melody; a singer in a big hat sings and a comic in a bowler strolls across), pier (a pier with a pavilion over rolling waves; a lady promenades and a gull flies past), bicycle (a country lane under a hedge, hills and the sun; a bicycle made for two rides by, its wheels turning) |
| World Songs | Bridge (the Pont d'Avignon with its arches over the river, towers and a chapel; three dancers dance on it and a lark flies past), Vesuvius (the volcano at sunset over Naples and the bay, its crater glowing with the melody, smoke rising, the funicular on its side), cherry tree (a tree in blossom with petals falling), world (a globe on a stand under the stars, its bands of land and sea changing colour as it turns; a biplane and a lark fly past), Dublin (a terrace of brick houses over a cobbled street; Molly Malone wheels her barrow by) |
| Campfire | Campfire (a fire under the stars, its glow changing with each note of the tune and the flames flickering, two cowboys beside it; the stars twinkle with the tune), prairie (the prairie at night under a moon, purple hills, two buffalo and a covered wagon drifting by), canal (a canal under a low stone bridge; a mule walks the towpath and a canal boat drifts under the bridge; the water ripples), mountain (a snow-capped mountain over green hills; a train runs along the line with its smoke) |
| Hymns | Window (a stained-glass window in a dark church, its panes changing colour with each note of the tune, a candle on each side), sunrise (the sun rising over green hills under a sky of clouds, its rays above it; lambs graze and a bird flies past), riverside (trees on the far bank, a river whose ripples move, a rowing boat and a dove), chariot (an evening sky whose stars twinkle with the tune, a glowing horizon over dark hills; a white horse draws a golden chariot across the sky) |
| Originals | Home (a house under a red roof, a washing line with three socks, a cat walking by), rain (the house in the rain, its windows lit, rain falling and puddles on the path), party (Party Songs' party table, copied), campfire (Campfire's campfire, copied), bedtime (the house at night, a window lit, the moon and stars that twinkle with the tune, a cat on the lawn) |
| Lullabies | Night sky (stars that change slowly and shimmer with the tune, a crescent moon, a sheep wandering over the dark hills), tree top (a tree at night with a cradle rocking in its top, the leaves swaying, a crescent moon), cradle (a dim nursery wall, a window with the moon in it, a cradle rocking on the floor), moonlit sea (stars, a crescent moon and its path on the water, the waves moving, a sailing boat drifting by), bedtime (a bed with a striped quilt, a teddy on the pillow, a night lamp on the bedside table) |
| Bush Songs | Billabong (ghost gums by a billabong under a blue sky; a swagman walks and a jumbuck drinks), shearing shed (seen from inside, sheep in the pen and a kelpie on the board), campfire (a billy on the fire under the Southern Cross, drawn as it is on the flag, its flames flickering with the tune), outback (the red outback with kangaroos and an emu) |
| Classics | Concert (an organ whose pipes change colour with the tune over three violinists and a conductor, seen over the audience's heads), piano (a grand piano and its pianist in a spotlight that brightens and dims with the tune), ballroom (tall windows whose glass changes with the tune, three chandeliers, two waltzing couples crossing a chequered floor), opera house (gilded boxes whose lamps change with the tune, a singer on the stage, notes drifting over her) |

### 18.3 Picture modes

| Mode | What it shows | Bank |
| --- | --- | --- |
| AUTO | The first scene on the title; in SING and in LISTEN, the scenes take turns by song (song 1 the first scene and so on) | |
| CYCLE | A new picture every 1024 frames (about 17 seconds), on every screen with a band: the scenes, the six patterns, then up to six sprites (every CYCSTEP-th of the volume's, CYCSTEP = the sprites / 6), tiles and BIG by turns; then round again. The step is frameHi / 4 mod NCYCLE, worked out in `PicSetup` each frame in vertical blank, so the picture changes between two frames. No RAM: frameHi already counts. When frameHi wraps (every 18 minutes) the list starts again from the first scene | as the picture shown |
| Scene | Section 18.2 | 2, `KScene` |
| Tiles | One sprite, six copies across (two players of three), drifting 16 pixels right and starting again, bobbing on the beat; two-frame sprites swap frames | 1, `KPair` |
| BIG | One sprite, four times wide and as tall as the band allows (up to 8 lines a row), in the middle; two-frame sprites swap frames | 1, `KPair` |
| RAINBOW | Colour bars rolling up the band | 2, `KPattern` |
| CIRCLE OUT | A rainbow disc that grows from the middle, again and again | 2, `KPattern` |
| CIRCLE IN | The same, shrinking | 2, `KPattern` |
| PULSE | The disc jumps to full size on each melody note and shrinks till the next | 2, `KPattern` |
| FLASH | The whole band flashes a colour on each melody note (a colour for each note) and fades | 2, `KPattern` |
| MAZE | A maze in the playfield, mirrored; its paths appear one by one over about 8 seconds, then a new maze | 2, `KScene` |

Patterns are drawn in the playfield, mirrored, from tables: 17 disc profiles (one byte a row: the half-width) and a 72-entry rainbow. The mazes are made by the compiler (a depth-first maze on a 9 by 9 grid, from fixed seeds) in 8 steps each.

### 18.4 The chooser

Fire on a start screen's PICTURE row, when it holds the sprites, opens it at the sprite chosen; choosing any picture goes back to that row. Each page has a heading, up to 18 pictures in three rows of six, a cursor under the one chosen, its name, and for a sprite TILE or BIG. Page 1 is PICTURES: AUTO, CYCLE, the scenes and the patterns, each with an icon sprite. The next pages are the volume's sprites, by tag (CHRISTMAS, PARTY, ARCADE; AT SEA, OUR GAMES, ARCADE; PARTY, BIRTHDAY, EVERYDAY, ARCADE; NURSERY, EVERYDAY; MARCHING, PARTY, EVERYDAY; MUSIC HALL, EVERYDAY; WORLD, EVERYDAY; FOLK, EVERYDAY, OUR GAMES; HYMNS, EVERYDAY, NURSERY, CHRISTMAS, OUR GAMES; AT HOME, EVERYDAY, PARTY, OUR GAMES), numbered when a tag needs two pages. Christmas has 66 items on 5 pages, Sea Shanties 80 on 6, Party Songs 73 on 6, Nursery 48 on 4, Marching 46 on 5, Music Hall 41 on 4, World Songs 45 on 4, Campfire 44 on 5, Hymns 44 on 7, Originals 44 on 6.

- The grid is the six-sprite display: both players at three copies 16 pixels apart, rewritten in a 76-cycle loop, so each row is six different sprites. Each row is 16 sprite rows of two lines plus the cursor: 39 lines.
- The name is drawn into 30 bytes of RAM, two letters a frame in overscan, from a copy of the words' font with `&` added. It is the same picture the compiler would store: the tests compare them.
- The choice is kept in `picSel` (0 AUTO, 1 CYCLE, then the pictures; bit 7 = BIG) until the console is switched off. `PicSetup` turns it into `picItem` each frame (the item to draw, bit 7 = BIG), which the picture banks read.

### 18.5 The title's parade

Two sprites (one to three copies each, either turned round) walk right across the title under TWO VOICES, a set gap apart, at a set speed in eighths of a pixel a frame, swapping frames as they walk. A volume has up to four parades; they take turns about every 8 seconds, by a frame clock (`frameHi`), not by chance.

| Volume | Parades |
| --- | --- |
| Christmas | three reindeer pulling a sleigh; three penguins and a snowman; the dog in a Santa cap and Santa; gingerbread men and presents |
| Sea Shanties | a ship and a gull; fish and a whale; crabs and an octopus; a diver and a jellyfish |
| Party Songs | a monkey chasing a weasel; a teddy and three balloons; cupcakes and ice creams; a jack-in-the-box and presents |
| Nursery | Mary and her lamb following; a farmer and three pigs; a dog and three black sheep; a cat chasing a mouse |
| Marching | a drum major leading three guardsmen; a bugler and three drummers; a flag and three guardsmen; the Duke and three of his men |
| Music Hall | a singer and three comics; three bicycles made for two; four pierrots; a comic and three singers |
| World Songs | three dancers and a lark; Molly Malone and her barrow; three boats and the funicular; a biplane and three larks |
| Campfire | a cowboy and his horse; a mule and a canal boat; three geese and a fox; a wagon and two buffalo |
| Hymns | a horse drawing a chariot; three lambs and a dove; a rowing boat and two doves; three birds and a dove |
| Originals | three socks and two wellies; a cat and a dog; a broom and three kettles; three marshmallows and a campfire |
| Lullabies | three sheep and a lamb; a teddy and two rocking horses; an owl and three stars; a cradle and a sleepy cat |
| Bush Songs | a swagman and his jumbuck; two kangaroos and an emu; three sheep and a kelpie; the troopers riding after the swagman |
| Classics | A conductor leading three violinists; three waltzing couples; a singer and three notes; three violins and a harp |

### 18.6 Code and RAM

- `src/sprites.asm` (bank 1): `KPair`, `KGrid`, the parade kernel, and the set-up for tiles, BIG and the parade. `src/scenes.asm` (bank 2): `KScene`, `KPattern` and their set-up. `src/chooser.asm` (bank 3): the chooser's controls and the name drawing. Each starts at $F0A0 with a jump to its kernels and one to its set-up; `PicCall` and `PicLogic` in the common code switch to the bank, call, and switch back.
- The band's set-up runs in vertical blank in the picture's bank and leaves pointers and values in the shared RAM; the kernel only reads them.
- RAM of their own: `picSel`, `beat`, `frameHi` (3 bytes). Shared with the other screens: the kernel's scratch (22 bytes) and 21 bytes of the screen area for the band; the parade's 20 bytes; the chooser's 50 bytes, with the 30-byte name. Variables end at $F0; 16 bytes are left for the stack, and `make test` checks the deepest byte the stack reaches.
- SING's timing did not change: the music runs in vertical blank as before, and the SING tests check every note still starts on its frame with the ball on its syllable.
