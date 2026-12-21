# NURSERY: build report

Cartridge: 32K (F4), 8 banks of 4K. Bank 7 holds the program, bank 6 the music (1572 bytes) and words, bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Tunes | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|-------|
| 1 | Twinkle, Twinkle, Little Star | shifted -8 st | +42 cents | 22 / 41 cents | 1 / 2 cents | 2:19 | 42 | 5 | 3 | 89 |
| 2 | Mary Had a Little Lamb | shifted -8 st | +18 cents | 5 / 24 cents | 14 / 25 cents | 3:20 | 28 | 12 | 2 | 152 |
| 3 | Row, Row, Row Your Boat | shifted -3 st | -12 cents | 5 / 28 cents | 5 / 28 cents | 0:30 | 27 | 3 | 1 | 36 |
| 4 | Hickory Dickory Dock | shifted +7 st | -14 cents | 9 / 32 cents | 4 / 30 cents | 0:09 | 30 | 1 | 1 | 13 |
| 5 | Frere Jacques | shifted -3 st | -12 cents | 6 / 30 cents | 6 / 30 cents | 0:32 | 32 | 2 | 1 | 31 |
| 6 | Old MacDonald Had a Farm | shifted +7 st | -16 cents | 5 / 34 cents | 5 / 9 cents | 2:50 | 59 | 6 | 1 | 148 |
| 7 | London Bridge Is Falling Down | shifted -8 st | -12 cents | 6 / 30 cents | 25 / 52 cents | 1:29 | 24 | 11 | 4 | 146 |
| 8 | Humpty Dumpty | shifted -5 st | -2 cents | 15 / 48 cents | 18 / 55 cents | 0:09 | 36 | 1 | 1 | 15 |
| 9 | Baa, Baa, Black Sheep | shifted +5 st | -14 cents | 8 / 32 cents | 6 / 30 cents | 0:14 | 38 | 1 | 1 | 18 |

Length is the whole song in SING, every verse. Notes are the first verse's (PLAY).
Tunes: a verse can have a tune of its own, the same notes split or joined to fit its words.

Distinct TIA tones: 33. Music data: 1572 bytes.
Distinct text lines: 339 (10170 bytes).

Bank 0: 2389 of the 2389 bytes left after the code used; 0 free.
Bank 1: 1213 of the 1217 bytes left after the code used; 4 free.
Bank 2: 484 of the 496 bytes left after the code used; 12 free.
Bank 3: 2802 of the 2806 bytes left after the code used; 4 free.
Bank 4: 3946 of the 3946 bytes left after the code used; 0 free.
Bank 5: 2231 of the 3946 bytes left after the code used; 1715 free.
Bank 6: 1572 of the 3946 bytes left after the code used; 2374 free.
Bank 7: 0 of the 577 bytes left after the code used; 577 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F5A0; digits, picture and tables $F600-$F69E; words from $F69F.
Logic bank: program and tables end at $FDB3; words from there. Music: bank 6, $F08A, 1572 bytes.
Pictures: 36 sprites (64 frames), 4 scenes, 47 items on 4 chooser pages. bank 1: code $F0A0-$F3ED, data to $FB32; bank 2: code $F0A0-$F4B1, data to $FE03; bank 3: code $F0A0-$F268, data to $F4FD.
RAM: variables end at $00F0; 16 bytes left for the stack.
ROM: build/two-voices-nursery-rhymes.bin, 32768 bytes (F4); about 4686 bytes free in all.
