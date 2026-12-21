# CHRISTMAS: build report

Cartridge: 32K (F4), 8 banks of 4K. Bank 7 holds the program, bank 6 the music (1696 bytes) and words, bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Tunes | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|-------|
| 1 | Jingle Bells | shifted -3 st | -10 cents | 8 / 28 cents | 33 / 53 cents | 2:52 | 97 | 4 | 3 | 150 |
| 2 | We Wish You a Merry Christmas | shifted -8 st | +16 cents | 12 / 34 cents | 24 / 71 cents | 0:39 | 52 | 2 | 1 | 38 |
| 3 | Deck the Halls | shifted +6 st | +12 cents | 14 / 28 cents | 30 / 63 cents | 1:05 | 68 | 3 | 1 | 65 |
| 4 | Good King Wenceslas | shifted +7 st | -16 cents | 6 / 34 cents | 4 / 9 cents | 2:19 | 53 | 5 | 1 | 131 |
| 5 | Silent Night | shifted -7 st | -2 cents | 14 / 48 cents | 13 / 58 cents | 1:56 | 47 | 3 | 1 | 53 |
| 6 | Hark! The Herald Angels Sing | shifted -10 st | -10 cents | 10 / 28 cents | 23 / 53 cents | 1:37 | 76 | 3 | 1 | 98 |
| 7 | Deck the Den | shifted +6 st | +12 cents | 14 / 28 cents | 30 / 63 cents | 1:05 | 68 | 3 | 1 | 65 |

Length is the whole song in SING, every verse. Notes are the first verse's (PLAY).
Tunes: a verse can have a tune of its own, the same notes split or joined to fit its words.

Distinct TIA tones: 42. Music data: 1696 bytes.
Distinct text lines: 445 (13350 bytes).

Bank 0: 2620 of the 2643 bytes left after the code used; 23 free.
Bank 1: 703 of the 707 bytes left after the code used; 4 free.
Bank 2: 444 of the 462 bytes left after the code used; 18 free.
Bank 3: 2590 of the 2608 bytes left after the code used; 18 free.
Bank 4: 3919 of the 3946 bytes left after the code used; 27 free.
Bank 5: 3935 of the 3946 bytes left after the code used; 11 free.
Bank 6: 3742 of the 3946 bytes left after the code used; 204 free.
Bank 7: 0 of the 1370 bytes left after the code used; 1370 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F520; digits, picture and tables $F520-$F5A0; words from $F5A1.
Logic bank: program and tables end at $FA9A; words from there. Music: bank 6, $F08A, 1696 bytes.
Pictures: 53 sprites (79 frames), 5 scenes, 65 items on 5 chooser pages. bank 1: code $F0A0-$F3EB, data to $FD30; bank 2: code $F0A0-$F45B, data to $FE25; bank 3: code $F0A0-$F268, data to $F5C3.
RAM: variables end at $00EF; 17 bytes left for the stack.
ROM: build/two-voices-christmas.bin, 32768 bytes (F4); about 1675 bytes free in all.
