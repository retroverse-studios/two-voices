# BUSH SONGS: build report

Cartridge: 32K (F4), 8 banks of 4K. Bank 7 holds the program, bank 6 the music (2102 bytes) and words, bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Tunes | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|-------|
| 1 | Waltzing Matilda | shifted -8 st | -12 cents | 10 / 42 cents | 26 / 52 cents | 2:16 | 90 | 4 | 3 | 141 |
| 2 | Click Go the Shears | shifted +7 st | -14 cents | 10 / 34 cents | 6 / 30 cents | 2:32 | 92 | 5 | 5 | 184 |
| 3 | Botany Bay | shifted +6 st | -14 cents | 7 / 32 cents | 4 / 30 cents | 3:11 | 80 | 5 | 1 | 152 |
| 4 | Bound for South Australia | shifted -7 st | -16 cents | 9 / 26 cents | 21 / 44 cents | 3:34 | 54 | 8 | 1 | 160 |

Length is the whole song in SING, every verse. Notes are the first verse's (PLAY).
Tunes: a verse can have a tune of its own, the same notes split or joined to fit its words.

Distinct TIA tones: 28. Music data: 2102 bytes.
Distinct text lines: 381 (11430 bytes).

Bank 0: 2306 of the 2310 bytes left after the code used; 4 free.
Bank 1: 1350 of the 1369 bytes left after the code used; 19 free.
Bank 2: 542 of the 564 bytes left after the code used; 22 free.
Bank 3: 2751 of the 2769 bytes left after the code used; 18 free.
Bank 4: 3933 of the 3946 bytes left after the code used; 13 free.
Bank 5: 2904 of the 3946 bytes left after the code used; 1042 free.
Bank 6: 2102 of the 3946 bytes left after the code used; 1844 free.
Bank 7: 0 of the 662 bytes left after the code used; 662 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F640; digits, picture and tables $F640-$F6ED; words from $F6EE.
Logic bank: program and tables end at $FD5E; words from there. Music: bank 6, $F08A, 2102 bytes.
Pictures: 33 sprites (59 frames), 4 scenes, 45 items on 5 chooser pages. bank 1: code $F0A0-$F3DF, data to $FA9A; bank 2: code $F0A0-$F527, data to $FDBF; bank 3: code $F0A0-$F280, data to $F522.
RAM: variables end at $00F0; 16 bytes left for the stack.
ROM: build/two-voices-bush-songs.bin, 32768 bytes (F4); about 3624 bytes free in all.
