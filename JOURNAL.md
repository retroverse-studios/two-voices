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

## 2026-12-20: Version 2 built: words, the ball, PLAY, and a second volume

**The 262-line fix.** The test emulation's model of the console's timer dropped its first count one step late. The cartridge's two timer values had been tuned against it, so they were one short: the studio's checker counted 260 lines a frame, the project's emulation 262. With the emulation fixed and both values raised by one (44 and 36 in version 1), both emulators counted 262. Version 2 uses 44 and 35, measured the same way.

**What was built.**

- One engine, one song file a volume, one ROM a volume. `tools/build.py christmas` builds `build/two-voices-christmas.bin`.
- Five screens: title, menu, SING, PLAY and result, with the controls the design asked for.
- Every line of words is drawn by the compiler as a 48-pixel picture. The cartridge only copies pictures to the screen.
- The ball hops from syllable to syllable along an arc and lands as each note starts.
- PLAY: notes fall in three lanes by pitch; a missed note is silent and the bass plays on; the left difficulty switch at B makes it one lane.
- Christmas has seven songs, with *Deck the Den* to the Deck the Halls tune. Sea Shanties has five.

**What was hard.**

- Space. Each line of words is a 30-byte picture, and Christmas has 303 different lines: about 9K before the words are matched to notes. A plain 8K layout could not hold them, so the program was split: the screen-drawing code lives in the first bank, the program and music in the last, and a short piece of code that draws one line of words sits at the same address in every bank. That piece switches to whichever bank holds the line, draws it, and switches back. Words fill every gap in every bank. Christmas still needed 16K, and Good King Wenceslas lost its third verse. Sea Shanties fits in 8K with three verses left out.
- The 48-pixel text. The first build drew garbled right-hand columns. The block's left edge was 3 pixels too far left of the range the 48-pixel trick needs. Moving it to x 58 fixed it in both emulators.
- The ball. Both emulators showed it one pixel left of where the players show for the same position, so its position is one less.
- Timing PLAY. Notes are kept in 4-frame slots, so a press counts as a hit from about 6 frames early to 9 late. The checks press 4 early, 5 late, and 12 late, and the last only on notes with no other note right after.

**Choices.**

- The narrow font, not the six-letter fallback. In the emulators' pictures the narrow letters read clearly, and the wide font would have needed about twice as many lines and twice the ROM. `preview/christmas/font-compare.png` shows both. Readability on a real TV is still to be seen.
- Words that are too long for a line break at a syllable with a hyphen (RIGHT-EOUS- / NESS).
- The tuning search now avoids any melody note more than 50 cents out. That changed We Wish You a Merry Christmas: its worst note went from 60 cents to 34.
- For Sea Shanties: tunes from public-domain scores on flutetunes.com and two ABC files on Mainly Norfolk (from the BBC's *Singing Together*), with the traditional words. Spanish Ladies keeps its first verse; Drunken Sailor, Blow the Man Down and Shenandoah keep two; Leave Her Johnny one.

**What the checks showed.** Every check passed for both volumes. Every frame was 262 lines on every screen in the project's emulation and in the studio's checker. In SING the ball was on the middle of every syllable of every verse as its note started. In PLAY a perfect run scored 100%, no input 0%, and the one-lane setting 100% with fire alone.

**Not settled.** Where a syllable is held over several notes is a guess in places: Good King Wenceslas's last line, the second "heav-en-ly" in Silent Night, a few holds in Hark!, and in the shanties Spanish Ladies' "thirty-five leagues" and Shenandoah's "away". The Christmas build leaves out Jingle Bells' second verse.
