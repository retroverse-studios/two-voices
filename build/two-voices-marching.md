# MARCHING: build report

Cartridge: 32K (F4), 8 banks of 4K. Bank 7 holds the program, bank 6 the music (3348 bytes) and words, bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Tunes | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|-------|
| 1 | When Johnny Comes Marching Home | shifted +7 st | -18 cents | 10 / 23 cents | 12 / 39 cents | 1:19 | 57 | 4 | 1 | 91 |
| 2 | The Grand Old Duke of York | shifted +7 st | -16 cents | 11 / 24 cents | 19 / 41 cents | 0:14 | 62 | 1 | 1 | 26 |
| 3 | The British Grenadiers | shifted +7 st | -16 cents | 10 / 34 cents | 5 / 9 cents | 0:34 | 67 | 2 | 1 | 43 |
| 4 | Yankee Doodle | shifted -6 st | -14 cents | 12 / 40 cents | 15 / 57 cents | 1:34 | 58 | 7 | 4 | 146 |
| 5 | It's a Long Way to Tipperary | shifted -10 st | -14 cents | 9 / 30 cents | 28 / 71 cents | 2:15 | 110 | 3 | 1 | 122 |
| 6 | Over There | shifted -9 st | -18 cents | 15 / 36 cents | 27 / 42 cents | 0:59 | 142 | 1 | 1 | 52 |
| 7 | Pack Up Your Troubles | shifted +2 st | -14 cents | 9 / 40 cents | 29 / 57 cents | 0:59 | 114 | 1 | 1 | 16 |
| 8 | The Stars and Stripes Forever | shifted +6 st | -14 cents | 15 / 32 cents | 5 / 30 cents | 0:34 | 73 | 1 | 1 | 10 |
| 9 | Colonel Bogey | shifted -5 st | -14 cents | 9 / 40 cents | 9 / 30 cents | 0:57 | 69 | 1 | 1 | 10 |

Length is the whole song in SING, every verse. Notes are the first verse's (PLAY).
Tunes: a verse can have a tune of its own, the same notes split or joined to fit its words.

Distinct TIA tones: 42. Music data: 3348 bytes.
Distinct text lines: 386 (11580 bytes).

Bank 0: 2368 of the 2386 bytes left after the code used; 18 free.
Bank 1: 1248 of the 1268 bytes left after the code used; 20 free.
Bank 2: 399 of the 417 bytes left after the code used; 18 free.
Bank 3: 2806 of the 2809 bytes left after the code used; 3 free.
Bank 4: 3942 of the 3946 bytes left after the code used; 4 free.
Bank 5: 3648 of the 3946 bytes left after the code used; 298 free.
Bank 6: 3348 of the 3946 bytes left after the code used; 598 free.
Bank 7: 0 of the 790 bytes left after the code used; 790 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F5A0; digits, picture and tables $F600-$F6A1; words from $F6A2.
Logic bank: program and tables end at $FCDE; words from there. Music: bank 6, $F08A, 3348 bytes.
Pictures: 34 sprites (58 frames), 4 scenes, 45 items on 5 chooser pages. bank 1: code $F0A0-$F3ED, data to $FAFF; bank 2: code $F0A0-$F4B1, data to $FE52; bank 3: code $F0A0-$F268, data to $F4FA.
RAM: variables end at $00F0; 16 bytes left for the stack.
ROM: build/two-voices-marching.bin, 32768 bytes (F4); about 1749 bytes free in all.
