# CAMPFIRE: build report

Cartridge: 32K (F4), 8 banks of 4K. Bank 7 holds the program, bank 6 the music (1769 bytes) and words, bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Tunes | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|-------|
| 1 | Oh My Darling, Clementine | shifted +7 st | -14 cents | 13 / 32 cents | 4 / 11 cents | 1:19 | 60 | 4 | 1 | 99 |
| 2 | Home on the Range | shifted -6 st | -14 cents | 10 / 30 cents | 7 / 30 cents | 1:32 | 75 | 4 | 1 | 143 |
| 3 | Low Bridge, Everybody Down | shifted -7 st | -20 cents | 9 / 22 cents | 16 / 40 cents | 1:17 | 122 | 2 | 2 | 108 |
| 4 | On Top of Old Smoky | shifted -5 st | -12 cents | 9 / 30 cents | 5 / 28 cents | 1:29 | 22 | 7 | 2 | 66 |
| 5 | Red River Valley | shifted -8 st | -10 cents | 10 / 28 cents | 22 / 50 cents | 2:10 | 76 | 4 | 1 | 130 |
| 6 | Down in the Valley | shifted +10 st | -12 cents | 10 / 28 cents | 10 / 12 cents | 0:57 | 19 | 5 | 1 | 42 |
| 7 | This Old Man | shifted -8 st | -12 cents | 7 / 30 cents | 21 / 52 cents | 1:21 | 30 | 10 | 2 | 130 |
| 8 | She'll Be Coming Round the Mountain | shifted -7 st | -16 cents | 11 / 34 cents | 5 / 9 cents | 0:43 | 49 | 3 | 1 | 73 |

Length is the whole song in SING, every verse. Notes are the first verse's (PLAY).
Tunes: a verse can have a tune of its own, the same notes split or joined to fit its words.

Distinct TIA tones: 31. Music data: 1769 bytes.
Distinct text lines: 462 (13860 bytes).

Bank 0: 2383 of the 2383 bytes left after the code used; 0 free.
Bank 1: 1321 of the 1334 bytes left after the code used; 13 free.
Bank 2: 478 of the 478 bytes left after the code used; 0 free.
Bank 3: 2810 of the 2814 bytes left after the code used; 4 free.
Bank 4: 3946 of the 3946 bytes left after the code used; 0 free.
Bank 5: 3942 of the 3946 bytes left after the code used; 4 free.
Bank 6: 3946 of the 3946 bytes left after the code used; 0 free.
Bank 7: 371 of the 541 bytes left after the code used; 170 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F5C0; digits, picture and tables $F600-$F6A4; words from $F6A5.
Logic bank: program and tables end at $FDD7; words from there. Music: bank 6, $F08A, 1769 bytes.
Pictures: 32 sprites (58 frames), 4 scenes, 44 items on 5 chooser pages. bank 1: code $F0A0-$F3E2, data to $FABD; bank 2: code $F0A0-$F4B1, data to $FE15; bank 3: code $F0A0-$F268, data to $F4F5.
RAM: variables end at $00F0; 16 bytes left for the stack.
ROM: build/two-voices-campfire.bin, 32768 bytes (F4); about 191 bytes free in all.
