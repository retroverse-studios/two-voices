# WORLD SONGS: build report

Cartridge: 32K (F4), 8 banks of 4K. Bank 7 holds the program, bank 6 the music (2980 bytes) and words, bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Tunes | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|-------|
| 1 | Sur le Pont d'Avignon | shifted +7 st | -16 cents | 6 / 34 cents | 4 / 9 cents | 0:30 | 70 | 2 | 2 | 36 |
| 2 | Funiculi, Funicula | shifted +5 st | -14 cents | 12 / 49 cents | 18 / 46 cents | 1:55 | 127 | 2 | 1 | 89 |
| 3 | Sakura Sakura | shifted +7 st | -14 cents | 6 / 26 cents | 5 / 30 cents | 1:37 | 51 | 2 | 1 | 28 |
| 4 | Alouette | shifted -7 st | -12 cents | 10 / 30 cents | 5 / 28 cents | 1:49 | 59 | 6 | 1 | 115 |
| 5 | Molly Malone | shifted +1 st | -42 cents | 10 / 33 cents | 9 / 45 cents | 0:51 | 72 | 3 | 3 | 86 |
| 6 | Muss i denn | shifted -7 st | -14 cents | 7 / 40 cents | 4 / 30 cents | 0:46 | 86 | 2 | 1 | 71 |
| 7 | Santa Lucia | shifted +4 st | -14 cents | 9 / 32 cents | 10 / 54 cents | 1:56 | 98 | 3 | 1 | 96 |
| 8 | La Cucaracha | shifted +11 st | +18 cents | 9 / 31 cents | 29 / 57 cents | 1:08 | 66 | 3 | 3 | 59 |
| 9 | Loch Lomond | shifted -8 st | +0 cents | 15 / 18 cents | 26 / 40 cents | 1:47 | 91 | 3 | 1 | 104 |

Length is the whole song in SING, every verse. Notes are the first verse's (PLAY).
Tunes: a verse can have a tune of its own, the same notes split or joined to fit its words.

Distinct TIA tones: 46. Music data: 2980 bytes.
Distinct text lines: 407 (12210 bytes).

Bank 0: 2371 of the 2389 bytes left after the code used; 18 free.
Bank 1: 1386 of the 1406 bytes left after the code used; 20 free.
Bank 2: 419 of the 437 bytes left after the code used; 18 free.
Bank 3: 2809 of the 2813 bytes left after the code used; 4 free.
Bank 4: 3921 of the 3946 bytes left after the code used; 25 free.
Bank 5: 3926 of the 3946 bytes left after the code used; 20 free.
Bank 6: 3934 of the 3946 bytes left after the code used; 12 free.
Bank 7: 0 of the 727 bytes left after the code used; 727 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F5A0; digits, picture and tables $F600-$F69E; words from $F69F.
Logic bank: program and tables end at $FD1D; words from there. Music: bank 6, $F08A, 2980 bytes.
Pictures: 32 sprites (55 frames), 5 scenes, 44 items on 4 chooser pages. bank 1: code $F0A0-$F3ED, data to $FA75; bank 2: code $F0A0-$F4B1, data to $FE3E; bank 3: code $F0A0-$F268, data to $F4F6.
RAM: variables end at $00F0; 16 bytes left for the stack.
ROM: build/two-voices-around-the-world.bin, 32768 bytes (F4); about 844 bytes free in all.
