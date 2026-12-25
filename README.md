# Two Voices

Singalong cartridges for the Atari 2600. Each one holds songs everyone knows, played on the console's two sound channels: the tune on one, a bass line on the other. Pick a song and SING along with the words on screen and a ball that bounces from syllable to syllable, PLAY it: press fire as each note falls into place, and the tune only sounds when you hit it, or LISTEN, with the picture over the whole screen and the songs playing one after another.

Each cartridge is a volume, built from the same engine and its own song file.

| Volume | Songs | Cartridge |
| --- | --- | --- |
| **Christmas** | Jingle Bells, We Wish You a Merry Christmas, Deck the Halls, Good King Wenceslas, Silent Night, Hark! The Herald Angels Sing, Deck the Den | 32K |
| **Sea Shanties** | Drunken Sailor, Spanish Ladies, Blow the Man Down, Leave Her Johnny, Shenandoah | 32K |
| **Party Songs** (Birthday and Party) | Happy Birthday to You, For He's a Jolly Good Fellow, Auld Lang Syne, Pop Goes the Weasel, Here We Go Round the Mulberry Bush, When the Saints Go Marching In | 32K |
| **Nursery** (Nursery Rhymes) | Twinkle Twinkle Little Star, Mary Had a Little Lamb, Row Row Row Your Boat, Hickory Dickory Dock, Frère Jacques, Old MacDonald Had a Farm, London Bridge Is Falling Down, Humpty Dumpty, Baa Baa Black Sheep | 32K |
| **Marching** | When Johnny Comes Marching Home, The Grand Old Duke of York, The British Grenadiers, Yankee Doodle, It's a Long Way to Tipperary, Over There; to play along with, no words: Pack Up Your Troubles, The Stars and Stripes Forever, Colonel Bogey | 32K |
| **Music Hall** | Daisy Bell, Oh! I Do Like to Be Beside the Seaside, In the Good Old Summer Time, Waiting at the Church | 32K |
| **World Songs** (Around the World) | Sur le Pont d'Avignon, Funiculì Funiculà, Sakura Sakura, Alouette, Molly Malone, Muss i denn, Santa Lucia, La Cucaracha, Loch Lomond, each sung in its own language | 32K |
| **Campfire** (Campfire and Folk) | Clementine, Home on the Range, Low Bridge (the Erie Canal), On Top of Old Smoky, Red River Valley, Down in the Valley, This Old Man, She'll Be Coming Round the Mountain | 32K |
| **Hymns** (Hymns and Spirituals) | Amazing Grace, All Things Bright and Beautiful, Michael Row the Boat Ashore, Swing Low Sweet Chariot, Abide with Me, Go Tell It on the Mountain, Down by the Riverside, The Battle Hymn of the Republic | 32K |
| **Originals** | New songs written for Two Voices: The Odd Sock, Rain on the Roof (a round), Pass It On, Toast It Slow, Sleepy House, The Tidy-Up March | 32K |
| **Lullabies** | Brahms' Lullaby, Rock-a-bye Baby, All Through the Night, Sweet and Low, Golden Slumbers, Sleep Baby Sleep, Bye Baby Bunting, Fais dodo (in French), Lavender's Blue | 32K |
| **Bush Songs** (Australian Bush Songs) | Waltzing Matilda, Click Go the Shears, Botany Bay, Bound for South Australia | 32K |
| **Classics** (Popular Classics) | To play along with, no words: Ode to Joy, Für Elise, The Blue Danube, Can-Can, Morning, The Entertainer, Eine kleine Nachtmusik, In the Hall of the Mountain King, William Tell Overture | 32K |

Most songs are whole: every traditional verse is on the cartridge, apart from verses that do not suit a family singalong (about drink or fighting, for example; [SOURCES.md](SOURCES.md) lists each one) and two verses of We Wish You a Merry Christmas whose source is being checked ([SPECIFICATION.md](SPECIFICATION.md), section 17). On World Songs, Campfire and Hymns some long songs lose verses for room, and on Bush Songs a few stanzas about drink and a death are left out; SOURCES.md says which.

The religious songs are on a cartridge of their own, Hymns, so that no other cartridge carries them and people choose whether to download it. Its four spirituals were made by enslaved African Americans; SOURCES.md names the collections that first printed them.

