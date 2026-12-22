# CLASSICS: build report

Cartridge: 32K (F4), 8 banks of 4K. Bank 7 holds the program, bank 6 the music (3566 bytes) and words, bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Tunes | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|-------|
| 1 | Ode to Joy | shifted +7 st | -16 cents | 9 / 25 cents | 7 / 32 cents | 1:29 | 172 | 1 | 1 | 28 |
| 2 | Fur Elise | shifted -7 st | -4 cents | 18 / 50 cents | 14 / 21 cents | 0:48 | 186 | 1 | 1 | 30 |
| 3 | The Blue Danube | shifted -5 st | -14 cents | 12 / 40 cents | 9 / 30 cents | 1:20 | 169 | 1 | 1 | 25 |
| 4 | Can-Can | shifted -1 st | +16 cents | 11 / 32 cents | 20 / 27 cents | 0:25 | 95 | 1 | 1 | 15 |
| 5 | Morning | shifted -4 st | -4 cents | 14 / 50 cents | 10 / 20 cents | 0:16 | 48 | 1 | 1 | 8 |
| 6 | The Entertainer | shifted -6 st | -10 cents | 18 / 45 cents | 29 / 52 cents | 0:43 | 175 | 1 | 1 | 33 |
| 7 | Eine kleine Nachtmusik | shifted -5 st | -14 cents | 11 / 32 cents | 5 / 11 cents | 0:18 | 60 | 1 | 1 | 11 |
| 8 | In the Hall of the Mountain King | shifted -7 st | +16 cents | 17 / 34 cents | 14 / 27 cents | 0:41 | 152 | 1 | 1 | 24 |
| 9 | William Tell Overture | shifted -7 st | -12 cents | 5 / 28 cents | 6 / 28 cents | 0:13 | 84 | 1 | 1 | 15 |

Length is the whole song in SING, every verse. Notes are the first verse's (PLAY).
Tunes: a verse can have a tune of its own, the same notes split or joined to fit its words.

Distinct TIA tones: 50. Music data: 3566 bytes.
Distinct text lines: 69 (2070 bytes).

Bank 0: 2304 of the 2307 bytes left after the code used; 3 free.
Bank 1: 1304 of the 1304 bytes left after the code used; 0 free.
Bank 2: 126 of the 400 bytes left after the code used; 274 free.
Bank 3: 0 of the 2743 bytes left after the code used; 2743 free.
Bank 4: 0 of the 3946 bytes left after the code used; 3946 free.
Bank 5: 0 of the 3946 bytes left after the code used; 3946 free.
Bank 6: 3566 of the 3946 bytes left after the code used; 380 free.
Bank 7: 0 of the 661 bytes left after the code used; 661 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F640; digits, picture and tables $F640-$F6F0; words from $F6F1.
Logic bank: program and tables end at $FD5F; words from there. Music: bank 6, $F08A, 3566 bytes.
Pictures: 35 sprites (59 frames), 4 scenes, 47 items on 6 chooser pages. bank 1: code $F0A0-$F3DF, data to $FADB; bank 2: code $F0A0-$F527, data to $FE63; bank 3: code $F0A0-$F280, data to $F53C.
RAM: variables end at $00F0; 16 bytes left for the stack.
ROM: build/two-voices-classics.bin, 32768 bytes (F4); about 11953 bytes free in all.
