# LULLABIES: build report

Cartridge: 32K (F4), 8 banks of 4K. Bank 7 holds the program, bank 6 the music (1624 bytes) and words, bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Tunes | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|-------|
| 1 | Brahms' Lullaby | shifted +7 st | -14 cents | 10 / 32 cents | 8 / 30 cents | 1:17 | 51 | 2 | 1 | 40 |
| 2 | Rock-a-bye, Baby | shifted -7 st | -14 cents | 8 / 30 cents | 19 / 43 cents | 0:32 | 37 | 2 | 1 | 32 |
| 3 | All Through the Night | shifted +6 st | -16 cents | 12 / 34 cents | 4 / 9 cents | 1:43 | 52 | 2 | 1 | 44 |
| 4 | Sweet and Low | shifted +5 st | -16 cents | 11 / 25 cents | 18 / 44 cents | 1:12 | 63 | 2 | 2 | 52 |
| 5 | Golden Slumbers | shifted +9 st | +0 cents | 13 / 37 cents | 6 / 19 cents | 0:48 | 45 | 2 | 1 | 32 |
| 6 | Sleep, Baby, Sleep | shifted +8 st | -44 cents | 11 / 35 cents | 1 / 1 cents | 1:17 | 34 | 2 | 1 | 33 |
| 7 | Bye, Baby Bunting | shifted +9 st | -12 cents | 11 / 30 cents | 9 / 28 cents | 0:16 | 30 | 1 | 1 | 10 |
| 8 | Fais dodo | shifted +6 st | -42 cents | 7 / 33 cents | 4 / 45 cents | 2:22 | 79 | 4 | 2 | 104 |
| 9 | Lavender's Blue | shifted +4 st | +18 cents | 14 / 31 cents | 13 / 25 cents | 0:25 | 24 | 3 | 1 | 31 |

Length is the whole song in SING, every verse. Notes are the first verse's (PLAY).
Tunes: a verse can have a tune of its own, the same notes split or joined to fit its words.

Distinct TIA tones: 41. Music data: 1624 bytes.
Distinct text lines: 286 (8580 bytes).

Bank 0: 2289 of the 2301 bytes left after the code used; 12 free.
Bank 1: 1242 of the 1246 bytes left after the code used; 4 free.
Bank 2: 376 of the 376 bytes left after the code used; 0 free.
Bank 3: 2742 of the 2745 bytes left after the code used; 3 free.
Bank 4: 3200 of the 3946 bytes left after the code used; 746 free.
Bank 5: 0 of the 3946 bytes left after the code used; 3946 free.
Bank 6: 1624 of the 3946 bytes left after the code used; 2322 free.
Bank 7: 0 of the 558 bytes left after the code used; 558 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F640; digits, picture and tables $F640-$F6F6; words from $F6F7.
Logic bank: program and tables end at $FDC6; words from there. Music: bank 6, $F08A, 1624 bytes.
Pictures: 34 sprites (60 frames), 5 scenes, 47 items on 8 chooser pages. bank 1: code $F0A0-$F3DF, data to $FB15; bank 2: code $F0A0-$F527, data to $FE7B; bank 3: code $F0A0-$F280, data to $F53A.
RAM: variables end at $00F0; 16 bytes left for the stack.
ROM: build/two-voices-lullabies.bin, 32768 bytes (F4); about 7591 bytes free in all.
