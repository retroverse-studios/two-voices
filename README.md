# Two Voices

Singalong cartridges for the Atari 2600. Each one holds songs everyone knows, played on the console's two sound channels: the tune on one, a bass line on the other. Pick a song and SING along with the words on screen and a ball that bounces from syllable to syllable, or PLAY it: press fire as each note falls into place, and the tune only sounds when you hit it.

Each cartridge is a volume, built from the same engine and its own song file.

| Volume | Songs | Cartridge |
| --- | --- | --- |
| **Christmas** | Jingle Bells, We Wish You a Merry Christmas, Deck the Halls, Good King Wenceslas, Silent Night, Hark! The Herald Angels Sing, Deck the Den | 32K |
| **Sea Shanties** | Drunken Sailor, Spanish Ladies, Blow the Man Down, Leave Her Johnny, Shenandoah | 32K |
| **Party Songs** (Birthday and Party) | Happy Birthday to You, For He's a Jolly Good Fellow, Auld Lang Syne, Pop Goes the Weasel, Here We Go Round the Mulberry Bush, When the Saints Go Marching In | 32K |
| **Nursery** (Nursery Rhymes) | Twinkle Twinkle Little Star, Mary Had a Little Lamb, Row Row Row Your Boat, Hickory Dickory Dock, Frère Jacques, Old MacDonald Had a Farm, London Bridge Is Falling Down, Humpty Dumpty, Baa Baa Black Sheep | 32K |

The songs are whole: every traditional verse is on the cartridge, apart from two verses of We Wish You a Merry Christmas whose source is being checked ([SPECIFICATION.md](SPECIFICATION.md), section 17).

![The Christmas title screen](preview/christmas/title.png) ![SING: Jingle Bells, with the ball over the words](preview/christmas/sing.png)

![The Sea Shanties title screen](preview/sea-shanties/title.png) ![The Sea Shanties menu](preview/sea-shanties/menu.png)

![The Party Songs title screen, with the birthday cake](preview/birthday-party/title.png) ![SING: Happy Birthday to You](preview/birthday-party/sing.png)

![The Nursery title screen, with the starry night](preview/nursery-rhymes/title.png) ![SING: Twinkle, Twinkle, Little Star](preview/nursery-rhymes/sing.png)

Every tune and every word is in the public domain, except *Deck the Den*: new words to Deck the Halls, written for the studio's Third Voice albums and shared under CC BY-NC-SA 4.0. Each song file says where its tunes and words come from.

