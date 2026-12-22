# HYMNS: build report

Cartridge: 32K (F4), 8 banks of 4K. Bank 7 holds the program, bank 6 the music (2256 bytes) and words, bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Tunes | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|-------|
| 1 | Amazing Grace | shifted -8 st | +16 cents | 12 / 34 cents | 16 / 27 cents | 1:26 | 35 | 4 | 1 | 57 |
| 2 | All Things Bright and Beautiful | shifted -9 st | -14 cents | 10 / 30 cents | 21 / 46 cents | 2:58 | 78 | 5 | 2 | 127 |
| 3 | Michael, Row the Boat Ashore | shifted -8 st | -18 cents | 7 / 34 cents | 5 / 7 cents | 0:38 | 11 | 7 | 1 | 38 |
| 4 | Swing Low, Sweet Chariot | shifted +0 st | +0 cents | 6 / 46 cents | 1 / 2 cents | 1:57 | 100 | 4 | 4 | 117 |
| 5 | Abide with Me | shifted -8 st | -14 cents | 12 / 30 cents | 12 / 43 cents | 3:09 | 40 | 4 | 1 | 83 |
| 6 | Go Tell It on the Mountain | shifted -8 st | +0 cents | 14 / 18 cents | 24 / 40 cents | 1:09 | 56 | 2 | 1 | 50 |
| 7 | Down by the Riverside | shifted +9 st | -16 cents | 10 / 24 cents | 16 / 26 cents | 2:00 | 93 | 4 | 1 | 146 |
| 8 | The Battle Hymn of the Republic | shifted +9 st | -8 cents | 11 / 28 cents | 30 / 50 cents | 2:01 | 81 | 4 | 1 | 145 |

Length is the whole song in SING, every verse. Notes are the first verse's (PLAY).
Tunes: a verse can have a tune of its own, the same notes split or joined to fit its words.

Distinct TIA tones: 38. Music data: 2256 bytes.
Distinct text lines: 451 (13530 bytes).

Bank 0: 2300 of the 2304 bytes left after the code used; 4 free.
Bank 1: 1358 of the 1358 bytes left after the code used; 0 free.
Bank 2: 429 of the 438 bytes left after the code used; 9 free.
Bank 3: 2776 of the 2783 bytes left after the code used; 7 free.
Bank 4: 3933 of the 3946 bytes left after the code used; 13 free.
Bank 5: 3927 of the 3946 bytes left after the code used; 19 free.
Bank 6: 3284 of the 3946 bytes left after the code used; 662 free.
Bank 7: 0 of the 436 bytes left after the code used; 436 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F640; digits, picture and tables $F640-$F6F3; words from $F6F4.
Logic bank: program and tables end at $FE40; words from there. Music: bank 6, $F08A, 2256 bytes.
Pictures: 32 sprites (56 frames), 4 scenes, 44 items on 7 chooser pages. bank 1: code $F0A0-$F3DF, data to $FAA5; bank 2: code $F0A0-$F522, data to $FE3D; bank 3: code $F0A0-$F280, data to $F514.
RAM: variables end at $00F0; 16 bytes left for the stack.
ROM: build/two-voices-hymns.bin, 32768 bytes (F4); about 1150 bytes free in all.
