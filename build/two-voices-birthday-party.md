# PARTY SONGS: build report

Cartridge: 32K (F4), 8 banks of 4K. Bank 7 holds the program, bank 6 the music (1540 bytes) and words, bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Tunes | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|-------|
| 1 | Happy Birthday to You | shifted -1 st | +16 cents | 10 / 34 cents | 26 / 59 cents | 0:13 | 25 | 1 | 1 | 9 |
| 2 | For He's a Jolly Good Fellow | shifted -8 st | -10 cents | 10 / 28 cents | 23 / 50 cents | 0:49 | 72 | 2 | 2 | 52 |
| 3 | Auld Lang Syne | shifted -8 st | -10 cents | 11 / 28 cents | 20 / 50 cents | 3:15 | 56 | 5 | 3 | 97 |
| 4 | Pop Goes the Weasel | shifted -8 st | +42 cents | 16 / 41 cents | 1 / 2 cents | 0:51 | 27 | 5 | 4 | 57 |
| 5 | Here We Go Round the Mulberry Bush | shifted -5 st | -16 cents | 6 / 34 cents | 4 / 9 cents | 1:01 | 32 | 6 | 2 | 87 |
| 6 | When the Saints Go Marching In | shifted -8 st | +36 cents | 18 / 22 cents | 7 / 18 cents | 1:33 | 32 | 6 | 2 | 85 |

Length is the whole song in SING, every verse. Notes are the first verse's (PLAY).
Tunes: a verse can have a tune of its own, the same notes split or joined to fit its words.

Distinct TIA tones: 23. Music data: 1540 bytes.
Distinct text lines: 201 (6030 bytes).

Bank 0: 2637 of the 2640 bytes left after the code used; 3 free.
Bank 1: 437 of the 441 bytes left after the code used; 4 free.
Bank 2: 237 of the 255 bytes left after the code used; 18 free.
Bank 3: 2558 of the 2577 bytes left after the code used; 19 free.
Bank 4: 2035 of the 3946 bytes left after the code used; 1911 free.
Bank 5: 0 of the 3946 bytes left after the code used; 3946 free.
Bank 6: 1540 of the 3946 bytes left after the code used; 2406 free.
Bank 7: 0 of the 1406 bytes left after the code used; 1406 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F520; digits, picture and tables $F520-$F5A3; words from $F5A4.
Logic bank: program and tables end at $FA76; words from there. Music: bank 6, $F08A, 1540 bytes.
Pictures: 62 sprites (91 frames), 3 scenes, 72 items on 6 chooser pages. bank 1: code $F0A0-$F3EB, data to $FE3A; bank 2: code $F0A0-$F45B, data to $FEF4; bank 3: code $F0A0-$F268, data to $F5E2.
RAM: variables end at $00EF; 17 bytes left for the stack.
ROM: build/two-voices-birthday-party.bin, 32768 bytes (F4); about 9713 bytes free in all.
