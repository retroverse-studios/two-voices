# How AI was used to make Two Voices

Some people in the Atari 2600 scene would rather not play or support games made with AI. This page is here so they can decide with the facts in front of them. It will be updated as the cartridges are built.

## What generative AI models did

- **Music:** transcribed the six carols' melodies and chords from common published versions into `songs/carols.txt`.
- **Tools:** wrote the song compiler and its tuning search (`tools/carolc.py`), which fits each carol to the pitches the 2600 can play; a small fallback assembler; and a test emulation that runs the cartridge, checks its timing and controls, and renders its picture and sound (`tools/`).
- **Code:** wrote the 6507 assembly for the player and the display: the Christmas tree, its lights, the star and the volume meters (`src/carols.asm`).
- **Text:** wrote the README and the specification.

More than one model was used.

## What Michael did

Michael Borck had the idea of a cartridge of public-domain carols, then of turning it into a series of singalong cartridges with the words on screen and a bouncing ball. He chose the name Two Voices, after the 2600's two sound channels, and decided what each cartridge should do. He is a long-time watcher of the 2600 scene who makes things with AI, not a 2600 expert.

## What AI did not make

The carols are traditional or by their composers and writers, long in the public domain: *Jingle Bells* by James Lord Pierpont; *We Wish You a Merry Christmas*, a traditional English carol; *Deck the Halls*, a Welsh tune with English words from the 1860s; *Good King Wenceslas*, words by John Mason Neale to a tune from the 1582 collection *Piae Cantiones*; *Silent Night* by Franz Xaver Gruber and Joseph Mohr; *Hark! The Herald Angels Sing*, words by Charles Wesley to a tune by Felix Mendelssohn.

The tools it is built and checked with were written by people: the [dasm](https://dasm-assembler.github.io/) assembler, the [Stella](https://stella-emu.github.io/) emulator, Python and FFmpeg. What is known about the 2600's sound and display comes from the scene's documentation, starting with the Stella Programmer's Guide.

## How the work is checked

- Michael Borck checks every cartridge by playing it in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, early in the build and again when it is finished. He will test on an UnoCart and a Wi-Fi cartridge next. I check the work by playing it. I do not review the code line by line; the automated checks below do that job.
- `make test` runs the cartridge in the project's own test emulation and checks that every frame is 262 lines with 192 visible, that the display writes land in the horizontal blank, that the carols play in order and loop, and that each control does what the README says.
- `make test` also runs the cartridge in the studio's 2600 checker, a second emulator written by other people, and checks that it too counts 262 lines a frame.
- Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/two-voices/issues) or send a pull request.

## The project history

The cartridge was built before the repository existed, so its first commit holds the work as it stood on 20 December 2026. Commits from then on that were made with a model's help carry a co-author line. Treat the whole of Two Voices as made with AI help.
