# Journal

Raw notes for a later account of how this was made.

## 2026-12-20: Under git, and a name

Michael had built a 4K cartridge that plays six public-domain carols on the 2600's two sound channels, with a Christmas tree whose lights change with the tune, in a folder called atari-carols. He asked for a name, git and GitHub, an audit, a title page to choose a carol, the words on screen in place of the carol number, and a bouncing ball, so the cart becomes a karaoke cart.

**The audit.** It built, and its own 11 tests passed. A fresh dasm build matched the ROM apart from the unused space (zeros from the fallback assembler, $FF from dasm). A second, independent emulator, the one in the studio's 2600 checker, counted 260 lines a frame, not 262; the cart's own test emulation is homemade and counted 262. 1.8K of the 4K was free, not enough for titles and the words of six carols.

**Ideas talked through.** Public-domain songs only: the rock, jazz and country songs people know are nearly all under copyright. Volumes that fit: Christmas, sea shanties (Wake Diver), western and campfire songs (Last Spur), party songs, classical pieces, ragtime. A second mode like Guitar Hero: notes fall and you press fire on the beat.

**What he decided.**

- The name **Two Voices**, after the TIA's two sound channels and as a sister to Third Voice. Each cartridge is a volume: *Two Voices: Christmas* first.
- Build the series engine and the play mode now, not only the Christmas cart.
- Words two lines of six letters at a time, with the ball hopping from syllable to syllable.
- The cart's instrumental carols go to Third Voice's Seasons album for Switchbox Radio's Christmas playlist.
- How it was made, for `AI-USE.md`: generative AI models under his direction, like the other carts.