The ROMs are `build/two-voices-christmas.bin`, `build/two-voices-sea-shanties.bin`, `build/two-voices-birthday-party.bin` and `build/two-voices-nursery-rhymes.bin`. They run in [Stella](https://stella-emu.github.io/) or on a 2600 from a flash cartridge. They are NTSC.

## Controls

| Input | What it does |
| --- | --- |
| Fire | On the title: go to the menu. On the menu: start, or on PICTURE open the picture chooser. On the chooser: choose the picture. In PLAY: hit the note. On the result: back to the menu |
| Joystick up and down | Choose the song (menu). On the chooser: a row up or down, and down to TILE / BIG for a sprite |
| Joystick left and right | Choose SING, PLAY or PICTURE (menu). On the chooser: the previous or next picture, page after page; on the TILE / BIG line, tiles or one big sprite. In PLAY: left for the low lane, centre for the middle, right for the high lane |
| Game Select | Next song, from anywhere |
| Game Reset | Back to the menu, from anywhere |
| Left difficulty switch | A: three lanes in PLAY. B: one lane, press fire only |

In Stella the keys are: arrow keys for the joystick, space for fire, F1 for Game Select, F2 for Game Reset, F5 and F6 for the left difficulty switch. On a Mac laptop hold Fn with the F keys.

## Screens

- **Title.** The picture, the names, a parade of sprites walking across (a few parades take turns), and the start of the first song.
- **Menu.** The picture, smaller, the song's number and title and the mode, SING, PLAY or PICTURE. The first two bars of the chosen song play quietly.
- **Picture chooser.** Pages of pictures, six to a row, with a cursor and the name of the one under it. The first page has AUTO, the volume's scenes (Christmas: tree, log fire, snowman, house in snow, Santa; Sea Shanties: ship, lighthouse; Party Songs: cake, party, fireworks; Nursery: night, farm, river, clock) and six patterns (rainbow, circle out, circle in, pulse, flash, maze). The other pages are sprites, shown as a row of six tiles or one big sprite. Fire chooses; the choice stays until the console is switched off.
- **SING.** The picture, then the words two lines at a time. The line being sung is bright and the next one is grey. The ball hops along the words and lands on each syllable as it is sung. Every verse on the cartridge is sung, then the menu comes back with the next song chosen.
- **PLAY.** Notes fall in three lanes, low, middle and high, by their pitch. Point the joystick at the lane and press fire as a note reaches the line at the bottom. Hits, and the current streak, show at the top. A missed note is silent; the bass plays on.
- **Result.** Notes hit, out of how many, the percentage and the longest streak. Fire goes back to the menu.

## Listening

`preview/<volume>/` has an MP3 of every song, made from the sound the cartridge itself sends to the 2600's sound chip in emulation, and the screenshots.

## How the music works

The 2600 has two sound channels. Each can play only 32 pitches per waveform, so most real notes fall between two the chip can play. The song compiler, `tools/songc.py`, tries every key, a small detune of the whole song and the octave of the bass, and keeps the version that sounds most in tune. It mixes two waveforms that sound the same, which gives about three times as many pitches for the tune. `build/two-voices-<volume>.md` reports, per song, how far the notes are from true. Under about 25 cents (a quarter of a semitone) sounds in tune. A few notes land further out than that; that is part of why the 2600 sounds the way it does.

## How the words work

The compiler draws every line of words as a picture, 48 pixels wide, before the cartridge is built. The cartridge copies the pictures to the screen; it never draws letters itself. The font is narrow, 3 pixels for most letters, so a line holds about 12 letters. `preview/christmas/font-compare.png` shows it next to a wider font that holds 6.

The compiler also matches each syllable to its note and records where its middle is, so the ball knows where to land. If the words and the notes do not match, it stops and says which bar.

## Building

You need Python 3. [dasm](https://dasm-assembler.github.io/) is used if it is installed; if not, `tools/asm2600.py` assembles the same source.

```
make                          # build every volume into build/
make VOLUMES=sea-shanties     # build one volume
make test                     # run the checks on every volume
make preview                  # MP3s and screenshots in preview/ (needs ffmpeg)
make stella                   # build and open Christmas in Stella
make stella VOL=sea-shanties  # or another volume
```

One volume by hand: `python3 tools/build.py sea-shanties`.

The build picks the smallest cartridge that holds the volume: 8K (F8 bank switching), 16K (F6) or 32K (F4). With every verse in, all four volumes are 32K. None uses an ARM chip or extra RAM.

## Making a volume

Copy `songs/christmas.txt` to `songs/<name>.txt` and change it. The format is explained at the top of the file and in [SPECIFICATION.md](SPECIFICATION.md). A song looks like this:

```
song: Silent Night
title: SILENT / NIGHT
source: Franz Xaver Gruber (tune) and Joseph Mohr (words), public domain
time: 6/8
tempo: 32                       # frames per quarter note
melody:
  G4q. A4e G4q | E4h. | ...     # pitch, octave, w/h/q/e/s, "." for dotted
chords:
  C | C | G7 | ...              # one a bar; "C:1 G:2" sets beats
words:
  Si-_-lent night, / ho-ly night, / ...
verse:
  ...
end
```

In the words, `-` joins syllables, `_` stretches the syllable before over one more note, `/` starts a new line, and `|` marks a bar line (optional, but it makes mistakes easy to find). A verse with more syllables than the tune has notes can carry a `melody:` of its own after its words: the same notes, split to fit. A song with `round: 2` is sung as a round: instead of the bass, the second voice plays the tune two bars behind the first. Then `python3 tools/build.py <name>`.

## Testing

`make test` runs each cartridge in two emulators. It checks:

- every frame of every screen is exactly 262 lines (the NTSC TV's count), in the project's own emulation and in the studio's 2600 checker, a separate emulator written by other people;
- the studio's checker and Stella read the cartridge as the bank-switching type it was built for;
- the menu, Select and Reset do what the table above says;
- in SING, every verse in the song file is sung, every note of every verse is reached on the beat its tune gives, and at the start of each note the ball is on the middle of its syllable, over the right line of words;
- in PLAY, pressing fire on every note scores 100%, a little early or late still hits, much too late misses, no input scores 0% with the tune silent, the lanes work, and the one-lane setting works.
- the picture chooser reaches every picture with its name, choosing a scene or a big sprite puts it in the band, every picture keeps every screen at 262 lines in both emulators, the title's parades take turns, and the stack never reaches the variables.

It saves screenshots of every screen and a WAV of every song in `build/<volume>/`.

## Who made this, and how

Two Voices is made with the help of generative AI models, under the direction of Michael Borck. [`AI-USE.md`](AI-USE.md) says which parts, what the models did not make, and how the work is checked. More of the studio's 2600 work is at [2600.retroverse.studio](https://2600.retroverse.studio/).

## Files

```
README.md               this file
AI-USE.md               how AI was used, and how the work is checked
JOURNAL.md              notes as the work goes
SPECIFICATION.md        technical specification, as built
SOURCES.md              where the songs and sprites come from
Makefile                make, make test, make preview, make sheet, make stella
songs/christmas.txt     the Christmas volume (edit this)
songs/sea-shanties.txt  the Sea Shanties volume
songs/birthday-party.txt  the Birthday and Party volume (Party Songs)
songs/nursery-rhymes.txt  the Nursery Rhymes volume (Nursery)
scenes/<volume>.txt     a volume's pictures: sprites, parades, scenes
sprites/*.txt           the sprite library
src/logic.asm           the program: screens, controls, music, SING, PLAY
src/display.asm         the screen-drawing code (bank 0)
src/sprites.asm         tiles, BIG, the parade and the chooser's grid (bank 1)
src/scenes.asm          scenes and patterns (bank 2)
src/chooser.asm         the picture chooser (bank 3)
src/common.inc          the code every bank shares, including drawing a line of words
src/stubs.inc           start-up and bank-switching stubs
src/layout.inc          fixed addresses and sizes
src/ram.inc             the 128 bytes of RAM
src/hw.inc              2600 register names
tools/songc.py          song compiler: tuning, bass, words, text, layout
tools/build.py          builds one volume
tools/picc.py           picture compiler: sprites, scenes, mazes, chooser pages
tools/spritec.py        reads the sprite library; draws preview/sprites.png
tools/asm2600.py        fallback assembler
tools/m6502.py          opcode table shared by the assembler and emulator
tools/vcsemu.py         the project's test emulation
tools/test_rom.py       the checks
tools/check6502.mjs     runs a ROM in the studio's 2600 checker
tools/font_compare.py   draws the narrow and wide fonts side by side
build/two-voices-*.bin  the cartridges
build/two-voices-*.md   build reports: tuning, space used
preview/<volume>/       screenshots and MP3s rendered from the cartridges
preview/sprites.png     every sprite in the library
```
