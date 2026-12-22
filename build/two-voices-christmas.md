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
Distinct text lines: 457 (13710 bytes).

Bank 0: 2379 of the 2383 bytes left after the code used; 4 free.
Bank 1: 592 of the 610 bytes left after the code used; 18 free.
Bank 2: 377 of the 395 bytes left after the code used; 18 free.
Bank 3: 2583 of the 2601 bytes left after the code used; 18 free.
Bank 4: 3922 of the 3946 bytes left after the code used; 24 free.
Bank 5: 3920 of the 3946 bytes left after the code used; 26 free.
Bank 6: 3936 of the 3946 bytes left after the code used; 10 free.
Bank 7: 604 of the 715 bytes left after the code used; 111 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F5C0; digits, picture and tables $F600-$F6A4; words from $F6A5.
Logic bank: program and tables end at $FD29; words from there. Music: bank 6, $F08A, 1696 bytes.
Pictures: 53 sprites (80 frames), 5 scenes, 66 items on 5 chooser pages. bank 1: code $F0A0-$F3E2, data to $FD91; bank 2: code $F0A0-$F4B1, data to $FE68; bank 3: code $F0A0-$F268, data to $F5CA.
RAM: variables end at $00F0; 16 bytes left for the stack.
ROM: build/two-voices-christmas.bin, 32768 bytes (F4); about 229 bytes free in all.
