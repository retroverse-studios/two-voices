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
Distinct text lines: 449 (13470 bytes).

Bank 0: 2368 of the 2377 bytes left after the code used; 9 free.
Bank 1: 1306 of the 1310 bytes left after the code used; 4 free.
Bank 2: 494 of the 514 bytes left after the code used; 20 free.
Bank 3: 2796 of the 2814 bytes left after the code used; 18 free.
Bank 4: 3927 of the 3946 bytes left after the code used; 19 free.
Bank 5: 3922 of the 3946 bytes left after the code used; 24 free.
Bank 6: 3922 of the 3946 bytes left after the code used; 24 free.
Bank 7: 479 of the 614 bytes left after the code used; 135 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F5C0; digits, picture and tables $F600-$F6AA; words from $F6AB.
Logic bank: program and tables end at $FD8E; words from there. Music: bank 6, $F08A, 2256 bytes.
Pictures: 32 sprites (55 frames), 4 scenes, 43 items on 7 chooser pages. bank 1: code $F0A0-$F3ED, data to $FAD5; bank 2: code $F0A0-$F4B1, data to $FDF1; bank 3: code $F0A0-$F268, data to $F4F5.
RAM: variables end at $00F0; 16 bytes left for the stack.
ROM: build/two-voices-hymns.bin, 32768 bytes (F4); about 253 bytes free in all.