The [manual](MANUAL.md) covers every cartridge. Each cartridge also has a songbook, an A5 booklet with every word it sings and where each song comes from, made by `make songbooks` and on the [site](https://two-voices.retroverse.studio/#songbooks) to read or to print. Each has a box and cartridge labels to print too, in one design for the series, on the [site](https://two-voices.retroverse.studio/#box-art). [Fitting songs into a 2600](FITTING.md) is a short handout on the notes the console can play, how each song is fitted to them, and where the songs come from.

[Build your own](https://two-voices.retroverse.studio/mix.html) makes a cartridge of up to nine songs chosen from any of the volumes, with one volume's pictures and a name of your own on the title screen. The page runs the same build in the browser, with Python compiled to WebAssembly ([Pyodide](https://pyodide.org/)), and gives the ROM to play there or download. You can also add tunes of your own, made from a hum or a MIDI file at [Song to Atari](https://song-to-atari.retroverse.studio/), and type words for them. `python3 tools/mix.py` does the same from the command line, with `--own` for a song file of yours.

![The Christmas title screen](preview/christmas/title.png) ![SING: Jingle Bells, with the ball over the words](preview/christmas/sing.png)

![The Sea Shanties title screen](preview/sea-shanties/title.png) ![The Sea Shanties start screen for SING](preview/sea-shanties/start-sing.png)

![The Party Songs title screen, with the birthday cake](preview/birthday-party/title.png) ![SING: Happy Birthday to You](preview/birthday-party/sing.png)

![The Nursery title screen, with the starry night](preview/nursery-rhymes/title.png) ![SING: Twinkle, Twinkle, Little Star](preview/nursery-rhymes/sing.png)

![The Marching title screen, with the parade](preview/marching/title.png) ![SING: When Johnny Comes Marching Home](preview/marching/sing.png)

![The Music Hall title screen, with the stage](preview/music-hall/title.png) ![SING: Daisy Bell](preview/music-hall/sing.png)

![The World Songs title screen, with the bridge at Avignon](preview/around-the-world/title.png) ![SING: Sur le Pont d'Avignon](preview/around-the-world/sing.png)

![The Campfire title screen, with a campfire under the stars](preview/campfire/title.png) ![SING: Clementine](preview/campfire/sing.png)

![The Hymns title screen, with a stained-glass window](preview/hymns/title.png) ![SING: Amazing Grace](preview/hymns/sing.png)

![The Originals title screen, with a house and a washing line](preview/originals/title.png) ![SING: The Odd Sock](preview/originals/sing.png)

![The Lullabies title screen, with a crescent moon over the hills](preview/lullabies/title.png) ![SING: Brahms' Lullaby](preview/lullabies/sing.png)

![The Bush Songs title screen, with a billabong under gum trees](preview/bush-songs/title.png) ![SING: Waltzing Matilda](preview/bush-songs/sing.png)

![The Classics title screen, with a concert hall](preview/classics/title.png) ![SING: Ode to Joy, with the ball over a row of note signs](preview/classics/sing.png)

Every tune and every word is in the public domain, except the studio's own: *Deck the Den*, new words to Deck the Halls, written for the studio's Third Voice albums, and the six songs on Originals, words and tunes both, written for Two Voices (their words are also in [originals/LYRICS.md](originals/LYRICS.md)). The studio's own words and tunes are under the Creative Commons Attribution licence (CC BY 4.0): anyone may use them for anything, with credit to RetroVerse Studios. Each song file says where its tunes and words come from.

Some pieces are tunes to play along with and have no words: on Marching, Pack Up Your Troubles, The Stars and Stripes Forever and Colonel Bogey, and every piece on Classics. PLAY and LISTEN work as for any song; SING shows a row of note signs, one for each note, and the ball hops along them.

The ROMs are `build/two-voices-christmas.bin`, `build/two-voices-sea-shanties.bin`, `build/two-voices-birthday-party.bin`, `build/two-voices-nursery-rhymes.bin`, `build/two-voices-marching.bin`, `build/two-voices-music-hall.bin`, `build/two-voices-around-the-world.bin`, `build/two-voices-campfire.bin`, `build/two-voices-hymns.bin`, `build/two-voices-originals.bin`, `build/two-voices-lullabies.bin`, `build/two-voices-bush-songs.bin` and `build/two-voices-classics.bin`. They run in [Stella](https://stella-emu.github.io/) or on a 2600 from a flash cartridge. They are NTSC.

## Controls

| Input | What it does |
| --- | --- |
| Fire | On the title: go to the mode's start screen. On a start screen: start the mode when it is let go, or on PICTURE holding a sprite, open the picture chooser; held about 2 seconds, back to the title. On the chooser: choose the picture, back to the start screen. In SING and LISTEN: stop the song and go back to the start screen. In PLAY: hit the note; hold it down for about 2 seconds to stop and go back to the start screen. On the result: back to PLAY's start screen |
| Joystick up and down | Choose a row on a start screen. On the chooser: a row up or down, and down to TILE / BIG for a sprite |
| Joystick left and right | Choose SING, PLAY or LISTEN on the title. Change the chosen row's value on a start screen: the song, LEVEL, STICK, PLAYLIST or PICTURE. On the chooser: the previous or next picture, page after page; on the TILE / BIG line, tiles or one big sprite. In SING and LISTEN: the previous or next song, from its start. In PLAY: move the catcher to a lane (see STICK below) |
| Game Select | The next song: chosen on a start screen, played in SING, PLAY and LISTEN. On the title, the next mode |
| Game Reset | Back to the title, from anywhere |
| Left difficulty switch | Moving it to B sets LEVEL to EASY; moving it to A sets NORMAL. PLAY's start screen sets LEVEL too, and the last change counts |

Each mode's start screen has its own settings, and the joystick can do whatever the console's switches do, so you never need the switches: right and left in SING and LISTEN do what Game Select does, and fire held on a start screen does what Game Reset does. Each push or press acts once; holding it down does not repeat it. A fire press still held from the screen before does nothing until it is let go and pressed again. The cartridge starts at NORMAL whichever way the left difficulty switch is set. Stella starts with that switch at B, which used to put PLAY in one lane: now it plays three lanes until you choose EASY on PLAY's start screen or flip the switch.

In Stella the keys are: arrow keys for the joystick, space for fire, F1 for Game Select, F2 for Game Reset, F5 and F6 for the left difficulty switch. On a Mac laptop hold Fn with the F keys.

## Screens

- **Title.** The picture, the names, a parade of sprites walking across (a few parades take turns), the start of the first song, and one row: the mode between arrows, `< SING >`. Left and right choose SING, PLAY or LISTEN; fire goes to its start screen.
- **Start screens.** One for each mode, with only its settings. Up and down choose a row, left and right change it, fire starts the mode. The chosen row is bright, with a marker beside it.
  - SING: SONG, PICTURE, START. PLAY: SONG, LEVEL, STICK, START. LISTEN: SONG, PLAYLIST, PICTURE, START.
  - SONG: the song's number and title. Its first two bars play quietly.
  - LEVEL: EASY (one lane, press fire only; the song never stops early), NORMAL (three lanes; the song stops after 10 misses in a row) or HARD (three lanes, less time either side of each note; the song stops after 5 misses in a row). It starts at NORMAL.
  - STICK: how the catcher moves in PLAY. STEP: each push left or right moves it one lane, and it stays there when you let go; from the high lane right goes round to the low lane, and from the low lane left goes to the high. Each song starts in the middle lane. HOLD: the catcher follows the stick: left for the low lane, centre for the middle, right for the high lane. CATCH: the catcher moves as at STEP, and a note in its lane plays by itself as it reaches the line, so there is no fire to press; it is for young children, who can play by steering alone. It starts at STEP. At EASY there is one lane and fire plays the notes, whatever STICK says.
  - PLAYLIST: what LISTEN plays. ONE: the chosen song, then back to the start screen. ALL: from the chosen song to the last, then back. LOOP ALL: every song, round and round. LOOP ONE: the chosen song again and again. It starts at LOOP ALL.
  - PICTURE: AUTO, CYCLE, each scene and each pattern by name; the last value is the sprites, where fire opens the picture chooser. SING and LISTEN share it. It starts at AUTO.

  Left and right go round every row's values. The settings hold until the console is switched off.
- **Picture chooser.** Pages of pictures, six to a row, with a cursor and the name of the one under it. The first page has AUTO, CYCLE, the volume's scenes (Christmas: tree, log fire, snowman, house in snow, Santa; Sea Shanties: ship, lighthouse; Party Songs: cake, party, fireworks; Nursery: night, farm, river, clock; Marching: parade, hill, bandstand, flags; Music Hall: stage, pier, bicycle; World Songs: bridge, Vesuvius, cherry tree, world, Dublin; Campfire: campfire, prairie, canal, mountain; Hymns: window, sunrise, riverside, chariot; Originals: home, rain, party, campfire, bedtime; Lullabies: night sky, tree top, cradle, moonlit sea, bedtime; Bush Songs: billabong, shearing shed, campfire, outback; Classics: concert, piano, ballroom, opera house) and six patterns (rainbow, circle out, circle in, pulse, flash, maze). The other pages are sprites, shown as a row of six tiles or one big sprite. Fire chooses and goes back to the start screen. AUTO gives each song a scene of its own. CYCLE changes the picture by itself about every 17 seconds: the scenes, the patterns, then six of the volume's sprites as tiles and BIG by turns, and round again; it is meant for LISTEN, and works in SING and on the title too. Christmas's house has snow falling round it in SING and LISTEN, drawn with the console's missiles and ball.
- **SING.** The picture over most of the screen, then the words two lines at a time. The line being sung is bright and the next one is grey. The ball hops along the words and lands on each syllable as it is sung. Every verse on the cartridge is sung, then SING's start screen comes back with the next song chosen.
- **LISTEN.** The picture over the whole screen and the song, every verse. With PICTURE set to CYCLE the picture changes by itself about every 17 seconds. For the first few seconds the song's title shows at the bottom, a line at a time, then it goes. At the end of the song, PLAYLIST decides what comes next.
- **PLAY.** Notes fall in three lanes, low, middle and high, by their pitch. Move the catcher to the lane (STICK on PLAY's start screen says how) and press fire as a note reaches the line at the bottom. At STICK CATCH there is no fire to press: a note plays when it reaches the line with the catcher in its lane. Hits, and the current streak, show at the top. A missed note is silent; the bass plays on. The notes change colour as the streak grows: white, then yellow at 10, orange at 20, red at 30 and purple at 40. A miss turns them white again. When the song is three misses from stopping, the notes flash red.
- **Result.** FINISHED, or STOPPED if too many notes were missed in a row, then notes hit, out of how many, the percentage and the longest streak. Fire goes back to PLAY's start screen.

![SING's start screen](preview/christmas/vcsemu-start-sing.png) ![PLAY's start screen](preview/christmas/vcsemu-start-play.png) ![LISTEN's start screen](preview/christmas/vcsemu-start-listen.png)

![SING with snow falling round the house](preview/christmas/vcsemu-sing-snow.png)

![LISTEN with the title showing](preview/christmas/vcsemu-listen-title.png) ![LISTEN, the picture over the whole screen](preview/christmas/vcsemu-listen.png)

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
make songbooks                # the songbooks, in site/songbooks/ (needs Google Chrome and pypdf)
make print                    # box art and cartridge labels, in site/print/ (needs macOS's Helvetica Neue)
make stella                   # build and open Christmas in Stella
make stella VOL=sea-shanties  # or another volume
make mix                      # the Build your own page's files, in site/mix/
```

One volume by hand: `python3 tools/build.py sea-shanties`. A mix of songs from several volumes: `python3 tools/mix.py --name "MY SONGS" --pictures campfire "campfire:Home on the Range" "hymns:Abide with Me"`, into `build/mix/`.

The build picks the smallest cartridge that holds the volume: 8K (F8 bank switching), 16K (F6) or 32K (F4). With every verse in, every volume is 32K. None uses an ARM chip or extra RAM.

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

In the words, `-` joins syllables, `_` stretches the syllable before over one more note, `/` starts a new line, and `|` marks a bar line (optional, but it makes mistakes easy to find). A verse with more syllables than the tune has notes can carry a `melody:` of its own after its words: the same notes, split to fit. A song with `round: 2` is sung as a round: instead of the bass, the second voice plays the tune two bars behind the first. `transpose: +2` fixes a song's key, and `+` or `-` at the end of a note picks the console's tone just above or below it; without them the compiler chooses. Then `python3 tools/build.py <name>`.

## Testing

`make test` runs each cartridge in two emulators. It checks:

- every frame of every screen is exactly 262 lines (the NTSC TV's count), in the project's own emulation and in the studio's 2600 checker, a separate emulator written by other people;
- the studio's checker and Stella read the cartridge as the bank-switching type it was built for;
- the title's mode row, every start screen's rows and values (round both ways), fire acting when let go and held to go back to the title, Select and Reset doing what the table above says, and the left difficulty switch acting when it is moved, not by where it starts;
- the joystick does what the switches do: fire goes to the start screen from SING and LISTEN on a new press only, fire held about 2 seconds goes to the start screen from PLAY while short presses do not, right and left change the song in SING and LISTEN once per push; STICK STEP moves the catcher one lane a push, keeps it there and goes round both ways, HOLD follows the stick, and CATCH moves as STEP does, fire held still goes to the start screen, and the STICK row goes round all three;
- in SING, every verse in the song file is sung, every note of every verse is reached on the beat its tune gives, and at the start of each note the ball is on the middle of its syllable, over the right line of words;
- in SING the picture is 120 lines tall with the words under it; in LISTEN the title shows under the picture a line at a time, then the picture fills the screen, every verse plays, and ONE, ALL, LOOP ALL and LOOP ONE do what they say, from the first song and from the last;
- in PLAY, pressing fire on every note scores 100%, at STEP (pushing to each lane) and at HOLD; at CATCH the stick alone scores 100% on every song, a note whose lane the catcher is not in is missed, and fire pressed every 5 frames changes nothing; a little early or late still hits, too early or too late misses, HARD's window is tighter than NORMAL's, no input stops the song after 10 misses in a row at NORMAL and 5 at HARD with the notes flashing first, EASY plays to the end with the tune silent, the lanes work, the one-lane setting works, and the notes change colour with the streak;
- the picture chooser reaches every picture with its name, choosing a scene or a big sprite puts it in the band, every picture keeps every screen at 262 lines in both emulators, the title's parades take turns, the house's snow falls (each flake at its own speed, round to the top) with no snow on other scenes or the title, and the stack never reaches the variables;
- CYCLE sits beside AUTO and can be chosen; with it, LISTEN, SING and the title show each picture of its list in turn (scenes, patterns, sprites as tiles and BIG), the picture changes once every 1024 frames, between two frames, and AUTO and a fixed choice do not change.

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
MANUAL.md               the manual for every cartridge (site/manual.html, site/manual.pdf)
FITTING.md              handout: fitting songs into a 2600 (site/fitting.html, site/fitting.pdf)
tools/poster.py         the two A2 posters, sprites and scenes (make posters; site/posters/)
tools/compose_print.py  box art and cartridge labels for every volume (make print; site/print/)
tools/mix.py            a cartridge of songs from several volumes; the Build your own page's files (make mix)
site/mix.html           the Build your own page; site/mix/ holds its worker, song files and song list
art/<volume>.png        the paintings on the boxes and labels; art/README.md has the prompts and seeds
Makefile                make, make test, make preview, make sheet, make songbooks, make posters, make print, make stella, make mix
songs/christmas.txt     the Christmas volume (edit this)
songs/sea-shanties.txt  the Sea Shanties volume
songs/birthday-party.txt  the Birthday and Party volume (Party Songs)
songs/nursery-rhymes.txt  the Nursery Rhymes volume (Nursery)
songs/originals.txt     the Originals volume, the studio's own songs (CC BY 4.0)
originals/LYRICS.md     the Originals' words as plain text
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
tools/songbook.py       the songbooks: an A5 booklet of words per volume, in site/songbooks/
build/two-voices-*.bin  the cartridges
build/two-voices-*.md   build reports: tuning, space used
preview/<volume>/       screenshots and MP3s rendered from the cartridges
preview/sprites.png     every sprite in the library
```
