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
Distinct text lines: 465 (13950 bytes).

Bank 0: 2306 of the 2310 bytes left after the code used; 4 free.
Bank 1: 1381 of the 1386 bytes left after the code used; 5 free.
Bank 2: 390 of the 394 bytes left after the code used; 4 free.
Bank 3: 2790 of the 2790 bytes left after the code used; 0 free.
Bank 4: 3946 of the 3946 bytes left after the code used; 0 free.
Bank 5: 3934 of the 3946 bytes left after the code used; 12 free.
Bank 6: 3454 of the 3946 bytes left after the code used; 492 free.
Bank 7: 0 of the 389 bytes left after the code used; 389 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F640; digits, picture and tables $F640-$F6ED; words from $F6EE.
Logic bank: program and tables end at $FE6F; words from there. Music: bank 6, $F08A, 1769 bytes.
Pictures: 32 sprites (58 frames), 4 scenes, 44 items on 5 chooser pages. bank 1: code $F0A0-$F3DF, data to $FA89; bank 2: code $F0A0-$F527, data to $FE69; bank 3: code $F0A0-$F280, data to $F50D.
RAM: variables end at $00F0; 16 bytes left for the stack.
ROM: build/two-voices-campfire.bin, 32768 bytes (F4); about 906 bytes free in all.
