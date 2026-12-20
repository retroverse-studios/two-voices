# SEA SHANTIES: build report

Cartridge: 8K (F8), 2 banks of 4K. Bank 1 holds the program and the music; bank 0 the screens.

| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Lines |
|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|
| 1 | Drunken Sailor | shifted -7 st | -4 cents | 12 / 50 cents | 12 / 21 cents | 13 s a verse | 63 | 2 | 50 |
| 2 | Spanish Ladies | shifted +0 st | +0 cents | 12 / 18 cents | 31 / 57 cents | 22 s a verse | 51 | 1 | 18 |
| 3 | Blow the Man Down | shifted -8 st | -10 cents | 9 / 28 cents | 26 / 53 cents | 10 s a verse | 41 | 2 | 33 |
| 4 | Leave Her Johnny | shifted -12 st | -16 cents | 6 / 16 cents | 37 / 44 cents | 13 s a verse | 34 | 1 | 12 |
| 5 | Shenandoah | shifted -5 st | +2 cents | 16 / 19 cents | 36 / 73 cents | 29 s a verse | 38 | 2 | 33 |

Distinct TIA tones: 32. Music data: 696 bytes.
Distinct text lines: 106 (3180 bytes).

Bank 0: 2872 of the 2878 bytes left for words used; 6 free.
Bank 1: 1044 of the 1131 bytes left for words used; 87 free.

Error is measured after the detune, so it is how far each note sits from
the song's own (slightly shifted) tuning: what your ear actually judges.
Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note.

Common code (every bank): $F000-$F066.
Bank 0: kernels end at $F400; digits, picture and tables $F400-$F4B7; words from $F4B8.
Logic bank: program and music end at $FB8B; words from there.
RAM: variables end at $00EA; 22 bytes left for the stack.
ROM: build/two-voices-sea-shanties.bin, 8192 bytes (F8); about 93 bytes free in all.
