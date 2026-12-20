# CHRISTMAS: build report

Cartridge: 16K (F6), 4 banks of 4K. Bank 3 holds the program and the music; bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|
| 1 | Jingle Bells | shifted -3 st | -10 cents | 8 / 28 cents | 33 / 53 cents | 43 s a verse | 97 | 1 | 36 |
| 2 | We Wish You a Merry Christmas | shifted -8 st | +16 cents | 12 / 34 cents | 24 / 71 cents | 20 s a verse | 52 | 2 | 38 |
| 3 | Deck the Halls | shifted +6 st | +12 cents | 14 / 28 cents | 30 / 63 cents | 21 s a verse | 68 | 3 | 65 |
| 4 | Good King Wenceslas | shifted +7 st | -16 cents | 6 / 34 cents | 4 / 9 cents | 27 s a verse | 53 | 2 | 49 |
| 5 | Silent Night | shifted -7 st | -2 cents | 14 / 48 cents | 13 / 58 cents | 38 s a verse | 47 | 3 | 53 |
| 6 | Hark! The Herald Angels Sing | shifted -10 st | -10 cents | 10 / 28 cents | 23 / 53 cents | 32 s a verse | 76 | 3 | 98 |
| 7 | Deck the Den | shifted +6 st | +12 cents | 14 / 28 cents | 30 / 63 cents | 21 s a verse | 68 | 3 | 65 |

Distinct TIA tones: 42. Music data: 1292 bytes.
Distinct text lines: 303 (9090 bytes).

Bank 0: 2850 of the 2878 bytes left for words used; 28 free.
Bank 1: 3956 of the 3983 bytes left for words used; 27 free.
Bank 2: 3963 of the 3983 bytes left for words used; 20 free.
Bank 3: 364 of the 413 bytes left for words used; 49 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F066.
Bank 0: kernels end at $F400; digits, picture and tables $F400-$F4B7; words from $F4B8.
Logic bank: program and music end at $FE59; words from there.
RAM: variables end at $00EA; 22 bytes left for the stack.
ROM: build/two-voices-christmas.bin, 16384 bytes (F6); about 124 bytes free in all.
