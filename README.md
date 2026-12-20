# Two Voices: Christmas

The first of the Two Voices cartridges: songs everyone knows, played on the Atari 2600's two sound channels. This one is a 4K cartridge that plays six traditional carols in two parts, melody
and bass, with a playfield Christmas tree whose lights change on every
melody note.

![Screenshot](preview/screenshot.png)

| # | Carol | Starts at (in `all-carols.mp3`) |
|---|-------|------|
| 1 | Jingle Bells (verse and chorus) | 0:00 |
| 2 | We Wish You a Merry Christmas | 0:44 |
| 3 | Deck the Halls | 1:05 |
| 4 | Good King Wenceslas | 1:28 |
| 5 | Silent Night | 1:56 |
| 6 | Hark! The Herald Angels Sing | 2:36 |

All six tunes are public domain. The cart plays them in order, pauses 1.5
seconds between carols, and loops forever.

For the full technical reference (frame and kernel layout, music engine,
stream format, memory map, compiler algorithm, acceptance tests), see
[SPECIFICATION.md](SPECIFICATION.md).

## Controls

| Input | Action |
|-------|--------|
| Joystick right, or SELECT | Next carol |
| Joystick left | Previous carol |
| Fire | Restart the current carol |
| RESET | Back to carol 1 |

## What is on screen

- A mirrored-playfield pine tree in three tiers. Each band carries a two-line
  string of lights; the colours rotate with the current melody note.
- A star (player 1, double width) that brightens and fades with the melody's
  volume envelope.
- The carol number (player 0) under the snow line.
- Two volume meters at the bottom: red for the melody, teal for the bass.

## How the music works

| Channel | Role | Waveforms |
|---------|------|-----------|
| 0 | Melody | AUDC 4 and 12 (both clean square waves, divide by 2 and by 6) |
| 1 | Bass | AUDC 6 (18/13 pulse, divide by 31) and AUDC 12 |

The TIA only has 32 dividers per waveform, so most real notes fall between
two available pitches. `tools/carolc.py` handles that per carol by searching:

- transposition (any key, within a sensible range),
- a global detune of up to 50 cents (the whole song in its own "Atari tuning"),
- the bass octave,

and picking each note's closest (AUDC, AUDF) pair from both melody waveforms.
Because AUDC 4 and 12 sound the same, mixing them gives roughly three times as
many usable melody pitches. The result is in `build/tuning.md`:

| Carol | Melody avg / worst | Bass avg / worst |
|-------|--------------------|------------------|
| Jingle Bells | 8 / 28 cents | 33 / 53 cents |
| We Wish You a Merry Christmas | 11 / 60 cents | 14 / 43 cents |
| Deck the Halls | 14 / 28 cents | 30 / 63 cents |
| Good King Wenceslas | 6 / 34 cents | 4 / 9 cents |
| Silent Night | 14 / 48 cents | 13 / 58 cents |
| Hark! The Herald Angels Sing | 10 / 28 cents | 23 / 53 cents |

Below about 25 cents sounds in tune. A few notes land worse than that; that is
the TIA, and it is part of why 2600 music sounds the way it does.

The player articulates every note (the last 2 frames are silent, so repeated
notes are heard as separate notes) and decays the volume from 12 to 7
(melody) or 11 to 8 (bass) every 4 frames.

### Stream format

Each channel is a list of `frames, tone` byte pairs ending in `0`. `tone` is
an index into `ToneC` / `ToneF`; index 0 is a rest. 40 distinct tones cover
all six carols, and the music data is about 1.4K. The ROM uses 2294 of 4096
bytes, so there is room for three or four more carols in 4K.

## Building

```
make            # builds build/carols.bin
make test       # emulation checks, screenshot, WAVs in build/
make preview    # MP3s from the WAVs (needs ffmpeg)
make stella     # build and run in Stella
```

`make` uses dasm if it is on your PATH:

```
dasm src/carols.asm -Isrc -f3 -obuild/carols.bin
```

If dasm is not installed it falls back to `tools/asm2600.py`, a small
assembler for the dasm subset the source uses (including `.wx`).

## Adding or changing carols

Edit `songs/carols.txt` and run `make`. The format is documented at the top
of the file. In short:

```
song: Silent Night
time: 6/8
tempo: 32                     # frames per quarter note at 60 Hz
melody:
  G4q. A4e G4q | E4h. | ...   # pitch, octave, w/h/q/e/s, "." for dotted
chords:
  C | C | ...                 # one entry per bar; "C:1 D7:2" sets beats
end
```

The compiler checks every bar's length against the time signature, builds
the bass line from the chord roots (root then fifth in each bar), and
refuses notes longer than 255 frames. The display shows one digit, so the
limit is 9 carols.

## Testing

`tools/test_rom.py` runs the ROM in `tools/vcsemu.py`, a minimal 6502 + TIA +
RIOT emulation written for this project, and checks:

- every frame is exactly 262 lines with 192 visible,
- every playfield and playfield-colour write lands in horizontal blank,
- the carols play in order and loop back to carol 1,
- the star and digit are positioned at x = 72 (centred on the tree),
- right, left, SELECT, RESET and fire all do what the table above says.

It also renders the screenshot and synthesises the audio from the ROM's own
AUDC/AUDF/AUDV writes, so the MP3 previews are what the cartridge plays, not
a separate rendering of the song data.

`make test` also runs the studio's 2600 checker, an independent emulator, when it is installed. It once counted 260 lines a frame where this project's emulation counted 262. The project's emulation was wrong: it started the console's timer one step late. Both now count 262.

## Who made this, and how

Two Voices is made with the help of generative AI models, under the direction of Michael Borck. [`AI-USE.md`](AI-USE.md) says which parts, what the models did not make, and how the work is checked. More of the studio's 2600 work is at [2600.retroverse.studio](https://2600.retroverse.studio/).

## Files

```
README.md            this file
AI-USE.md            how AI was used, and how the work is checked
JOURNAL.md           notes as the work goes
SPECIFICATION.md     technical specification
songs/carols.txt     the carols (edit this)
src/carols.asm       player and display, dasm syntax
src/music.inc        generated by carolc.py
tools/carolc.py      song compiler and TIA tuning optimiser
tools/asm2600.py     fallback assembler
tools/m6502.py       opcode table shared by the assembler and emulator
tools/vcsemu.py      test emulation, renderer, audio synthesis
tools/test_rom.py    test runner
build/carols.bin     the 4K ROM
build/tuning.md      tuning report
preview/             screenshot and MP3s rendered from the ROM
```
