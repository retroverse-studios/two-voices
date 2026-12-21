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
Distinct text lines: 406 (12180 bytes).

Bank 0: 2364 of the 2389 bytes left after the code used; 25 free.
Bank 1: 1482 of the 1501 bytes left after the code used; 19 free.
Bank 2: 633 of the 637 bytes left after the code used; 4 free.
Bank 3: 2823 of the 2846 bytes left after the code used; 23 free.
Bank 4: 3690 of the 3946 bytes left after the code used; 256 free.
Bank 5: 3690 of the 3946 bytes left after the code used; 256 free.
Bank 6: 2950 of the 3946 bytes left after the code used; 996 free.
Bank 7: 0 of the 1034 bytes left after the code used; 1034 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F5A0; digits, picture and tables $F600-$F69E; words from $F69F.
Logic bank: program and tables end at $FBEA; words from there. Music: bank 6, $F08A, 2920 bytes.
Pictures: 30 sprites (50 frames), 3 scenes, 40 items on 4 chooser pages. bank 1: code $F0A0-$F3ED, data to $FA16; bank 2: code $F0A0-$F4B1, data to $FD76; bank 3: code $F0A0-$F268, data to $F4D5.
RAM: variables end at $00F0; 16 bytes left for the stack.
ROM: build/two-voices-music-hall.bin, 32768 bytes (F4); about 2613 bytes free in all.
