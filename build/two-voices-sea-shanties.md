# SEA SHANTIES: build report

Cartridge: 32K (F4), 8 banks of 4K. Bank 7 holds the program, bank 6 the music (1027 bytes) and words, bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Tunes | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|-------|
| 1 | Drunken Sailor | shifted -7 st | -4 cents | 12 / 50 cents | 12 / 21 cents | 1:07 | 63 | 5 | 2 | 125 |
| 2 | Spanish Ladies | shifted +0 st | +0 cents | 12 / 18 cents | 31 / 57 cents | 3:50 | 51 | 10 | 2 | 200 |
| 3 | Blow the Man Down | shifted -8 st | -10 cents | 9 / 28 cents | 26 / 53 cents | 1:46 | 41 | 10 | 2 | 168 |
| 4 | Leave Her Johnny | shifted -12 st | -16 cents | 6 / 16 cents | 37 / 44 cents | 0:53 | 34 | 4 | 1 | 53 |
| 5 | Shenandoah | shifted -5 st | +2 cents | 16 / 19 cents | 36 / 73 cents | 1:59 | 38 | 4 | 1 | 67 |

Length is the whole song in SING, every verse. Notes are the first verse's (PLAY).
Tunes: a verse can have a tune of its own, the same notes split or joined to fit its words.

Distinct TIA tones: 32. Music data: 1027 bytes.
Distinct text lines: 321 (9630 bytes).

Bank 0: 2622 of the 2640 bytes left after the code used; 18 free.
Bank 1: 90 of the 101 bytes left after the code used; 11 free.
Bank 2: 822 of the 843 bytes left after the code used; 21 free.
Bank 3: 2423 of the 2441 bytes left after the code used; 18 free.
Bank 4: 3926 of the 3946 bytes left after the code used; 20 free.
Bank 5: 2630 of the 3946 bytes left after the code used; 1316 free.
Bank 6: 1027 of the 3946 bytes left after the code used; 2919 free.
Bank 7: 0 of the 1320 bytes left after the code used; 1320 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F089.
Bank 0: kernels end at $F520; digits, picture and tables $F520-$F5A3; words from $F5A4.
Logic bank: program and tables end at $FACC; words from there. Music: bank 6, $F08A, 1027 bytes.
Pictures: 70 sprites (104 frames), 2 scenes, 79 items on 6 chooser pages. bank 1: code $F0A0-$F3EB, data to $FF8E; bank 2: code $F0A0-$F45B, data to $FCA8; bank 3: code $F0A0-$F268, data to $F66A.
RAM: variables end at $00EF; 17 bytes left for the stack.
ROM: build/two-voices-sea-shanties.bin, 32768 bytes (F4); about 5643 bytes free in all.
