# ORIGINALS: build report

Cartridge: 32K (F4), 8 banks of 4K. Bank 7 holds the program, bank 6 the music (1079 bytes) and words, bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Tunes | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|-------|
| 1 | The Odd Sock | shifted -7 st | -18 cents | 10 / 24 cents | 25 / 42 cents | 0:22 | 28 | 3 | 1 | 33 |
| 2 | Rain on the Roof | shifted -3 st | -14 cents | 6 / 40 cents | 6 / 40 cents | 0:46 | 42 | 3 | 1 | 57 |
| 3 | Pass It On | shifted +9 st | +0 cents | 15 / 20 cents | 34 / 43 cents | 1:00 | 55 | 3 | 1 | 56 |
| 4 | Toast It Slow | shifted -5 st | -12 cents | 10 / 30 cents | 6 / 28 cents | 1:19 | 53 | 3 | 1 | 62 |
| 5 | Sleepy House | shifted +11 st | +18 cents | 10 / 31 cents | 23 / 57 cents | 2:20 | 55 | 3 | 1 | 61 |
| 6 | The Tidy-Up March | shifted +9 st | +0 cents | 16 / 20 cents | 32 / 43 cents | 1:08 | 49 | 3 | 1 | 59 |

Length is the whole song in SING, every verse. Notes are the first verse's (PLAY).
Tunes: a verse can have a tune of its own, the same notes split or joined to fit its words.

Distinct TIA tones: 32. Music data: 1079 bytes.
Distinct text lines: 276 (8280 bytes).

Bank 0: 2361 of the 2380 bytes left after the code used; 19 free.
Bank 1: 1369 of the 1388 bytes left after the code used; 19 free.
Bank 2: 210 of the 215 bytes left after the code used; 5 free.
Bank 3: 2794 of the 2812 bytes left after the code used; 18 free.
Bank 4: 3157 of the 3946 bytes left after the code used; 789 free.
Bank 5: 0 of the 3946 bytes left after the code used; 3946 free.
Bank 6: 1079 of the 3946 bytes left after the code used; 2867 free.
Bank 7: 0 of the 810 bytes left after the code used; 810 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F5C0; digits, picture and tables $F600-$F6A7; words from $F6A8.
Logic bank: program and tables end at $FCCA; words from there. Music: bank 6, $F08A, 1079 bytes.
Pictures: 31 sprites (53 frames), 5 scenes, 44 items on 6 chooser pages. bank 1: code $F0A0-$F3E2, data to $FA87; bank 2: code $F0A0-$F4B1, data to $FF1C; bank 3: code $F0A0-$F268, data to $F4F7.
RAM: variables end at $00F0; 16 bytes left for the stack.
ROM: build/two-voices-originals.bin, 32768 bytes (F4); about 8473 bytes free in all.
