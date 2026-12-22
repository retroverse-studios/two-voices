# MUSIC HALL: build report

Cartridge: 32K (F4), 8 banks of 4K. Bank 7 holds the program, bank 6 the music (2920 bytes) and words, bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Tunes | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|-------|
| 1 | Daisy Bell | shifted -10 st | -10 cents | 10 / 28 cents | 27 / 53 cents | 3:32 | 110 | 3 | 1 | 138 |
| 2 | Oh! I Do Like to Be Beside the Seaside | shifted +9 st | +0 cents | 15 / 20 cents | 29 / 43 cents | 2:34 | 193 | 2 | 2 | 170 |
| 3 | In the Good Old Summer Time | shifted -8 st | -14 cents | 12 / 32 cents | 14 / 54 cents | 2:21 | 129 | 2 | 1 | 118 |
| 4 | Waiting at the Church | shifted +7 st | -12 cents | 13 / 30 cents | 11 / 30 cents | 2:00 | 152 | 2 | 2 | 116 |

Length is the whole song in SING, every verse. Notes are the first verse's (PLAY).
Tunes: a verse can have a tune of its own, the same notes split or joined to fit its words.

Distinct TIA tones: 36. Music data: 2920 bytes.
Distinct text lines: 410 (12300 bytes).

Bank 0: 2288 of the 2313 bytes left after the code used; 25 free.
Bank 1: 1531 of the 1549 bytes left after the code used; 18 free.
Bank 2: 534 of the 553 bytes left after the code used; 19 free.
Bank 3: 2799 of the 2815 bytes left after the code used; 16 free.
Bank 4: 3866 of the 3946 bytes left after the code used; 80 free.
Bank 5: 2738 of the 3946 bytes left after the code used; 1208 free.
Bank 6: 2920 of the 3946 bytes left after the code used; 1026 free.
Bank 7: 0 of the 789 bytes left after the code used; 789 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F640; digits, picture and tables $F640-$F6EA; words from $F6EB.
Logic bank: program and tables end at $FCDF; words from there. Music: bank 6, $F08A, 2920 bytes.
Pictures: 30 sprites (51 frames), 3 scenes, 41 items on 4 chooser pages. bank 1: code $F0A0-$F3DF, data to $F9E6; bank 2: code $F0A0-$F527, data to $FDCA; bank 3: code $F0A0-$F280, data to $F4F4.
RAM: variables end at $00F0; 16 bytes left for the stack.
ROM: build/two-voices-music-hall.bin, 32768 bytes (F4); about 3181 bytes free in all.
