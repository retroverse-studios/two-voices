# How AI was used to make Two Voices

Some people in the Atari 2600 scene would rather not play or support games made with AI. This page is here so they can decide with the facts in front of them. It will be updated as the cartridges are built.

## What generative AI models did

- **Music:** transcribed the tunes and chords into the song files. For version 1, the six carols from common published versions. For version 2, the five sea shanties, from public-domain scores and ABC transcriptions named on each song's `source:` line. Fitted each song's words to its notes, syllable by syllable, and chose where a syllable is held over several notes. Where a later verse has more syllables than the tune has notes (Jingle Bells' verses 2 to 4, Spanish Ladies' verse 4, one verse of Drunken Sailor, two couplets of Blow the Man Down), split or joined notes of the tune to fit it.
- **Words:** gathered the traditional public-domain words of each song, every verse, and broke them into lines that fit the screen. The later verses were checked against Wikipedia's pages for each song, the four verses given with the *Singing Together* tune of Leave Her Johnny, R. R. Terry's *The Shanty Book* (1921, as quoted on Wikipedia) and W. B. Whall's *Ships, Sea Songs and Shanties* (1910). Each song's `source:` line says which. *Deck the Den*'s words come from Third Voice.
- **Tools:** wrote the song compiler (`tools/songc.py`): the tuning search that fits each song to the pitches the 2600 can play, the bass line, the narrow font and the drawing of every line of words as a picture, the matching of syllables to notes, the lanes for PLAY, and the packing of it all into the cartridge's banks. Also the build (`tools/build.py`), a small fallback assembler, a test emulation that runs the cartridge and renders its picture and sound, the checks (`tools/test_rom.py`), and a runner for the studio's 2600 checker (`tools/check6502.mjs`).
- **Code:** wrote the 6507 assembly: the title, menu, SING, PLAY and result screens, the 48-pixel text display, the bouncing ball, the falling notes and scoring of PLAY, bank switching, and the music engine (`src/`).
- **Pictures:** drew the Christmas tree and the ship on the waves, as rows in the song files.
- **Text:** wrote the README, the specification and the journal.

More than one model was used.

## What Michael did

Michael Borck had the idea of a cartridge of public-domain carols, then of turning it into a series of singalong cartridges with the words on screen and a bouncing ball. He chose the name Two Voices, after the 2600's two sound channels, and decided what each cartridge should do: the volumes and their songs, SING and PLAY, words two lines of about 12 letters at a time, and plain bank-switched cartridges, as big as the songs need (both are now 32K), with no ARM chip and no extra RAM. He asked for full songs, every verse. He is a long-time watcher of the 2600 scene who makes things with AI, not a 2600 expert.

## What AI did not make

The songs are traditional or by their composers and writers, long in the public domain: *Jingle Bells* by James Lord Pierpont; *We Wish You a Merry Christmas*, a West Country carol first documented in Arthur Warrell's 1935 arrangement; *Deck the Halls*, a Welsh tune with English words from the 1860s; *Good King Wenceslas*, words by John Mason Neale to a tune from the 1582 collection *Piae Cantiones*; *Silent Night* by Franz Xaver Gruber and Joseph Mohr; *Hark! The Herald Angels Sing*, words by Charles Wesley to a tune by Felix Mendelssohn. The sea shanties, *Drunken Sailor*, *Spanish Ladies*, *Blow the Man Down*, *Leave Her Johnny* and *Shenandoah*, are traditional, sung and handed on by sailors. The shanty tunes were transcribed from versions shared by [flutetunes.com](https://www.flutetunes.com/) and [Mainly Norfolk](https://mainlynorfolk.info/), whose two ABC files come from the BBC's *Singing Together*. Later verses of the shanties come from texts printed by W. B. Whall (1910) and R. R. Terry (1921) and from verses documented from 19th-century sailors.

The tools it is built and checked with were written by people: the [dasm](https://dasm-assembler.github.io/) assembler, the [Stella](https://stella-emu.github.io/) emulator, Python and FFmpeg. What is known about the 2600's sound and display comes from the scene's documentation, starting with the Stella Programmer's Guide. The 48-pixel text display is a method the scene worked out long ago and has documented in many tutorials. The studio's 2600 checker runs cartridges in [6502.ts](https://github.com/6502ts/6502.ts), the emulator behind Stellerator, written by Christian Speckner.

## How the work is checked

- Michael Borck checks every cartridge by playing it in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, early in the build and again when it is finished. He will test on an UnoCart and a Wi-Fi cartridge next. I check the work by playing it. I do not review the code line by line; the automated checks below do that job.
- `make test` runs each cartridge in the project's own test emulation and checks that every frame of every screen is 262 lines with 192 visible; that the menu, Select and Reset work; that in SING every verse in the song file is sung, every note of every verse is reached on its tune's beat, and the ball lands on the middle of each syllable as its note starts; and that in PLAY a perfect run scores 100%, no input scores 0% with the tune silent, timing a little early or late still hits, much too late misses, and the one-lane setting works.
- `make test` also runs each cartridge in the studio's 2600 checker, a second emulator written by other people, on every screen, and checks that it reads the cartridge as the type it was built for, that it too counts 262 lines a frame, that the ball sits on a syllable in its picture, and that PLAY shows three lanes or one by the difficulty switch.
- The song compiler stops if a song's syllables and notes do not match, bar by bar, or if a line of words is too wide.
- Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/two-voices/issues) or send a pull request.

## The project history

Version 1 was built before the repository existed, so the first commit holds the work as it stood on 20 December 2026. Version 2 was built after that. Commits from then on that were made with a model's help carry a co-author line. Treat the whole of Two Voices as made with AI help.
