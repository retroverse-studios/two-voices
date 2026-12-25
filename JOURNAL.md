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

## 2026-12-20: Full songs

Michael asked for full songs: every traditional verse back on both cartridges, as big a cartridge as that needs.

**What changed.**

- Both volumes are now 32K, with F4 bank switching (eight 4K banks). The build still takes the smallest size that holds a volume, 8K, 16K or 32K. No ARM chip and no extra RAM.
- The tunes moved out of the program's bank. They sit at the start of the free space in the bank before it, and the music engine reads each byte through a short routine that is the same in every bank (`FetchMusic`): switch to the tune's bank, read, switch back. Each verse's table says which bank its tune is in, so no bank number is fixed in the code. That leaves room for the program to grow, and keeps every piece of data findable by bank and address, which a later cartridge holding every volume will need.
- A verse can have a tune of its own. Jingle Bells' later verses have more syllables than the first ("A day or two ago, I thought I'd take a ride, and soon Miss Fanny Bright..."), so their tunes split a few long notes into a dotted half and a quarter, the way songbooks print them. All of a song's tunes are tuned together, so they share one key.
- The checks now count the verses in each song file apart from the compiler and check that SING sings every one, that each verse's notes start on its own tune's beats, and that the studio's checker and Stella both read the cartridge as F4.

**Verses, before and after.**

| Song | Before | After |
| --- | --- | --- |
| Jingle Bells | 1 | 4, each with the chorus |
| We Wish You a Merry Christmas | 2 | 2 |
| Deck the Halls | 3 | 3 |
| Good King Wenceslas | 2 | 5 |
| Silent Night | 3 | 3 |
| Hark! The Herald Angels Sing | 3 | 3 |
| Deck the Den | 3 | 3 |
| Drunken Sailor | 2 | 5 |
| Spanish Ladies | 1 | 5, each with the chorus |
| Blow the Man Down | 1 couplet and the chorus | 8 couplets, the chorus after the first and the last |
| Leave Her Johnny | 1 | 4 |
| Shenandoah | 2 | 4 |

**Where the words came from.** Jingle Bells and Good King Wenceslas: the texts on their Wikipedia pages (Pierpont's four verses as now sung; Neale's five). Spanish Ladies: Wikipedia gives Marryat's 1840 text with the lines usually sung beside it; the cartridge uses the usual lines. Drunken Sailor: the plug and scuppers verses as printed by Terry (1921), the razor verse as commonly sung. Blow the Man Down: the Paradise Street couplets documented from 19th-century sailors; the later Black Ball couplets were left for another time. Leave Her Johnny: the four verses that come with the *Singing Together* tune on Mainly Norfolk. Shenandoah: "'Tis seven years" as commonly sung, and Whall's 1910 "I long to hear you, across that wide and rolling river".

**Left out, and why.** We Wish You a Merry Christmas keeps two verses. A search found no printing of the figgy-pudding verses before Arthur Warrell's arrangement of 1935, so "We won't go until we get some" was not added, and the figgy-pudding verse already on the cartridge has the same open question. Drunken Sailor's "Put him in bed with the captain's daughter" was left out as not suited to a family singalong; it can go in if wanted. "Heave him by the leg in a runnin' bowline" and "Tie him to the taffrail" did not fit the tune without changing it more than the other verses do.

**Not settled.** Where a held syllable goes in the new verses is a guess in places: Spanish Ladies' verses 3 to 5 have several, and Jingle Bells' "lank, _ mis-fortune".

## 2026-12-20: sources, other cartridges, and where the series goes

Michael asked that every source be kept track of, along with the other cartridges that play songs and how this one is made. Two files now do that: SOURCES.md (each song's tune and words, songs left out and why, the other song cartridges, and the clean-room approach) and VOLUMES.md (every volume, built or planned).

**Other cartridges.** A search found carols on the 2600 before: Ben Larson's *A Very 2600 Christmas* (2011), whose joystick changes song much as version 1 does; *Reindeer Rescue* (2005), a game with seven carols as its music; the AtariAge holiday cartridges, including *Stella's Stocking*; and *Mean Santa*, a Christmas game whose source was later released. None found shows the words with a bouncing ball or has a play-along mode, and none has an open-source licence. Their code was not looked at.

**Decisions.** Michael chose: clean room; the cartridges open source; music only from the public domain or under CC0 or CC BY; full songs, with the cartridge as big as needed and no ARM chip; and, in the end, one cartridge holding every volume, as Wake Diver grew to 256K. Birthday and Party is the next volume. Happy Birthday to You is in the public domain (a US court in 2016; the EU from 2017), so it can go in. Kookaburra Sits in the Old Gum Tree and The Wheels on the Bus are still in copyright and stay out.

**A source corrected.** The song file said We Wish You a Merry Christmas was first printed in the late nineteenth century. Checking the full verses showed that the tune as sung today is first documented in Arthur Warrell's arrangement of 1935. It is free in the UK, the EU and Australia, but may stay protected in the United States until the end of 2030. SOURCES.md says so, and whether it stays is Michael's call.

## 2026-12-21: pictures, a chooser, and a parade

Michael asked for pictures to choose, like screen savers: Christmas scenes (a tree, a log fire, a snowman in snow, a house in snow with a lit window and chimney smoke, a dog in a Santa cap, Santa, a reindeer), Halloween ones (a pumpkin, a skeleton), a ship on the sea, and patterns (a moving rainbow, a circle growing out and in, flashes on the beat, a maze being drawn). Also sprites shown as tiles with their names, sprites from his own games, and sprites walking across the title.

**What was built.**

- **A sprite library.** `sprites/*.txt`, 168 sprites: 122 drawn for Two Voices and 46 taken from the studio's earlier games (Wake Diver, Keepers, Deep Six, Last Spur, Dot & Dash, Lot & Block, Stella's Evolution, Many Worlds). `make sheet` draws them all in `preview/sprites.png`. The reindeer is a plain reindeer. The arcade sprites (tank, alien, chalice, robot and the rest) are new drawings, not copies of any game's.
- **A picture band** at the top of the title, the menu and SING, showing a scene, a pattern, a sprite as six tiles, or one big sprite. Christmas has five scenes and Sea Shanties two (the ship rocking on the waves, and a lighthouse whose lamp follows the tune). The patterns are RAINBOW, CIRCLE OUT, CIRCLE IN, PULSE, FLASH and MAZE.
- **A chooser.** The menu's left and right now go SING, PLAY, PICTURE; fire on PICTURE opens pages of pictures, six to a row, with the name of the one under the cursor drawn letter by letter. A sprite can be shown as TILE or BIG.
- **A parade** of two sprites walking across the title. Each volume has four parades that take turns.

**Space.** The pictures need three banks of their own, so both volumes are now 32K F4 with banks laid out by role. The whole library does not fit in one bank, so each volume takes some tags: Christmas has the Christmas, party and arcade sprites (53); Sea Shanties the sea sprites, the ones from our games and eight arcade sprites (70). The Halloween sprites, the pumpkin and skeleton among them, are in the library but in no cartridge yet: they wait for a Halloween volume.

**Timing.** The hard part was keeping every frame at 262 lines. Moving a player took a different number of lines at different places on the screen, so it was rewritten to take the same time anywhere; the scene loop ran four cycles over the line; and the chooser's grid rows were two lines long each. The tests now put every picture on every screen and count the lines in both emulators.

**Not settled.** Which sprites each volume carries is a first choice, made to fit. Some of the drawn sprites are weaker than others (the sleigh, the butterfly, the trumpet). The plane and the jet are seen from above while the tank is side on.

## 2026-12-21: a series of cartridges

Michael played the carts in Stella and decided each volume stays a cartridge of its own: Two Voices is a series, not one big cartridge. The plan to combine the volumes is dropped. The aim now is a full set of singalong songs, volume by volume, starting with Birthday and Party.

## 2026-12-21: Birthday and Party built

The third volume, `songs/birthday-party.txt` and `scenes/birthday-party.txt`. On the cartridge it is called PARTY SONGS. It is 32K F4 like the others, with about 9,700 bytes free.

**The songs.** Six, every verse that suits a family singalong:

| Song | Verses | Notes |
| --- | --- | --- |
| Happy Birthday to You | 1 | The name is shown as `<NAME>`, for the singers to fill in |
| For He's a Jolly Good Fellow | 2 | The British form ("and so say all of us") and the American ("which nobody can deny"), each with its middle part |
| Auld Lang Syne | 5, each with the chorus | Burns's five verses, in his Scots |
| Pop Goes the Weasel | 5 | Three London verses, then the spool of thread and the cobbler's bench |
| Here We Go Round the Mulberry Bush | 6 | The bush, then Halliwell's five actions of 1849 |
| When the Saints Go Marching In | 6 | The refrain, four of Winsett's 1929 verses, the refrain again |

Each tune was transcribed note by note from the plain melody score on its Wikipedia page; SOURCES.md gives the earliest printing found for each tune and each set of words.

**Choices.**

- Happy Birthday has one verse. The added verses ("How old are you now?") have no early source.
- For He's a Jolly Good Fellow is often sung as the first eight bars only. The cartridge has the whole song, with the middle part ("and so say all of us" three times), whose tune is the "ne sait quand reviendra" lines of the French air.
- Auld Lang Syne keeps Burns's words ("cup o' kindness", "pint-stoup", "fiere") rather than an English version. The screen font has no semicolon, so Burns's semicolons are commas.
- Pop Goes the Weasel has many verses. The cartridge has the five most often sung in Britain and America.
- The Mulberry Bush ends every verse "on a cold and frosty morning", as Gomme gave it in 1894, not "so early in the morning". Later verses such as "brush our teeth" have no early source and were left out. The days-of-the-week set (Newell, 1883) would make the song twice as long, so it was left for another time.
- When the Saints Go Marching In: Winsett has five verses. "When the moon turns into blood" was left out as not suited to a children's party. The 1937 verses by Luther G. Presley are still in copyright outside the US, and the lines about drums and falling stars have no early source.
- Skip to My Lou and Oh Dear, What Can the Matter Be? are free to use, but no plain score of either tune could be fetched to work from (two tune sites refused automated reading). They are candidates for later.

**Pictures.** Three scenes:

- **Cake.** A two-tier cake with three candles. The flames change height with each note of the tune and their colours flicker. Balloons drift across the sky and confetti falls.
- **Party.** A table with presents under a line of bunting that sways. Party hats stand on the table and balloons drift past.
- **Fireworks.** Two bursts take turns over a town at night: a rocket rises, opens into a ring and fades. Their colours change with the tune.

The parades on the title: a monkey chasing a weasel ("round and round the cobbler's bench"); a teddy with three balloons; cupcakes and ice creams; a jack-in-the-box and presents.

New sprites, in `sprites/birthday.txt` with a new tag, `birthday`: weasel, monkey, teddy, jack-in-the-box (closed and popped), lollipop, jelly, confetti, firework, cup (for Auld Lang Syne), thistle and a mulberry bush. Three icons for the chooser are in `sprites/icons.txt`. The library now has 182 sprites. The cartridge carries the party, birthday, everyday and arcade sprites: 62 in all. The first weasel was drawn tall and looked like a dog; it was redrawn lower and longer.

**Fits of words to notes that are a guess.**

- Happy Birthday: `<NAME>` is held over two notes. A two-syllable name sung by the room will not match the ball exactly.
- For He's a Jolly Good Fellow, verse 2: "which nobody can deny" splits four dotted notes into eighths.
- Auld Lang Syne: "And we'll" (verses 2 and 5) and "mo-ny a" (verse 3) split notes. "Auld _ lang _ syne" holds the first two words over two notes each.
- Pop Goes the Weasel: verses 3 to 5 each split a note somewhere to fit an extra syllable ("A penny for a spool of thread" most of all).
- Mulberry Bush: "on a" shares one eighth note, split into two sixteenths. The action verses hold "clothes" and "shoes" over two notes.
- When the Saints: "Lord, I want to" fills the rest before "I want to" with "Lord". The sun verse splits two notes for "re-fus-es".

**Checks.** `make test` ran on all three volumes: every screen and every picture at 262 lines in both emulators, every verse sung, every note reached, the ball on each syllable, PLAY scoring as it should. The studio's checker, run by hand on the new cartridge for 1,500 frames through the title, menu and SING, also counted 262 lines in every frame. The Christmas and Sea Shanties ROMs rebuilt byte for byte the same after the library and tool changes.

**Not done.** The second voice singing a round was not tried here; it is a Nursery Rhymes idea (Row, Row, Row Your Boat; Frère Jacques).

## 2026-12-21: Nursery Rhymes built

The fourth volume, `songs/nursery-rhymes.txt` and `scenes/nursery-rhymes.txt`. On the cartridge it is called NURSERY: "NURSERY RHYMES" is too wide for the title line. It is 32K F4, with about 6,000 bytes free.

**The songs.** Nine, the most a volume holds:

| Song | Verses | Notes |
| --- | --- | --- |
| Twinkle, Twinkle, Little Star | 5 | Jane Taylor's five verses of 1806 |
| Mary Had a Little Lamb | 12 | Sarah Josepha Hale's three stanzas of 1830, two lines to a sung verse |
| Row, Row, Row Your Boat | 3 | The one verse, three times, as a round |
| Hickory Dickory Dock | 1 | |
| Frere Jacques | 2 | French, then English, as a round |
| Old MacDonald Had a Farm | 6 | Dogs, hens, ducks, cows, pigs and cats, the animals of the 1917 "Ohio" |
| London Bridge Is Falling Down | 11 | From falling down to "stone so strong" |
| Humpty Dumpty | 1 | |
| Baa, Baa, Black Sheep | 1 | |

Itsy Bitsy Spider is left out: its tune is first found in print in 1948 and its writer is not known, so it cannot be shown to be free everywhere. SOURCES.md has the rest of what was left out.

**Rounds.** The second voice sings Row, Row, Row Your Boat and Frere Jacques as a round, two bars behind. It was cheap: a `round:` line in the song file, about 50 lines in the song compiler, and no change to the cartridge's code, because the bass channel already plays whatever notes it is given. In the first verse the bass plays its chords for two bars, then the second voice comes in; in later verses the second voice is still finishing the verse before. At the end the second voice stops with the first, two bars short. The first try put the second voice an octave down with the bass's tones, and Frere Jacques came out 41 cents out on average, with one note 85 cents out. Letting a round's second voice use the lead's tones and range fixed it: both rounds now sit within 30 cents. The other volumes' cartridges came out byte for byte the same after the change.

**Choices.**

- Twinkle: Taylor's verses have four lines; the tune has six. Each verse ends by singing its own first two lines again, as the first verse does.
- Mary: Hale wrote "he" for the lamb, and the cartridge keeps her words. The sung form repeats the last words of each line ("Mary went, Mary went"). Where that would repeat half a word, the repeat uses other words from the line: "patiently, patiently" and "ran to her, ran to her".
- Old MacDonald: the words follow the 1917 "Ohio" (its animals and "here a bow, there a wow"), with the farmer's name and "E, I, E, I, O" as now sung. One verse at a time, not piling up the animals, as in 1917. The 1917 verse about an ass is left out.
- London Bridge: "falling down" and "my fair lady", as most sung, with the building verses from Halliwell and Gomme. The Belfast verses about a watchman were left out; their story goes on to a dog and a bone. The song ends with Halliwell's "Build it up with stone so strong, Huzza! 'twill last for ages long".
- Frere Jacques is spelled without its accent: the screen font has none.
- The order of the songs follows the scenes, since AUTO shows scene 1 for song 1, scene 2 for song 2 and so on round again: night for Twinkle, Frere Jacques and Baa Baa; farm for Mary and Old MacDonald; river for Row Row and London Bridge; clock for Hickory Dickory Dock and Humpty Dumpty.

**Pictures.** Four scenes:

- **Night.** Stars that twinkle with the tune, a full moon, hills, a twinkling star and a lamb walking.
- **Farm.** A red barn and a fence, clouds that drift, three black sheep walking and a hen.
- **River.** A stone bridge with arches over shimmering water, a rowing boat and ducks.
- **Clock.** A clock tower on a brick wall, its hands ticking with the tune, a mouse running down it, and Humpty Dumpty sitting on the wall.

Parades: Mary with her lamb behind; a farmer and three pigs; a dog and three black sheep; a cat chasing a mouse. New sprites, in `sprites/nursery.txt` with a new tag, `nursery`: Mary, lamb, black sheep, cow, pig, hen, mouse (and a head-down mouse for the clock scene), clock, Humpty Dumpty, star, rowing boat, bridge, bag of wool and farmer, plus four icons. The library now has 201 sprites. The first lamb and sheep had their heads too high and looked like llamas; they were redrawn lower. The cartridge carries the nursery and everyday sprites: 36.

**Fits of words to notes that are a guess.**

- Twinkle: "he could not see which way to go" and "and often through my curtains peep" each split a note.
- Mary: verses 2 to 12 split the first note, since Hale's lines have eight syllables and "Mary had a little lamb" seven.
- Hickory Dickory Dock: "the mouse ran up the clock" has fewer syllables than the notes; "mouse" and "up" each hold over two.
- London Bridge: the verses with longer lines (bricks and mortar, iron and steel, silver and gold, stole away, Huzza) split eighths into sixteenths.
- Old MacDonald: "here a bow, there a wow" and the like are sung as written in 1917.

**Checks.** `make test` ran on all four volumes with no failures, and on the Nursery cartridge again after the lamb and sheep were redrawn. The studio's checker, run by hand on the new cartridge for 1,500 frames through the title, menu and SING, counted 262 lines in every frame.

**A snag.** The build checks that no bytes in the cartridge look like another cartridge type's bank switching. After the sheep was redrawn one row shorter, a table of word lines happened to hold the bytes `85 3F` ("store to $3F", the sign of a 3F cartridge) twice, and the build stopped. Giving the sheep its ninth row back moved the table and cleared it.

## 2026-12-21: Options, LISTEN and a bigger picture

Michael played the Christmas cartridge in Stella and reported:

- In PLAY every note fell in the middle lane. Stella starts with the left difficulty switch at B, and B meant one lane. He set a rule for all his games: every console switch a game uses must also be on an options screen in the game, and the switch keeps working.
- The picture in SING was squashed into a strip. He wanted it bigger while singing.
- He wanted a mode just to listen: the picture over the whole screen, playing on by itself, round and round.
- In PLAY he wanted the notes to change colour as the streak grows, and the song to stop after too many misses in a row, with a warning first.

**What changed.**

- **Menu.** Two rows. Up and down choose the song; left and right choose the mode: SING, PLAY, LISTEN or OPTIONS. The PICTURE choice and the hint line are gone from the menu.
- **Options.** A screen of its own: LEVEL (EASY, NORMAL, HARD), PICTURE (fire opens the chooser, which comes back here), AFTER (STOP, NEXT, LOOP) and BACK. A marker sits beside the chosen line.
- **The left difficulty switch** now acts when it is moved: to B, EASY; to A, NORMAL. Where it sits at power-on does not count, so the cartridge always starts at NORMAL. The last change wins, the switch's or the options screen's. It is the only console switch the cartridge reads besides Select and Reset.
- **SING.** The picture is 120 lines tall, up from 80. Under it are the two lines of words with the ball's bands. The dim title line is gone to make room.
- **LISTEN.** The picture over the whole screen, 188 of the 192 lines, and every verse of the song. For the first seconds the band stops 20 lines short and the title shows at the bottom, 2 seconds a line; then it goes and the picture grows to fill the screen. Fire goes to the menu, Select plays the next song.
- **PLAY.** The notes are white, then yellow from a streak of 10, orange from 20, red from 30 and purple from 40; a miss turns them white. NORMAL stops after 10 misses in a row, HARD after 5. From 3 misses before that, the notes flash red. The result says FINISHED or STOPPED.

**Choices.**

- AFTER starts at LOOP. LISTEN is the mode for leaving on, as music in the background at a party or on Christmas Day; LOOP keeps it going with nobody at the joystick. STOP and NEXT are there for one song or one pass through the cartridge.
- EASY never stops early. It is the one-lane level for small children and first tries, and a song that stops would end it before the tune was heard. Its notes never flash.
- HARD's window is 4 frames early to 7 late; NORMAL's is 6 early to 9 late. The first try at HARD took 3 frames off the early side and only 1 off the late side. Moving it by a frame made it 2 tighter on each side.
- The warning flash is red for 8 frames, then the streak's colour for 8.
- A scene row is 8 lines in LISTEN, 6 in SING and 4 on the title. In LISTEN the bottom row (the ground, the sea) runs 20 lines further when the title goes. Patterns stay centred in every band. BIG sprites use up to 8 lines a row.
- Nothing was dropped from any cartridge. The new screens, the text lines for them and the bands' tables took about 1,100 bytes on each volume. Christmas has about 570 bytes left, Sea Shanties 4,500, Party Songs 8,600, Nursery 4,900.
- RAM: one new byte, `opts`, for LEVEL, AFTER and the switch's last reading. Everything else uses bytes the other screens leave free. The variables now end at $F0; the stack reaches $F3 at its deepest in the tests.

**What did not work at first.**

- The first taller band gave 253-line frames and a grey screen. The loop for the extra lines sat after the line loop's exit, so leaving the loop fell into it. Putting it before the line loop fixed it.
- The tables for BIG sprites in four band sizes did not fit in Sea Shanties' sprite bank. They now cover heights 1 to 16 rows, the tallest a sprite can be.
- LISTEN's frames came out 263 lines in both emulators. The way from the start of the frame into the band's kernel takes more than one line. LISTEN now starts with a blank line, and the bands are 168 and 188 lines, not 172 and 192.
- In LISTEN the patterns sat off-centre, because they shared one map with the title and SING. Each band now has its own.
- On the options screen LEVEL and its value ran together ("LEVELNORMAL"). The value moved one place right.
- The tests' timing checks for PLAY picked notes with no other note within 24 frames. Most songs' notes are exactly 24 apart, so in the song tested there were none, and the "much too late misses" checks had been passing with no presses at all. They now use notes with no other within 20 frames, and play the rest on time so HARD does not stop the song.

**Checks.** `make test` ran on all four volumes with no failures: Christmas 250 checks, Sea Shanties 229, Party Songs 238, Nursery 266. Every screen, the options and LISTEN included, and every picture in SING and in LISTEN, with the title and without, kept every frame at 262 lines in the project's emulation and in the studio's checker. The stack's deepest byte was $F3 on every volume.

## 2026-12-21: the next volumes, and the licence for our own words

Michael's decisions for the series:

- **The order.** Marching, then Music Hall, then Around the World, then Campfire and Folk. After those, a separate Hymns and Spirituals cartridge. Religious songs go only on that cartridge, so people choose whether to download them.
- **Originals.** After Hymns, a cartridge of new songs written for Two Voices. The words and the tune are written straight into the song file. The words then go on to Third Voice as full songs; that way round, because the song tools return audio, not notes.
- **Pack Up Your Troubles is played with no words.** Its best-known line is "while you've a lucifer to light your fag": a match to light a cigarette. *Fag* is an anti-gay slur in American English today, and there is no other line of the time to use in its place. The tune stays, as a piece to play along with.
- **Our own words are CC BY 4.0.** Deck the Den's words, and the Originals' when they come, are under the Creative Commons Attribution licence: anyone may use them for anything, with credit. README.md, SOURCES.md, the specification and the Christmas song file said CC BY-NC-SA 4.0 for Deck the Den; they now say CC BY 4.0. The Christmas ROM did not change: the licence is only in a comment and the source line.

## 2026-12-21: Marching built

The fifth volume: When Johnny Comes Marching Home, The Grand Old Duke of York, The British Grenadiers, Yankee Doodle, It's a Long Way to Tipperary and Over There, and three pieces to play along with, with no words: Pack Up Your Troubles, The Stars and Stripes Forever and Colonel Bogey. 32K F4, about 1,950 bytes free.

**Where the tunes came from.** Every tune was read by eye from a scan of an old print on the Internet Archive, not from a modern arrangement: *Heart Songs* (1909) for Johnny and Yankee Doodle, the War Department's *Army Song Book* (1918) for Johnny, the chorus of Over There, the trio of The Stars and Stripes Forever and the refrain of Pack Up Your Troubles, Hollis Dann's *First Year Music* (1914) for the Duke of York's tune ("A-Hunting We Will Go"), Stanford's *National Song Book* (1906) for the Grenadiers, the 1912 Feldman song sheet of Tipperary (its tune printed in tonic sol-fa), the 1917 Feist sheet of Over There for its verse, and the 1916 Hawkes & Son piano solo of Colonel Bogey. SOURCES.md lists them with links. IMSLP and the Library of Congress could not be reached from here, so nothing came from them.

**Choices.**

- **Play-along pieces.** A song file can now say `words: none`. The compiler gives the piece one note sign (`*`, a new character in the font) for each note, eight to a line, and the ball hops along them in SING. PLAY and LISTEN work as for any song. This needed no change to the cartridge's code: the note signs are lines of words like any other. It was the cleanest of the ways looked at; the others (leaving SING out for these pieces, or a SING screen with no words) needed new code in the logic bank, which is the fullest.
- **Ties over a bar line.** `~q` at the start of a bar now ties the note before over the bar line. Tipperary and Over There hold many notes across a bar, and writing them this way keeps the bars as printed.
- **Verses.** Johnny has Gilmore's four verses. The Duke of York is the whole rhyme, sung to the tune twice. The Grenadiers have the first verse and the siege verse; the verses about cannon balls, hand grenades and drinking a toast are left out. Yankee Doodle has "Yankee Doodle came to town, riding on a pony" (the words Sonneck in 1909 called the only ones still current) and six verses of the camp ballad as *Heart Songs* prints it, each with the chorus; the verses with oaths, guns, graves and the soldiers firing are left out. Tipperary has all three verses. Over There has its first verse; the second ("show the Hun") is left out. SOURCES.md has each one and why.
- **Pack Up Your Troubles** is the refrain, twice. **The Stars and Stripes Forever** is the trio, the tune everyone knows. **Colonel Bogey** is the first strain of Alford's 1914 march; the print plays its second half an octave higher, and here it is an octave lower, like the first half, to stay in the chip's range.
- **Pictures.** Four scenes: a parade (a street under bunting that changes colour with the tune, a drum major leading guardsmen past), a hill (a flag on top, soldiers marching along the bottom; the Grand Old Duke's hill), a bandstand (its roof's stripes change with the tune, a bugler and a drummer inside) and flags (four flags waving, a drum major marking time, a pony trotting past for Yankee Doodle). Ten new sprites in `sprites/marching.txt` (guardsman, drummer, bugler, drum major, the Duke, flag, bugle, pony, kit bag, medal) and four icons. Four parades: a drum major and guardsmen, a bugler and drummers, a flag and guardsmen, the Duke and his men.

**Word fits that are guesses.** The prints set only their first verse under the notes, so the later verses are fitted by ear:

- Johnny, verses 2 to 4: "old church _ bell", "wel-come _ home", "give _ the he-ro", "choic-_-est trea-sures" each hold a syllable over a note to keep the stress on the long note.
- The Duke of York: the second half splits notes ("they were down, and" on four notes where the print has two; "the top of the hill, and he" on seven).
- Yankee Doodle: "Rid-ing _ on a", "po-ny, _"; the verses starting on "And" or "But" sing the tune's pickup note, which the first two verses do not have; the last verse splits a note for "to moth-er".
- Over There and Tipperary follow the prints' own words closely.

**Problems.**

- The first build stopped with "value must be < $100". The compiler's trial run puts every piece of data at one stand-in address, $F800, to measure the program; Marching's music is 3,348 bytes, twice any other volume's, and ran past the end of memory from there. The trial run now puts the music at $F000. The four built ROMs came out byte for byte the same.
- The first word lines were too wide: many lines over 48 pixels, and quotes, colons and semicolons are not in the font. Commas take their place.
- The Colonel Bogey print is a piano score with chords in the right hand; the tune is the top note. Bars 26 to 31 were the hardest to read and are the bars most worth checking by ear.
- The test's file names for LISTEN pictures turned "bandstand" into "listenstand". Fixed.

**Checks.** `make preview` (which runs `make test`) on all five volumes: Christmas 250 checks, Sea Shanties 229, Party Songs 238, Nursery Rhymes 266, Marching 256, and 0 failures. Every Marching screen and picture keeps every frame at 262 lines in the project's emulation and in the studio's checker, and a run of the checker by hand through the title, the menu and SING (Johnny, then the bandstand with a play-along piece's note signs) kept 262 lines for 900 frames. The stack's deepest byte is $F3, as on the other volumes. The four volumes built before Marching came out byte for byte the same.

## 2026-12-21: STICK, and the joystick for every switch

**What changed.**

- **STICK on the options screen: STEP or HOLD.** Michael found HOLD hard: the catcher followed the stick, so every note off the middle lane meant holding the stick over while pressing fire. STEP is now the default. Each push left or right moves the catcher one lane and it stays there when the stick is let go; from the high lane, right goes round to the low lane, and from the low lane, left goes to the high one, so any lane is one push away. Holding a push does not repeat it. Each song starts in the middle lane. HOLD is the old way, kept for anyone who likes it. EASY's one lane is not changed.
- **Fire in SING goes back to the menu**, stopping the song, as it already did in LISTEN. It acts on a new press: the press that started the song from the menu, still held, does nothing.
- **The joystick can do whatever the console switches do.** This is Michael's rule for all his games. In SING and LISTEN, right plays the next song and left the previous one, from the start (Game Select). In SING and LISTEN fire goes to the menu, and in PLAY fire held for about 2 seconds does (Game Reset). The switches still work.

**Choices.**

- **PLAY's way back to the menu.** In PLAY a short press of fire is a hit, so going to the menu needs a press that no player makes by accident: fire held for about 2 seconds. The count starts at a new press and goes up once every 16 frames while fire stays down; at 8 steps (113 to 128 frames, about 2 seconds) PLAY stops. Short presses, and a press held a second or so too long, never reach it. A press held over from the menu does not count, because the count only starts at a new press.
- **Next and previous song in SING and LISTEN.** Right and left change the song and stay in the same mode, so a singalong can move on without going back to the menu. Down on the menu already did what Select does there.
- **RAM.** The cartridge had 3 bytes to spare between the stack and the variables, so nothing new was added. STICK is bit 7 of `opts`, the settings byte, which was free. The catcher's lane and the fire count share PLAY's one-lane byte (`oneLane`): bit 7 says EASY, bits 0 to 2 are the lane, bits 3 to 6 the count. The stack's deepest byte is still $F3.
- **Size.** The new code is about 140 bytes in the logic bank and the STEP and HOLD lines are two more fixed lines of text. Christmas, the fullest, now has about 360 bytes free; Marching about 1,750.

**What did not work at first.** The first build stopped with "the field loop crosses a page": the options screen's code grew by a few bytes and pushed PLAY's falling-notes loop over a 256-byte boundary, which would make it one cycle late on every line. The options screen's code now sits after PLAY's, and the loop fits in one page again. One new test failed on Sea Shanties: while the test moved the catcher about, the first song's notes were all missed and the song stopped after 10, so the last push landed on the result screen. The test now keeps the misses-in-a-row count at 0 while it moves the catcher.

**Checks.** New checks in `tools/test_rom.py`, on every volume: STICK's line and its two values on the options screen; STEP moving one lane a push, holding the lane when let go, going round both ways, and not repeating while held; HOLD following the stick as before; EASY not moving; every song played perfectly at STEP (one push before each note whose lane changes) and at HOLD; fire in SING and LISTEN going to the menu on a new press only; right, left and left from song 1 in SING and LISTEN; fire held in PLAY going to the menu after 105 to 135 frames while short presses and holds of 1 and 1.7 seconds do not; fire held over from the menu not ending PLAY; Select and Reset still working. The studio's checker plays PLAY with pushes and fire held to the menu: 262 lines every frame. `make test`: Christmas 296 checks, Sea Shanties 275, Party Songs 284, Nursery Rhymes 312, Marching 302, and 0 failures.

## 2026-12-21: Music Hall built

The sixth volume: Daisy Bell, Oh! I Do Like to Be Beside the Seaside, In the Good Old Summer Time and Waiting at the Church. 32K F4, about 2,600 bytes free.

**Where the tunes came from.** Each tune was read by eye, a bar at a time, from a scan of its sheet music: Daisy Bell from the 1892 T. B. Harms print (Internet Archive); the Seaside from Stanley Mullen's sixpenny edition of the Feldman song, Melbourne, about 1910, whose tonic sol-fa line was used to check every pitch (National Library of Australia); In the Good Old Summer Time from the 1902 Howley, Haviland & Dresser print (Levy Sheet Music Collection, Johns Hopkins), its chorus checked against a second copy; Waiting at the Church from Allan's Sixpenny Edition, Melbourne, 1906 (National Library of Australia). The keys are the prints' keys; the chords are roots, one a bar, from the tune and the prints' bass lines.

**Five songs left out.**

- **I'm Henery the Eighth, I Am and Boiled Beef and Carrots.** Both are partly Fred Murray's. His death year has to be 1955 or earlier for the songs to be free in the UK, the EU and Australia. The only date found was "1922" on one web page, with no source; IMSLP, Wikidata, the Library of Congress and the discographies give no dates. They stay out until a death record is found.
- **My Old Man (Said Follow the Van), Let's All Go Down the Strand and Oh! Mr Porter.** All are free, but no old print of the music could be fetched to read the tune from. The copies online are modern arrangements, which are not a source; one library copy of Mr Porter turned out to be scanned pages of another song. Several sheet-music libraries turn away automated downloads, and nothing was done to get round them. A person with a browser could look for pre-1927 prints in the Levy collection or the British Library, and the songs could then be added.

**Choices.**

- **Verses.** Daisy Bell has all three of the 1892 verses. The "Michael, Michael" answer verses are later parodies, not in the print. The Seaside has verses 1 and 3 (William Sykes the burglar, who gets "a couple of months" by the sea); verse 2 is about drink and is left out. The print gives one chorus for every verse, so the different verse-3 chorus some books give is not used. Summer Time has both of its verses; "to go stealing cherries" in verse 2 is childhood mischief and is kept. Waiting at the Church has verses 1 and 3; verse 2 has port and "he used to squeeze me till I was black and blue", and is left out.
- **Choruses** are sung once, with the second ending, where the prints repeat them.
- **Pictures.** Three scenes: a stage (red curtains with a gold fringe, footlights that flicker with the tune, a singer in a big hat and a comic in a bowler hat strolling across), a pier (a pavilion, the waves rolling, a lady promenading and a gull) and a bicycle made for two riding down a country lane. Eight new sprites in `sprites/music-hall.txt` (singer, comic, tandem, pierrot, parasol, bathing hut, bouquet, boater) and three icons. Four parades: a singer and three comics, three tandems, four pierrots, a comic and three singers. The tag `music-hall` was added to the sprite compiler and the chooser's heading list.

**Word fits that are guesses.** The prints set only the first verse under the notes.

- Daisy Bell: "Dai-_-sy" in bar 14 follows the print's slur. In the chorus the small optional notes on "mar-riage" are left out.
- The Seaside, verse 3: "Wil-_-liam", "jew-_-els", "cash _ and", "hours _ you're", "far _ too" and "Said _" are fitted by ear. Bar 12 sings "Said" on one of the two small cue notes the print gives there; bar 16 splits a note for "So he".
- Summer Time, verse 2: "To _", "you'd _" and "those _" hold over two eighth notes; "ber-ries, _" holds over the slur. "Ring-a-rosie" is written RING A ROSIE.
- Waiting at the Church, verse 3: two notes are split, in bars 10 and 14, for "an-oth-er O-ba-di-ah" and "fal-the-rid-dles".

**Bars to check by ear.** Waiting at the Church, bar 15 ("punc-tual-ly at twelve o'clock to-"): the note heads are close together in the scan. In bar 10 a B sharp is written as C, and in bar 13 an F double sharp as G. Summer Time, bar 20 ("clov-er, and"): the first note is faint, read as F.

**Tuning.** No tune note is more than 32 cents out. Three bass notes are just over 50 cents out: Daisy Bell's A (53) and Summer Time's F (54), which cannot be avoided in those keys on the 2600's dividers, and the Seaside's F, avoided by using D minor where the print's bass has a D.

**Problems.** The first trial build failed as Marching's did, with the music past the end of memory; the compiler fix made for Marching (the trial run's music at $F000) cured it. The first tandem sprite read as two boxes; it was redrawn with wheels whose spokes turn, and drawn double width in the scene. The first bicycle scene had two suns, as the playfield mirrors each row; the sun now sits in the middle.

**Checks.** `make preview` for Music Hall: 261 checks, 0 failures. Every screen and picture keeps every frame at 262 lines in the project's emulation and in the studio's checker, and a run of the checker by hand into SING on each of the first three songs (stage, pier, bicycle) kept 262 lines. The stack's deepest byte is $F3. The five other volumes' ROMs did not change (the same bytes as in the last commit, whose `make test` gave 0 failures on each).

## 2026-12-21: Around the World built

The seventh volume, WORLD SONGS on the title: Sur le Pont d'Avignon, Funiculì Funiculà, Sakura Sakura, Alouette, Molly Malone, Muss i denn, Santa Lucia, La Cucaracha and Loch Lomond. 32K F4, about 840 bytes free.

**Where the tunes came from.** Every tune was read by eye from a scan of an old print on the Internet Archive. Granville Bantock's *One Hundred Folksongs of All Nations* (Ditson, 1911) gave Sur le Pont d'Avignon, Muss i denn, Santa Lucia and Sakura; Santa Lucia was checked against two Library of Congress prints of 1871 and 1872. Funiculì came from Schirmer's 1886 edition, Alouette from a McGill College song book of 1879, Molly Malone from *Carmina Collegensia* (1876), Loch Lomond from *Heart Songs* (1909). La Cucaracha's tune came from Sandburg's *American Songbag* (1927), the oldest print found, and its words from *El Laud Hispano-Americano* (Los Angeles, 1921). Molly Malone and La Cucaracha were transcribed by helper sessions; their readings were checked by compiling and by reading the fits bar by bar.

**Two songs could not be found.** No print of Kalinka older than the Soviet songbooks turned up, and no print of the Arirang sung today (from the 1926 film) older than 1931. Muss i denn and Loch Lomond, from the reserves, took their places. Au clair de la lune, O Tannenbaum and Korobeiniki stayed out.

**How the languages are written.** The font has A to Z and no accents, so accents are dropped (TETE, COSI, FUNICULI), German umlauts become AE (STAEDTELE, MAEDELE, WAER), and Sakura is in Hepburn. The 12-letter line suits French, Italian, German and Japanese well enough; long Neapolitan and German words are broken over two lines with a hyphen, as in English. Funiculì's words are Turco's own Neapolitan, not the Italian translation the Schirmer print sets.

**A new mark in the song files.** Italian, Neapolitan and Spanish join two vowels across words and sing them on one note ("pla-ci-da e l'on-da"). A word ending in `+` now runs into the next one: `pla-ci-da+ e` sings "da e" on one note, and the screen still shows the space. The six older volumes do not use it, and their ROMs came out byte for byte the same.

**Choices.**

- Sur le Pont d'Avignon: the refrain, the gentlemen and ladies, then the abbots and soldiers. Bantock's third verse is about drinkers and is left out.
- Alouette: the 1879 print is not cumulative; each of its six verses names one part (head, beak, nose, back, feet, neck). The print is in 2/4 with dotted sixteenths, so every note is written twice as long in 4/4. "Oh!" is shortened to make room for the D.C. pickup.
- Santa Lucia has verses 1, 2 and 5, and Funiculì its first two verses: the full songs did not fit. Their choruses are sung once each time.
- Molly Malone keeps all three verses, the last one ("She died of the fever") with it. It is how the song ends, and it is sad, not a joke. Verse 3 prints "faver"; it is sung as "fever".
- La Cucaracha has the 1921 refrain ("ya no quiere caminar, porque no tiene dinero para gastar") and three of its verses. The marijuana refrain, the revolution verses, the verses about girls and old women, and the insult verse are left out.
- Muss i denn has the two verses printed under the notes. The third is printed as a poem without the repeats the tune needs.
- Chords are roots, one or two a bar, from the tune and the prints' piano parts. Funiculì's two B flat chords became D minor, and La Cucaracha's A became F: on the 2600's pitches the first B flat bass was 89 cents out and the A 61, wrong notes. Now no bass note is more than 57 cents out and no tune note more than 49.

**Pictures.** Five scenes: the bridge at Avignon (arches over the river, towers and the chapel; three dancers dance on it and a lark flies past), Vesuvius at sunset over Naples and the bay (its crater glows with the tune, smoke rises, the funicular on its side), a cherry tree in blossom with petals falling, a globe on a stand under the stars whose bands change colour as it turns (a biplane and a lark fly past), and a Dublin street of brick houses where Molly wheels her barrow. Ten new sprites in `sprites/world.txt` (dancer, lark, Molly, barrow, boat, funicular, blossom, lantern, globe, biplane), falling petals in `sprites/scene.txt`, five icons. Four parades: three dancers and a lark, Molly and her barrow, three boats and the funicular, a biplane and three larks. The tag `world` was added to the sprite compiler and the chooser's headings (WORLD). The first build had the dancers standing above the bridge and a lark over the globe's stand; both moved.

**Word fits that are guesses.** Only the first verse is set under the notes in most prints, and for Funiculì and La Cucaracha no verse is.

- Funiculì: all of the Neapolitan fit is mine. "tu sa-je+ ad-do", "su-lo+ a guar-da", "io ve-co+ a tte" sing two words on one note; "sa-gliet-te _" and "spiet-to _" hold over the second dotted quarter.
- Santa Lucia: "pro-spe-ro+ e+ il ven-to" joins three vowels on one note; "spi-ra+ un'-au-ret-ta" joins two.
- Sakura: the print's slurs give "ra" three notes and "gi", "zu", "mi", "yu" two or three.
- Muss i denn, verse 2: "mein' Lieb' vor-_-_" holds "vor" over three notes. "Wie-drum _ komm'" holds "drum" over the slurred pair, as the print's slur shows.
- Loch Lomond: the print sets three verses under the notes with slurs for the second. "braes _", "shines _", "Where _ me _" in verse 1, "pur-_-ple _ hue _" in verse 2, and "heart _ it kens", "wae-_-fu'" in verse 3 are my readings of where the slurs fall.
- La Cucaracha: "de no+ u-sar" joins two vowels; the held last syllables ("co-ra-zon _") and two split notes in verses 2 and 3 are the helper's choice.
- Molly Malone: verse 1 bar 2 is untied so "'Twas" falls on the last F; verses 2 and 3 keep the tie. "But+ her" shares one note.

**Bars to check by ear.** Molly Malone bar 3 (G, not F, at "met with"), bar 11 (an eighth where the print shows a sixteenth, to make the bar add up). Loch Lomond's pickup reads C and E, not C and D. Muss i denn bar 13: D sharp then C sharp on "an". La Cucaracha bar 11: C sharp, as printed.

**Checks.** `make preview` for Around the World: 323 checks, 0 failures. Every screen and picture keeps every frame at 262 lines in the project's emulation and in the studio's checker; a run of the checker by hand through the title, the menu and SING kept 262 lines. The stack's deepest byte is $F3. The six older ROMs did not change (the same bytes as in the last commit).

## 2026-12-21: STICK CATCH, PLAY by steering alone

Michael asked for a third STICK setting, so that young children can play by steering alone. STICK now goes round STEP, HOLD and CATCH on the options screen, both ways. It still starts at STEP.

**What CATCH does.** The catcher moves as at STEP: one lane a push, it stays when the stick is let go, and it goes round from high to low. There is no fire to press. A note plays by itself when it reaches the line with the catcher in its lane, and counts as a hit. A note in another lane is missed, as before. The moment is 2 frames after the note reaches the line, the middle of NORMAL's window (6 frames early to 9 late). Streaks, the notes' colours, misses in a row, stopping and the result all work as at STEP. Ordinary fire presses do nothing; fire held about 2 seconds still goes back to the menu. EASY is as it was: one lane, and fire plays the notes, whatever STICK says.

**How it is kept small.** The setting needs no new RAM. Bits 4 and 5 of `opts` were spare; bit 5 now says CATCH, and bit 7 still says HOLD, so the STEP code moves the catcher for CATCH too. The hit check is the one fire uses, entered with a fourth window (one slot, from 2 frames ago) and reached by a jump, not a call, so the stack goes no deeper. The code and the new STICK CATCH line cost about 90 bytes on each volume. Christmas now has about 270 bytes free.

**A PLAY bug the new tests found.** When a song's first verse has a tune of its own, PLAY plays that tune, but the compiler took the falling notes' lanes and the number of notes from the song's main tune. Only Mary Had a Little Lamb (Nursery Rhymes) has such a first verse: its main tune splits the first note for the later verses. PLAY showed 26 falling notes, counted them out of 28, and put most of them in the lane of the note before, so no one could score 100%. The earlier tests played only the shortest song of each volume perfectly, so they did not see it. The compiler now takes them from the first verse's tune. The Nursery Rhymes ROM changed; the other ROMs did not.

**Checks.** New tests: CATCH plays every song in every volume at 100% with the stick alone and no fire; with the catcher left in the middle, with or without fire, only middle-lane notes play; fire pressed every 5 frames changes nothing; a note whose lane the catcher is not moved to is missed; at EASY, fire still plays and no fire plays nothing; fire held goes to the menu; the options line goes round all three values. The studio's checker plays PLAY at CATCH with pushes and fire presses. Results: Christmas 332 checks, Sea Shanties 305, Birthday and Party 317, Nursery Rhymes 354, Marching 344, Music Hall 288, Around the World 365, 0 failures. In the first full run, the check with fire pressed every 5 frames failed on Marching and Around the World because the test went on pressing fire after the song ended, which started the song again; the test now stops pressing when the song ends, and that check was run again on both and passed. Every frame of every screen is 262 lines in both emulators, and the stack's deepest byte is still $F3.

## 2026-12-21: Campfire and Folk built

The eighth volume, CAMPFIRE on the title: Clementine, Home on the Range, Low Bridge (the Erie Canal), On Top of Old Smoky, Red River Valley, Down in the Valley, This Old Man and She'll Be Coming Round the Mountain. 32K F4, about 230 bytes free.

**Where the tunes came from.** Every tune was read by eye from a scan of an old print on the Internet Archive, by two helper sessions, and the files were then compiled and checked bar by bar. Clementine came from H. R. Waite's *College Songs* (about 1887), which prints Ditson's 1884 setting; Home on the Range from John A. Lomax's *Cowboy Songs* (1910); On Top of Old Smoky from Campbell and Sharp's *English Folk Songs from the Southern Appalachians* (1917), as Memory Shelton sang it in 1916; This Old Man from Baring-Gould and Sharp's *English Folk-Songs for Schools* (1906); Low Bridge, Red River Valley, Down in the Valley and She'll Be Coming Round the Mountain from Carl Sandburg's *The American Songbag* (1927), the voice lines only.

**Choices.**

- **The Fox is not on it.** It was transcribed, all seven verses of the English tune, but the volume needed about 7,600 bytes more than the cartridge holds. The Fox alone took about 4,500. Leaving it out, and cutting verses from four other songs, made everything fit. It could go on a later volume.
- **Verses cut for space.** Home on the Range keeps Lomax's verses 1, 2, 4 and 5 (verse 3, "the red man was pressed", is left out as planned; 6 and 7 for space). Red River Valley keeps verses 1 to 4 of nine (the "dark maiden's prayer" verse as planned, the others for space). Down in the Valley keeps verses 1 to 5 of nine. On Top of Old Smoky keeps seven of twelve: 1, 2, 6, 7, 8, 11 and 12. Verses 3 and 4 (the thief and the grave) are too dark; 5, 9 and 10 went for space.
- **Clementine** has verses 1 to 4 of the 1884 song, as planned, with its spellings ("canon", "drefful"). The churchyard and father verses are left out.
- **She'll Be Coming Round the Mountain** keeps Sandburg's three verses, the third with "we will kill the old red rooster" and chicken and dumplings. The brief named William E. Barton's "When the Chariot Comes" (1899) as a possible source; the helper found it, and its tune is a different one, so Sandburg's was used.
- **Low Bridge.** No copy of Thomas S. Allen's 1913 sheet music could be found. Sandburg's folk-sung form ("I've got a mule, her name is Sal") is used, with both verses. Allen died in 1919.
- **Down in the Valley** is printed in 9/8. The compiler has no 9/8, so each bar is written as three bars of 3/8; the notes are the same.
- **Home on the Range.** The print's dotted sixteenth and thirty-second on "and the" are written as two sixteenths, and the short bar on "range" is evened out.
- **Chords** are roots, one or two a bar. Low Bridge's B flat chord became G minor: its bass note was 105 cents out on the 2600's pitches.
- **Song order.** The songs are ordered so that each one's AUTO picture suits it: Clementine at the campfire, Home on the Range on the prairie, Low Bridge on the canal, Old Smoky on the mountain, and She'll Be Coming Round the Mountain with the train.

**Pictures.** Four scenes: a campfire under the stars (Last Spur's campfire sprite, drawn double width, its flames flickering, on a glowing hearth whose colour changes with each note; two cowboys stand beside it and the stars twinkle with the tune), the prairie at night (purple hills, a moon, two buffalo and a covered wagon), a canal (a mule on the towpath and a boat drifting under a low stone bridge, the water rippling), and a snow-capped mountain with a train and its smoke running along the line. Seven new sprites in `sprites/folk.txt` (mule, canal boat, fox, goose, covered wagon, banjo, buffalo) and four icons. Four parades: a cowboy and his horse, a mule and a canal boat, three geese and a fox, a wagon and two buffalo. The tag `folk` was added to the sprite compiler and the chooser's headings (FOLK). An owl was drawn first and dropped, as the Halloween sprites already have one. The first campfire was a playfield pile that read as a striped cake; it was replaced by the sprite.

**Word fits that are guesses.** Most prints set only the first verse under the notes.

- Home on the Range: "The _", "For _" in verse 2; "Oh,+ I", "And+ I", "The _", "That _" and "flowers" as one syllable in verse 4; "range, _" in the refrain.
- Low Bridge, verse 2 has its own tune: the pickup is split for "We bet-ter" and bar 1's last beat for "on our"; "there, mule, _ here", "Rome _ 'bout", "o'-clock, _", "go _ Right" and "back home _ _ to _" are guesses.
- Red River Valley: "That _" in verse 1 (the print has two eighths in the refrain and one quarter in the verse); "long _ time", "Oh _ think", "me+ to see", "loves no _ oth-er".
- Down in the Valley: "blow, _ dear", "love _ whom", "Throw _ yours".
- She'll Be Coming Round the Mountain, verse 3: "her, _ when she" and "chick-en+ and".
- On Top of Old Smoky: the print is in 3/4 with two bars of 4/4. The notes keep their lengths; after the first 4/4 bar the bar lines fall a beat later. Many later verses join or split notes with "+" and "_".

**Bars to check by ear.** She'll Be Coming Round the Mountain bar 14 (F sharp then G sharp, as printed). Down in the Valley: the F sharp on "low" and the two Ds on "o-ver". Low Bridge bar 18 ("ev'ry-body down"), the two Gs, and bar 23, the fermata note, read as B flat.

**A question for Michael.** Four of the tunes, and La Cucaracha on Around the World, come from *The American Songbag* (1927). The book is free in the US. Sandburg died in 1967, so his own work in it is still protected in the UK, the EU and Australia until the end of 2037. Only the traditional tunes and words were taken, never the piano settings, and those are not his. If an older print turns up for any of the four, it should replace the Songbag as the source.

**Three test changes.** The first full test of this volume failed three checks, all in the tests, not the cartridge. The HARD window check misses up to eight notes on purpose; On Top of Old Smoky, which it chose, has so few notes that all eight came in a row, and HARD stops after five misses. The check now never takes two notes next to each other. It then chose Mary Had a Little Lamb on Nursery Rhymes, whose notes do not all start on PLAY's 4-frame slots, so the window measured from the note was up to 3 frames off; it now takes only notes that start a slot. And the check that finds the bouncing ball in the second emulator's picture took the tip of the campfire's flame, a single run of 4 pixels like the ball, for the ball; it now looks only from just above the words down. The PLAY and second-emulator checks were run again on every volume.

**Checks.** `make test` for Campfire: 350 checks; 347 passed on the first run and the three above passed after the test changes. Every screen and picture keeps every frame at 262 lines in the project's emulation and in the studio's checker, and a run of the checker by hand into SING on Clementine kept 262 lines. The stack's deepest byte is $F3. Every scene was looked at in SING (120 lines) and LISTEN (188), and the campfire in the menu (40). The other seven ROMs did not change, and the changed PLAY and second-emulator checks pass on all of them.

## 2026-12-21: Site with eight cartridges, and CATCH

The site now has Around the World and Campfire: buttons in the player, title, SING and LISTEN screens, downloads, and every song to listen to with its credit. All eight ROMs on the site are the new builds with STICK CATCH. The PLAY and OPTIONS text describes CATCH. "Coming next" now shows Hymns and Spirituals, then Originals. Kalinka and Arirang join the songs still being checked. The sprite sheet has 253 drawings. The studio checker ran Around the World and Campfire for 600 frames and every frame was 262 lines; the other six for 400 frames, the same.

The Music Hall top-up songs a helper transcribed, Hello! Hello! (1913) and Roamin' in the Gloamin' (about 1911), did not fit in Music Hall's room. Their song blocks are kept in `journal-raw/music-hall-topup/` for a later volume.

## 2026-12-21: Hymns and Spirituals built

The ninth volume, HYMNS on the title: Amazing Grace, All Things Bright and Beautiful, Michael Row the Boat Ashore, Swing Low Sweet Chariot, Abide with Me, Go Tell It on the Mountain, Down by the Riverside and The Battle Hymn of the Republic. It is a cartridge of its own so that no other cartridge carries religious songs, and people choose whether to download it. 32K F4, about 250 bytes free.

**Where the tunes came from.** Every tune was read by eye from a scan of an old print on the Internet Archive, by three helper sessions, and the files were then compiled and checked. Amazing Grace came from E. O. Excell's *Coronation Hymns* (1910); All Things Bright and Beautiful and Abide with Me from the 1889 *Hymns Ancient and Modern*; Michael Row the Boat Ashore from *Slave Songs of the United States* (1867); Swing Low from the Fisk Jubilee Singers' *Jubilee Songs: Complete* (1872); Go Tell It on the Mountain from the Hampton Institute's *Religious Folk Songs of the Negro* (1909); Down by the Riverside from *Rodeheaver's Plantation Melodies* (1918), its earliest known print; the Battle Hymn from *Heart Songs* (1909). Only the tune line of each print was taken.

**The spirituals.** Four of the eight were made by enslaved African Americans. Each song's source line, VOLUMES.md and SOURCES.md say so and name the collection it came from; SOURCES.md also tells who gathered or sang them, Wallace Willis for Swing Low among them. The prints spell the words in a dialect spelling their editors made ("de", "gwine"); the cartridge sings every word, in standard spelling.

**Choices.**

- **Two songs are not on it.** Kumbaya has no print of its tune before 1931: the 1926 versions are a field recording and a manuscript, and the first print found is Marvin Frey's of 1939. He's Got the Whole World in His Hands was first printed in 1927 by Edward Boatner, who died in 1981. Morning Has Broken was ruled out before the start (Farjeon died 1965).
- **All Things Bright and Beautiful** is sung to W. H. Monk's tune, the one American hymnals use. The tune most people in Britain know is Martin Shaw's "Royal Oak" (1915); Shaw died in 1958, so it is in copyright outside the US until the end of 2028. The verse "The rich man in his castle" is left out.
- **Go Tell It on the Mountain** has the 1909 verses ("When I was a seeker", "He made me a watchman"). The verses in today's hymnals ("While shepherds kept their watching") were first printed in 1940. The 1909 print names no arranger or writer ("arranged by the musical directors" of the Institute), so it is treated as an anonymous work, free 70 years after publication in the UK, the EU and Australia, as Clementine was. Michael should confirm he is content with that.
- **Michael, Row the Boat Ashore** is the 1867 tune, not the popular one of the 1950s and 60s. Verse 14 ("I wonder if my maussa deh") asks after the enslaver and is left out.
- **Verses cut for space.** All eight songs, with every verse the prints give, needed about 23,600 bytes; the cartridge has about 19,400. Michael Row keeps 7 of its 22 verses (the ones about the boat and the river: 1, 2, 6, 10, 11, 12, 22); Abide with Me loses "I fear no foe"; the Battle Hymn loses stanza 3 ("I have read a fiery gospel"); Down by the Riverside loses verses 5 to 8, which the print gives only as first lines below the music.
- **Bass changes.** Some printed bass roots are more than 50 cents out on the 2600's pitches. All Things Bright and Beautiful: D for F sharp minor, C sharp for F sharp. Abide with Me: A flat for F minor, C for F. Michael Row: E flat under "lu" (the print has no harmony). Battle Hymn: B, the print's own bass note, for G in bar 4.
- **Song order** follows the pictures for AUTO: Amazing Grace at the window, All Things Bright and Beautiful at sunrise, Michael Row at the riverside, Swing Low with the chariot, and the same again.

**Pictures.** Four scenes: a stained-glass window in a dark church, its panes changing colour with each note, a candle on each side; a sunrise over green hills, rays above the sun, two lambs and a bird; a riverside with trees, rippling water, a rowing boat and a dove; and an evening sky whose stars twinkle with the tune, over dark hills and a glowing horizon, with a white horse drawing a golden chariot across it. No people are drawn. Six new sprites in `sprites/hymns.txt` (dove, chariot, chapel, lily, hymn book, harp) and four icons. Four parades: a horse and chariot, three lambs and a dove, a rowing boat and two doves, three birds and a dove. The tag `hymns` was added to the sprite compiler and the chooser's headings (HYMNS). The first sunrise and riverside had rows with gaps that showed the sky through the grass; they were filled.

**Word fits that are guesses.**

- Swing Low: verses 3 and 4 are printed below the music; "When Je- _ sus" takes two notes on "Je-", "heav-en-ly bound" splits a tied pair, and bar 1 of verse 3 takes verse 2's rhythm.
- Michael Row: the seven verses kept fit the tune note for note; the helper's splits were all in verses that did not fit on the cartridge.
- Down by the Riverside: verses 2 to 4 hold the last syllable of their first line ("sword and _ shield, _", "long white _ robe, _", "star-ry _ crown, _") where verse 1 holds "bur-_-den, _".
- All Things Bright and Beautiful: the verses are printed as a poem; their fit to the verse tune, and "flower" as one syllable, are the helper's.
- Abide with Me: "ev-'ry", "power" as one syllable.
- Amazing Grace and the Battle Hymn follow the print's slurs and need no guesses beyond "Mine _" on the Battle Hymn's pickup.

**Bars to check by ear.** Swing Low: the "char-i-ot" figure, a sixteenth then a dotted eighth, and verse bar 1's C on "looked". Down by the Riverside: the short-long snap on "riv-er", and bar 4's E flat (the scan is a low-resolution copy). Go Tell It: the rise from C to B flat on "way" at the end of each verse (the print also gives C, D, E), and the two triplets written as dotted eighths and an eighth. Battle Hymn: the pickup read as two eighths. All Things Bright and Beautiful: the leap from D down to F sharp at the start of the refrain, and the key change from A back to D at each refrain. Abide with Me: the A natural on "Lord, with me a-bide". The Battle Hymn's bass is 50 cents out at worst, the edge of sour.

**Checks.** `make VOLUMES=hymns test`: 349 checks, 0 failures. Every frame of every screen is 262 lines in the project's emulation and in the studio's checker (title 2,116 frames, SING 56,431, LISTEN 11,736, PLAY 22,797 in the first), and the stack's deepest byte is $F3. The studio's checker on the ROM for 600 frames: F4 detected, every frame 262 lines. Every scene and parade was looked at in LISTEN and on the title. The other eight ROMs did not change (the same bytes as in the last commit).

## 2026-12-21: Originals built

The tenth volume, ORIGINALS on the title: six short new songs, words and tunes, written for Two Voices, one of each kind Michael asked for. The Odd Sock (a nursery rhyme, 2/4, a sock lost and found on Teddy's feet), Rain on the Roof (a round for two voices, the second two bars behind, sung three times), Pass It On (a party song for pass the parcel, three verses and a chorus), Toast It Slow (a campfire song about toasting a marshmallow), Sleepy House (a lullaby in 3/4, the house and the street going quiet for the night) and The Tidy-Up March (a march for putting the toys away). 32K F4, about 8,500 bytes free: short songs, so there is room for more.

They are the studio's own, written with generative AI models under Michael's direction, under CC BY 4.0 with credit to RetroVerse Studios. Each `source:` line says so, and so do VOLUMES.md, SOURCES.md and AI-USE.md. The words are also in `originals/LYRICS.md`, as plain text with verse and chorus headings, so that they can become full sung versions later.

**Keeping the tunes new.** Each tune was compared, phrase by phrase, with well-known tunes of its kind. Three phrases came too close and were rewritten: The Odd Sock's third line began E E F G like Ode to Joy; Rain on the Roof's first bar climbed E G C G E G C like Reveille (now E G C B A G E); Pass It On's third line ran straight down the scale from C, as Joy to the World begins (now C B A G, F D G). Sleepy House was compared with Away in a Manger and Brahms' Lullaby, The Tidy-Up March with Yankee Doodle and The British Grenadiers, Pass It On with Happy Birthday and Pop Goes the Weasel, Toast It Slow with Clementine and Home on the Range. A likeness to another song may still have been missed.

**Choices.**

- The round uses one chord, C, all through, so that the two voices agree wherever they are.
- The Tidy-Up March had F chords whose bass the 2600 plays 57 cents out; they are D minor now (43 cents at worst).
- Sleepy House keeps one bass G that is 57 cents out: no other chord tried there fitted the tune. It may sound sour; check by ear.
- The font has no quotation marks, so "Attention!" in the march is sung without them.
- The library sprite MARSHMALLOW was 49 pixels wide, one too many; its name on the chooser is MALLOW.

**Pictures.** Three new scenes: home (a house under a red roof, a washing line of red socks, a cat), rain (the house in the rain, windows lit, puddles on the path), and bedtime (the house at night under the moon and twinkling stars, a cat on the lawn). The party scene is Party Songs' and the campfire scene is Campfire's. The first bedtime moon was drawn in the playfield, which mirrors, so it showed two moons; the moon is a sprite now. New sprites in `sprites/home.txt` (an odd sock, a kettle, a marshmallow, a welly boot, a broom, and falling rain) and three icons, with the tag `home` (AT HOME on the chooser). Four parades: socks and wellies, a cat and a dog, a broom and kettles, marshmallows and a campfire.

**Word fits that are guesses.** None held over notes: every syllable has its own note, as the tunes were written to the words. "Marshmallow" is split across two screen lines (marsh- / mal-low).

**Bars to check by ear.** Sleepy House's bass G (57 cents). Rain on the Roof sung as a round: whether the two voices are clear together. Pass It On's chorus at tempo 22, the fastest here. Toast It Slow's rests at the ends of lines, meant for a breath.

**Checks.** `make VOLUMES=originals test`: 319 checks, 0 failures. Every frame of every screen is 262 lines in the project's emulation and in the studio's checker (SING 26,148 frames, LISTEN 7,620, PLAY 15,031 in the first), and the stack's deepest byte is $F3. The studio's checker on the ROM for 600 frames: F4 detected, every frame 262 lines. Every scene and parade was looked at in LISTEN and on the title. The other nine ROMs did not change (the same bytes as in the last commit).

## 2026-12-21: Site with ten cartridges

Hymns and Spirituals and Originals are on the site: player buttons, title, SING and LISTEN screens, the songs to listen to with their credits, and downloads. Hymns has a download line of its own, saying it is kept apart so no other cartridge carries religious songs. The Listen section says the four spirituals were made by enslaved African Americans. The Originals' words have a page of their own (`lyrics.html`, from `originals/LYRICS.md`), and the songs carry their CC BY 4.0 licence. Kumbaya, He's Got the Whole World in His Hands and Morning Has Broken join "Songs we looked at". "Coming next" now shows Lullabies, Australian Bush Songs and Popular Classics, from VOLUMES.md. The studio checker ran both new ROMs for 600 frames: F4, every frame 262 lines.

## 2026-12-22: The manual and the songbooks

**The manual.** One manual for the whole series, `MANUAL.md`, made into `manual.html` and a 16-page `manual.pdf` by the landing kit. It covers what Two Voices is, playing in the browser, in Stella (with the keys, and Fn on a Mac laptop) and from a Harmony cartridge, the menu, SING, PLAY, LISTEN, OPTIONS, the switches and their joystick moves, the pictures, a short part per cartridge with its songs, scenes and title screen, and "About these cartridges" with the AI statement from AI-USE.md. The controls are described as the site's index page describes them. Three screenshots were copied from `preview/christmas/` into `site/img/manual/`; the rest were already in `site/img/`.

**The songbooks.** `tools/songbook.py` (`make songbooks`) makes an A5 songbook for each cartridge from the song files, so no word is typed in by hand. It removes the syllable marks, finds the lines from the bars of the tune, prints a chorus in full once and then as "Chorus", and adds capitals and full stops. Around the World gets back the accents the cartridge's font has no room for (Frère, Funiculì, Städtele, tête, À, ça, abbés, corazón), with a note under each song that the cartridge writes them in plain capitals. Each song's credit comes from the site, and its "Where it comes from" note from SOURCES.md: the print, the year, the verses left out and why. Each book has a cover with the title screen, a contents page, a page "Fitting songs into a 2600", and a last page with the licences, the AI statement and where to report mistakes. Blank Notes pages bring the count to a multiple of 4. Chrome prints the pages; pypdf reads the page numbers for the contents and makes a second copy of each book in printing order, two A5 pages to a side of A4.

Page counts: Christmas, Nursery, Marching, Around the World, Campfire and Hymns 16 pages (4 sheets of A4); Sea Shanties, Party Songs, Music Hall and Originals 12 pages (3 sheets). `all-songs.pdf` has all ten volumes in 100 pages, with no print copy, since a 100-page booklet cannot be folded and stapled.

**Words that are guesses.** Capitals at the start of each line and full stops at the ends of verses were added by the tool. Hyphens were put back in a list of words the song files split into syllables (dormez-vous, E-I-E-I-O, new-born, forty-five and others). "<NAME>" in Happy Birthday is printed "(name)". The Neapolitan accents in Funiculì, Funiculà and Santa Lucia, and À in Alouette, follow the usual printed spellings; they should be checked by someone who knows the languages. In The British Grenadiers the song file splits Hercules, compare, Grenadier and repair across two screen lines without a carry mark, so the cartridge shows them as two words (HERCU LES); the book joins them. A few lines break in odd places (Spanish Ladies, Blow the Man Down, Old Smoky verse 6).

**Checks.** Every page of the Christmas, Hymns, Around the World, Marching and Originals books, and the manual, was rendered to PNG and looked at. A script compared every side of every print copy with the A5 pages it should carry, in booklet order: all 72 sides are right. Every PDF embeds its fonts (Bungee and Atkinson Hyperlegible). `node ../landing-kit/pages.mjs check`: 8 pages up to date, no links to markdown on GitHub. Every local link and picture on `index.html` exists (165 of them), and every anchor it links to is on the page.

**The site.** The index page has a "Manual and songbooks" block above the ROM downloads, with the manual, each songbook to read and to print, the book of every song, and how to print and fold a booklet. The nav on the index and on the document pages links to the manual.

## 2026-12-22: The British Grenadiers' split words

The songbook tool found that The British Grenadiers' song file split Hercules, compare, repair and Grenadier at a bar line with no mark to join them, so the cartridge showed them as two words ("HERCU LES"). The song file now joins them across the bar (`cu-_-|les`), and where a word runs onto the next screen line it ends in a hyphen ("COM-" was too wide for its line, so "that can" and "compare" now sit on lines of their own, and "British" and "Grenadiers!" too). Only the Marching ROM changed; the notes are the same. `tools/test_rom.py marching`: 344 PASS, 0 FAIL. Studio checker, 600 frames: every frame 262 lines. The Marching songbook and all-songs.pdf were rebuilt.

## 2026-12-22: CYCLE, every picture in turn

Michael asked for LISTEN to show either the chosen picture or go through the pictures. The chooser's first page now has CYCLE beside AUTO. With CYCLE the picture changes by itself every 1024 frames, about 17 seconds: each of the volume's scenes, the six patterns, then six of its sprites (spread through its sprite pages), as tiles and BIG by turns, then round again. It is meant for LISTEN and works in SING, on the title and on the menu too. AUTO stays the default and does what it did.

**How it works.** `PicSetup` in the program bank works out the picture each frame in vertical blank, so a change always falls between two frames. The step is frameHi / 4, mod the length of the list, so CYCLE needs no RAM: frameHi already counts. When frameHi wraps, every 18 minutes or so, the list starts again from the first scene. A change at each new verse was the other choice; it needed a byte of RAM and more code, and verses run from a few seconds to over a minute, so a steady clock looks more even. `picItem` now carries the BIG bit, so the sprite bank reads it there instead of from `picSel`. CYCLE is item 1, so the scenes moved up one (items 2 on). `picc.py` writes the list's sizes (`CYCPICS`, `CYCSPR`, `CYCSTEP`, `NCYCLE`) and the list itself into `meta.json` for the tests. A new icon, `icon-cycle`, is two arrows going round.

**Bytes.** CYCLE costs about 55 bytes in every volume: the code, the name and a 16-byte icon. Sea Shanties' sprite bank had only 7 bytes free and the icon did not fit, so the code that swaps a two-frame sprite's frames between the two players was rewritten with one indexed copy instead of two (13 bytes less). Sea Shanties' sprite bank now has 4 bytes free. Free bytes in all, before and after: Christmas 271 and 229, Sea Shanties 4238 and 4196, Party Songs 8309 and 8267, Nursery 4592 and 4550, Marching 1623 and 1580, Music Hall 2519 and 2477, Around the World 750 and 707, Campfire 234 and 191, Hymns 253 and 210, Originals 8516 and 8473. No song, verse or picture was taken out. RAM is unchanged: the variables end at $F0.

**Checks.** `tools/test_rom.py` has a new CYCLE test: CYCLE is on the first page beside AUTO with its name drawn and can be chosen; its list is right; in LISTEN each step of frameHi shows its picture, and the steps cover scenes, patterns, tiles and BIG; in real time the picture changes once as frameHi steps, and goes back to the first when frameHi wraps; over 1100 untouched frames it changes once; SING, the title and the menu show each kind; AUTO, a chosen scene, a pattern and a BIG sprite stay the same whatever frameHi says. The studio's checker runs LISTEN with CYCLE for 1200 frames, past the first change. The other picture tests now choose the first scene as item 2.

Full runs, PASS and FAIL: Christmas 360 and 0, Sea Shanties 333 and 0, Party Songs 345 and 0, Nursery 382 and 0, Marching 372 and 0, Music Hall 316 and 0, Around the World 393 and 0, Campfire 378 and 0, Hymns 377 and 0, Originals 347 and 0. In every volume every frame of every screen is 262 lines in both emulators, and the stack's deepest byte is $F3. The studio's checker on each ROM for 600 frames: F4, every frame 262 lines. LISTEN with CYCLE was looked at in screenshots for Christmas (the tree, the rainbow, tiles of trees, a BIG bell) and Sea Shanties (the ship, the rainbow, tiles of ships, a BIG star, and the lighthouse after 1200 frames in the studio's checker).

## 2026-12-22: Christmas scenes, less snow

Michael asked for the Christmas tree without falling snow, twinkling on its own, and for Santa's face without snow. Both scenes lost their two snowfall sprites; the tree's lights still change with the tune. Christmas now has about 336 bytes free. `tools/test_rom.py christmas`: 360 PASS, 0 FAIL. He also asked for falling snow on the house. The house already uses both sprites (the lit window and the chimney smoke), so the snow will be drawn with the missiles and the ball, which the scenes do not use yet; that is planned with the menu rework.

## 2026-12-22: A title that picks the mode, a start screen for each, and snow at the house

Michael found the menu and the options screen hard to follow: up and down for the song, left and right for the mode, and every setting on a screen of its own. He agreed a new flow. The title picks the mode: `< SING >` under the parade, left and right for SING, PLAY or LISTEN, fire to go on. Each mode has a start screen with only its own rows: SING has SONG, PICTURE and START; PLAY has SONG, LEVEL, STICK and START; LISTEN has SONG, PLAYLIST, PICTURE and START. Up and down choose a row, left and right change it, fire starts. Fire held about 2 seconds goes back to the title. In SING and LISTEN a press of fire goes back to the start screen and left and right change the song; in PLAY fire held goes back. PLAYLIST takes the place of AFTER: ONE, ALL, LOOP ALL (the default) and LOOP ONE. PICTURE steps through AUTO, CYCLE, the scenes and the patterns by name, and its last value is the sprites, where fire opens the chooser. The OPTIONS screen is gone. He also asked for snow falling at the Christmas house, drawn with the missiles and the ball.

**Where it differs from the plan.** The start screens have no picture band: the band needs the RAM the rows use. The title shows no snow, because its band has no spare line for it. On PICTURE the last value shows the chosen sprite's name and FIRE TO PICK, not the word SPRITES. Select on the title steps the mode. Fire on any start-screen row starts the mode, not only on START. When LISTEN's ONE or ALL ends, the start screen comes back with the next song chosen.

**Room.** Everything fits in 32K F4, so no volume moved to 64K. The start screens and the snow cost about 400 bytes of code. The words compiler now lets a line of words start inside the blank bytes at the end of the line before it, which gave back more than that on every volume. Free bytes in all, before and after: Christmas 336 and 1145, Sea Shanties 4196 and 4665, Party Songs 8267 and 8407, Nursery 4550 and 5190, Marching 1580 and 1818, Music Hall 2477 and 3187, Around the World 707 and 1284, Campfire 191 and 912, Hymns 210 and 1142, Originals 8473 and 8483. RAM is unchanged: the variables end at $F0, and the start screen's row, the hold count and the PICTURE row's name use the shared area.

**Snow.** A scene can have `snow: <colour>`; only the house has it. Missile 0 and missile 1 draw a column of flakes each, one every 8 steps, falling a step every 4 and every 8 frames; the ball is one flake that falls into the chimney. Missile 0's column runs through the lit windows, where the flakes take the window's colour and disappear. The stack pointer is pointed at the enable registers and PHP writes each compare there, in the spare line each step has in SING and LISTEN.

**Two timing faults the tests found.** The colour change for the snow cost the scene loop four cycles. On Marching's parade and bandstand scenes the loop's last pass, which reads the tables for a step that is never drawn, crossed pages and made a line too long: 263 lines. The loop now leaves before those reads. Then the end of a song in LISTEN, which goes to the start screen from the music code, set up the PICTURE name and drew it in the same vertical blank: 273 and 280 lines on Nursery and Originals. On that frame the main loop now does nothing more after the music. Moving the name drawing to overscan instead was tried first and broke many screens in both emulators, so it was put back.

**Checks.** `tools/test_rom.py` was rewritten for the new flow: the title's mode row, every start screen's rows and values both ways, fire on release and held, Select and Reset, the difficulty switch, every PLAYLIST value from the first and the last song, the chooser from the PICTURE row, and the snow (no missile on other scenes or the title, each column moving at its own speed, the ball near the top). `tools/vcsemu.py` now draws the missiles. Full runs, PASS and FAIL: Christmas 394 and 0, Sea Shanties 354 and 0, Party Songs 366 and 0, Nursery 403 and 0, Marching 393 and 0, Music Hall 337 and 0, Around the World 414 and 0, Campfire 399 and 0, Hymns 398 and 0, Originals 368 and 0. The stack's deepest byte is $F3 on every volume. The studio's checker on each ROM for 600 frames: F4, every frame 262 lines; its tap runs end on every screen, the three start screens and the snow included, all 262 lines. Screenshots looked at: the Christmas title with `< SING >`, the three start screens, the chooser, fire held back to the title, SING and LISTEN at the snowy house, the Sea Shanties title, start screen and chooser, and Marching's parade in SING.

## 2026-12-22: Fitting songs into a 2600

A six-page handout, `FITTING.md`, on the site as `fitting.html` and `fitting.pdf` next to the manual. It covers the two voices, the notes the console can play (with a chart of the nearest 2600 note to each piano key from C3 to C7, made from the TIA's divider formula), how the compiler shifts and nudges each song to fit, how long a note lasts, the words as stored pictures, fitting verses to notes, what fills a 32K cartridge, where the songs come from, and what is still rough. Its figures come from the ten build reports: across 71 tunes the average tune note is 5 to 22 cents off and no tune note is more than 50; in 15 tunes the worst note is within 25. The site's download note no longer mentions the OPTIONS screen.

Michael also decided to keep the five songs whose tunes come from Sandburg's *American Songbag* (1927); SOURCES.md already gives the reasons.

## 2026-12-22: Two posters

`make posters` runs `tools/poster.py`, which draws two A2 posters at 150 dpi into `site/posters/`, each as a PDF and a half-size PNG. The lettering is the cartridges' own narrow font, drawn large. *The sprite library* shows all 222 sprites (the chooser's icons and the scenes' small parts left out), first frame only, grouped by theme with a gold label at the start of each group; the sprite size is the largest that fits the page. *The scenes* shows all 39 scenes from the ten cartridges, taken from the LISTEN screenshots the tests save, with each scene's name and its cartridge. The PDFs hold the picture without compression loss, so the pixels stay sharp. Both are linked from the site next to the manual.

## 2026-12-22: Box art and labels for the ten volumes

`make print` runs `tools/compose_print.py`, which makes a box front and back, a front and an end label for the cartridge, and PDFs to print them at 100%, for every volume, into `site/print/<volume>/`. It follows County Seat's tool: a 1500 by 2000 box at 300 dpi, a front label of 2 3/4 by 3 3/8 inches and an end label of 2 3/4 by 9/16, with 1/8 inch of bleed and crop marks, on A4 and US Letter.

One design for the series, so the ten read as a set on a shelf: a band in the volume's colour (a TIA colour each) with TWO VOICES in the cartridges' narrow font, the volume's name, two rules in the site's melody red and bass blue for the two voices, and a painting in a window. The back lists the songs (Marching's three marches marked as having no words), has a line for each of SING, PLAY and LISTEN, three screenshots from `preview/<volume>/`, the specification line, the site's address, the AI line as on County Seat's box, and the trademark line. The labels have no AI or credit line.

The paintings are new, one per volume, from limn with the studio's style line and negative, three seeds each. Marching, Around the World and Originals were painted again with a second prompt: the first Marching tries drew band members' faces too large, the first Around the World tries showed one land, and the first Originals tries showed a wall and a window with no cat. Five kept paintings had a scribble like a signature at the bottom, which the tool cuts off. `art/README.md` lists every prompt and seed. The paintings miss some of what the prompts asked for: no lit tree in the Christmas garden, no lighthouse by the ship, no volcano or pagoda in Around the World, no washing line at the Originals cottage.

The site lists the ten fronts small, near the manual and the songbooks, each with links to its box PDF and its label PDFs. The box front and the front label are saved as JPEGs to keep the site small; all of `site/print/` is about 31 MB. Michael has not yet said what he thinks of them.

## 2026-12-22: A tab for each cartridge

Michael found the landing page too long with ten cartridges on it, and asked for the song lists to fold away and for a tab per cartridge. The page now has a Cartridges section with ten tabs and the one player beside them. Choosing a tab puts that cartridge into the player (if it is switched on, the new one starts) and shows its panel: the name and its line, the box front, buttons for the ROM, the songbook to read and to print, the box and the labels, then its screens, then its songs. Each song is folded: its number and title show, and the recording and where the song comes from are inside. Only one recording plays at a time, and changing tab stops it.

Each tab has its own address, such as `#christmas` or `#sea-shanties`; `#birthday-party` and `#nursery-rhymes` work too. The old addresses `#play`, `#screens`, `#listen`, `#songbooks`, `#box-art` and `#download` still lead to the nearest place. What is the same for every cartridge stays in sections of its own after the tabs: how to play with PLAY's screens, the pictures, the manual with the handout, posters and the book of every song, and all the ROMs to download. The tabs work with the arrow keys and follow the ARIA tab pattern. Without JavaScript every panel shows, one after another.

Checked in headless Chrome at desktop and phone widths: the tabs, the keys, the addresses, a folded song opening and its MP3 playing, Switch on running the chosen cartridge, and a tab change loading the next ROM while it ran. No text, link or credit was lost; the visible text before and after was compared.

## 2026-12-22: A fixed key, and marks for sharp and flat

Song to Atari, a sister project, makes songs in this format from a MIDI file or a hum. Michael asked there whether a visitor should choose what happens when a note falls between two the console can play, and agreed to two choices: the key, and the other note for one that sounds sour. The compiler does its own tuning, so the format had to carry both or the cartridge would not match the page.

- `transpose: +2` fixes the key. Without it the search tries every key, as before.
- `+` or `-` at the end of a note takes the tone just above or below the pitch. The search takes no notice of the marks, so marking one note never moves the song.

Rules for every note (always flat, always sharp, random, sharp when rising and flat when falling) were measured on 73 of this series' songs and turned down. Nearest averages 11 cents out in the key the compiler picks; the others 38 to 47. Song to Atari's journal has the table.

The first ten volumes use neither setting, and all ten compile to exactly the same files as before. A scratch copy of Originals, with a fixed key and every fifth note marked, was built and run through `tools/test_rom.py`. It passed all 368 checks.

## 2026-12-22: Lullabies built

The eleventh volume, LULLABIES on the title: Brahms' Lullaby, Rock-a-bye Baby, All Through the Night, Sweet and Low, Golden Slumbers, Sleep Baby Sleep, Bye Baby Bunting, Fais dodo (in French) and Lavender's Blue. 32K F4, about 7,600 bytes free. Songs to sing quietly at bedtime, about nine and a half minutes in all.

**Where the tunes came from.** Every tune was read by eye from a scan of an old print on the Internet Archive, three by this session and six by two helper sessions, and the file was then compiled and checked. Brahms' Lullaby and Rock-a-bye Baby came from Albert E. Wier's *Songs the Whole World Sings* (1915); All Through the Night and Sweet and Low from *The Golden Book of Favorite Songs* (1923); Golden Slumbers and Sleep Baby Sleep from Levermore's *Abridged Academy Song-Book* (1918); Bye Baby Bunting from *Heart Songs* (1909); Fais dodo from Weckerlin's *Chansons et rondes enfantines* (1870); Lavender's Blue from Walter Crane's *The Baby's Opera* (1877). Only the tune line of each print was taken.

**Choices.**

- **Two songs are not on it.** Hush Little Baby has no old print of the tune sung today: Cecil Sharp's notations of 1918 were printed in 1932 and have other tunes. Wynken, Blynken and Nod is sung to Lucy Simon's tune of 1964. Twinkle Twinkle is already on Nursery.
- **Brahms' Lullaby** has the English words most people know ("Lullaby and good night"), as Wier prints them with no translator named. The *Golden Book*'s words, "translated by Arthur Westbrook", were not used.
- **Sleep, Baby, Sleep** loses its third verse ("Our Saviour loves His sheep"), as no cartridge but Hymns carries religious songs.
- **Fais dodo** is sung in French. Weckerlin prints three versions of the words; the cartridge sings all three, the familiar one first (with his Colin for Colas). It is the longest song, at about two and a half minutes.
- **Lavender's Blue** is the traditional song, not the 1948 "Lavender Blue (Dilly Dilly)". Crane's 3/8 is written as 6/8.
- **Slow and calm.** Every song is slower than its print marks: a beat about every 0.8 to 1 second. Rock-a-bye, Sweet and Low, Golden Slumbers, Bye Baby Bunting, Fais dodo and Lavender's Blue are in 6/8 at one dotted quarter a second.
- **Colours.** The words are a soft white ($0C) on a deep violet ($70), the ball and the moon a pale yellow, to be easy on the eyes in a dark room.
- **Song order** follows the pictures for AUTO: Brahms under the night sky, Rock-a-bye in the tree top, All Through the Night by the cradle, Sweet and Low on the moonlit sea ("wind of the western sea"), Golden Slumbers at bedtime, then Sleep Baby Sleep with the sheep, and round again.

**Pictures.** Five scenes, all dim and slow: nothing flashes. A night sky (stars that change every half second and shimmer between white and silver with the tune, a crescent moon, a sheep wandering over dark hills); a tree top (a tree at night, its leaves swaying, a cradle rocking in the top); a cradle (a dim nursery wall, a window with the moon in it, a cradle rocking on the floor); a moonlit sea (the moon's path on the water, the waves moving, a sailing boat drifting by); bedtime (a bed under a striped quilt, a teddy on the pillow, a night lamp on the bedside table). The moon is Halloween's crescent, the boat is World Songs', the teddy is Party Songs'. Six new sprites in `sprites/lullaby.txt` (cradle, night lamp, rocking horse, a jumping sheep, lavender, a sleepy cat) and five icons. Four slow parades: three sheep and a lamb, a teddy and two rocking horses, an owl and three stars, a cradle and a sleepy cat. Stars on the top row of a scene looked like tall bars in LISTEN, so the top rows were left empty. The nursery wall was first a brighter purple; it is darker now.

**Word fits that are guesses.**

- Brahms' Lullaby: the print sets one syllable over two eighths at the end of several bars ("with _", "With _", "be-_-decked", "is _", "ba-_-by's" and in verse 2 "thy _", "Bright _", "a-_-round", "my _", "dar-_-ling"), following the German.
- Sweet and Low, verse 2: its tune splits three held notes for "come to thee", "rest, on" and "come to thee".
- Golden Slumbers: "Gold-_-en", "Smiles _", "lov'd _", "do _ not cry _" and the last "lul-_-la-by", where the print beams the notes together.
- Fais dodo, verse 1: "Qui fait du cho-co-lat" splits the dotted quarter on "-cas".
- Bye Baby Bunting: "Bunt-_-ing" and "hunt-_-ing", following the print's slurs.

**Bars to check by ear.** Rock-a-bye's last bar goes A, E, F sharp, G ("cra-dle and all"), as printed. Sweet and Low bar 6: "breathe and blow" on G, E, A, and bar 14 "me" from A to A flat, as printed. Fais dodo: the second note of the first pickup is faint in the scan and was read as A. Sweet and Low's bass is 44 cents out at worst, Fais dodo's 45, near the edge of sour. Golden Slumbers' melody is 37 cents out at worst.

**A question for Michael.** The English words of Brahms' Lullaby are printed with no translator's name in the 1915 book, and none was found. They are treated as an anonymous work published more than 70 years ago, as Go Tell It on the Mountain and Clementine were. He may want to confirm he is content with that.

**Checks.** `python3 tools/test_rom.py lullabies`: 408 checks, 0 failures. Every frame of every screen is 262 lines in the project's emulation and in the studio's checker (title 4,355 frames, SING 36,813, LISTEN 15,116, PLAY 25,042 in the first), and the stack's deepest byte is $F3. The studio's checker on the ROM for 600 frames: F4 detected, every frame 262 lines. Every scene was looked at in LISTEN and in SING, with the title, its four parades, the chooser and the SING lines of every song. The MP3s and screens are in `preview/lullabies/`.

## 2026-12-22: Australian Bush Songs

Built a new volume, BUSH SONGS (`bush-songs`), with four songs: Waltzing Matilda, Click Go the Shears, Botany Bay and Bound for South Australia. Every tune was transcribed note by note from an old print: Waltzing Matilda from the Inglis edition of Marie Cowan's arrangement, Click Go the Shears from a Melbourne edition of Henry Clay Work's "Ring the Bell, Watchman!", Botany Bay from the 1885 burlesque *Little Jack Sheppard*, and Bound for South Australia from Laura Smith's *The Music of the Waters* (1888). Three of the four scans are in the National Library of Australia.

Click Go the Shears uses its first known words, "The Bare Belled Ewe", printed in the *Bacchus Marsh Express* on 5 December 1891. They are not quite the words people sing today, and their lines are longer than Work's tune, so each verse has its own split of the notes. Eight of the eleven stanzas are sung; the last three, at the bar, are left out.

Many bush songs were left out. The bushranger ballads end in shoot-outs, Moreton Bay rejoices in a killing, Sam Holt's first verse is racist, and several favourites (The Drover's Dream, Brisbane Ladies, Flash Jack from Gundagai) have no tune in print before the 1950s. Jimmy Sago, Jackaroo and The Stockman could come back if their airs are transcribed from a clearer print. Kookaburra and The Road to Gundagai are in copyright.

Four scenes: a billabong under ghost gums, where a swagman walks and a jumbuck drinks; a shearing shed seen from inside, with sheep in the pen and a kelpie on the board; a campfire with a billy under the Southern Cross, drawn as it is on the flag, its flames flickering with the tune; the red outback with kangaroos and an emu. Ten new sprites (swagman, merino, kangaroo, emu, kookaburra, kelpie, gum tree, billy, shears, the Southern Cross) and four chooser icons, in `sprites/bush.txt`. The title's parades: a swagman and his jumbuck, kangaroos and an emu, sheep and a kelpie, and the troopers riding after the swagman.

Every melody note is within 42 cents of the song's tuning (the bass of Waltzing Matilda reaches 52 cents at worst). The cartridge has about 3,600 bytes free. tools/test_rom.py: 338 PASS, 0 FAIL; every frame 262 lines in both emulators. The studio checker: every frame 262 lines over 600 frames. The title, the four scenes in SING and LISTEN, the parades and the SING words were looked at in screenshots.

## 2026-12-22: Popular Classics built

A new volume, CLASSICS on the title: nine well-known classical tunes with no words, to listen to and play along with. Ode to Joy, Für Elise, The Blue Danube, the Can-Can, Morning from Peer Gynt, The Entertainer, Eine kleine Nachtmusik, In the Hall of the Mountain King and the William Tell Overture's finale. Each is a play-along piece, as Marching's three marches are: SING shows the ball over a row of note signs, and PLAY and LISTEN work as for any song. 32K F4.

**Where the tunes came from.** The composers died long ago, but a modern edition can carry its own copyright, so every tune was read by eye from a scan of a print published before 1930, on the Internet Archive or Wikimedia Commons. Beethoven's Ninth from Breitkopf & Härtel's four-hand arrangement; Für Elise from Schirmer's 1880 print; the Blue Danube from an 1871 San Francisco print; the Can-Can from an 1870 Philadelphia "Orpheus Galop"; both Peer Gynt pieces from Grieg's own piano arrangement in Schirmer's Library, 1899; The Entertainer from the 1902 first edition; Eine kleine Nachtmusik from the Peters four-hand edition; William Tell from an 1885 first-violin part. IMSLP's own downloads asked for a bot check, so the IMSLP scans were taken from their copies on the Internet Archive. Only the tune line was taken; the bass comes from the chords.

**Choices.**

- **Nine pieces**, the most a cartridge holds. Vivaldi's Spring was wanted, but no old print could be fetched. The Toreador Song, Rondo alla Turca, Hungarian Dance No. 5 and the Sugar Plum Fairy were left for later.
- **Lengths.** The pieces with room play longer: Ode to Joy's theme twice with its repeats, Für Elise's A and B sections as printed, the whole first waltz of the Blue Danube with its second strain, 24 bars of the Mountain King. Morning, Eine kleine Nachtmusik and William Tell are short (13 to 18 seconds): their next passages could not be read surely enough.
- **Room.** The cartridge has about 11,950 bytes free, but the music must sit in one bank, and that bank has 380 bytes left, so nothing longer fits without a change to the build.
- **Tempos** were chosen so that every note is at least 4 frames long and the tempo divides every note: Für Elise's sixteenths are 11 frames, the Can-Can's eighths 12, William Tell's sixteenths 6. In the Hall of the Mountain King plays at one tempo where the print speeds up.
- **Octaves and key.** The Mountain King is two octaves above the print, Ode to Joy one. The Entertainer's introduction ends an octave higher than printed, and its key is fixed (`transpose: -6`) so that its bass sits in tune.
- **Bass changes.** Für Elise: B for G under the middle section's second bar. Can-Can: C for A minor, and the G bars hold G without the fifth.

**Pictures.** Four scenes, in AUTO order by song: a concert hall (an organ whose pipes change colour with the tune, three violinists on a riser, a conductor in front, the audience's heads below); a grand piano and its pianist in a spotlight that brightens and dims with the tune; a ballroom with tall windows whose glass changes with the tune, three chandeliers and two waltzing couples crossing a chequered floor; an opera house with gilded boxes whose lamps change with the tune, a singer on the stage and notes drifting over her. Eight new sprites in `sprites/classics.txt` (conductor, violinist, violin, grand piano, pianist, waltzers, diva, chandelier) and four icons. Four parades: a conductor and three violinists, three waltzing couples, a singer and three notes, three violins and a harp. The song order follows the pictures: Ode to Joy in the concert hall, Für Elise at the piano, the Blue Danube in the ballroom, the Can-Can (from an operetta) at the opera, and round again.

**Checks.** The full test (`tools/test_rom.py classics`): 377 PASS, 0 FAIL, every frame 262 lines in both emulators. The studio checker: F4, every frame 262 lines over 600 frames. No melody note is more than 50 cents out (the worst are 50, in Für Elise and Morning); no bass note more than 52 (The Entertainer). The title, every scene, the four parades and the SING screen were looked at in the screenshots; the first waltzing couple looked like two rabbits and was redrawn, the spotlight was dimmed so it no longer looks like a pyramid, and the dark sprites were given grey so they show on the black title.

**Bars to check by ear.** The Blue Danube bar 15 (F sharp or G in the print) and its second strain's high notes. Morning's last bar, which ends in G sharp major as printed. Eine kleine Nachtmusik bars 5 to 8, read from the four-hand Primo with its trills left out. The Entertainer's introduction, whose last bar is an octave up.

## 2026-12-22: Three new volumes on the site, in the docs, the songbooks, the posters and the boxes

Lullabies, Australian Bush Songs and Popular Classics are now in everything that lists the volumes: the Makefile, the songbook, poster and print tools, SOURCES.md, the specification, VOLUMES.md, the manual, the README and the site. The text for each came from notes written when its cartridge was built; those notes are used up and gone.

- **Site.** A tab for each, built like the others: the box, the ROM, the songbook and the box and labels to download, the title, SING and LISTEN screens, and every song folded away with its credit and its MP3. The planned cards for the three are gone from Coming next; Two Voices: Complete stays. Thirteen cartridges, 310 drawings in the sprite library, 246 sprites on the poster and 52 scenes.
- **Songbooks.** One for each new volume (Lullabies 12 pages, Australian Bush Songs 16, Popular Classics 8) and every song in one book of 124 pages. The songbook tool read each song's credit from the site's old song lists; it now reads them from the tabs. Fais dodo gets its accents back in the book (frère, gâteau, sœur, là-haut).
- **Posters.** The sprite poster still fits the A2 page, its sprites drawn a little smaller. The scenes poster now has 52 scenes and goes to seven across when six would run off the page.
- **Boxes.** Three paintings, made as the other ten were, recorded in `art/README.md`: Lullabies (seed 41, second prompt; the first prompt gave no cradle), Australian Bush Songs (seed 37, a campfire by a billabong under gum trees) and Popular Classics (seed 37, an opera house with a small orchestra). Popular Classics has no words, so its box says A PLAY-ALONG CARTRIDGE, counts nine pieces and describes SING as note signs.
- **Waltzing Matilda** left the "Still being checked" list: the cartridge sings the Inglis edition of Marie Cowan's 1903 arrangement, not the American one of 1941.
- **Fitting songs into a 2600** has new figures from all thirteen build reports: 93 tunes, 17 whose worst note is within 25 cents, and 1 to 12K left over (Popular Classics has the most room, but its music bank is nearly full).

## 2026-12-22: Build your own

Michael asked whether visitors could pick songs or cartridges and have a cartridge built for them. A new page, `site/mix.html`, lets them choose up to nine songs from any of the thirteen volumes, pick one volume's pictures and colours, and type a name for the title screen. Pressing Build makes the ROM in the browser, to play on the page or download. The address keeps the choice, so a cartridge can be saved or shared as a link.

- **How it runs.** The build is plain Python, so the page loads Pyodide (Python compiled to WebAssembly, about 10 MB the first time) in a worker and runs the same tools on the same song, scene and sprite files, which `make mix` packs into `site/mix/kit.zip`. The first build takes about 7 seconds with the download, later ones about 2. `tools/mix.py` puts the chosen songs together, with Deck the Den keeping Deck the Halls' tune, and does the same from the command line.
- **The fallback assembler** was not making the same ROM as dasm: it treated names as one whatever their case, so the variable `parade` and the routine `Parade` were mixed up and the title's parade copied from the wrong place. It now keeps case as dasm does, fills unused bytes with $FF and the gaps of `align` and `ds` with zeros. Every volume now comes out byte for byte the same with either. It also runs inside the build now, since a web page cannot start another program.
- **Sprite colours in a set's order.** The picture compiler laid out the sprites' colour columns in the order of a Python set, which differs between the 64-bit Python here and the page's 32-bit one, so the page's ROM differed in bank 1. They now go longest first, then in the order the sprites come. The bytes of bank 1 move in every volume, so all thirteen were rebuilt and tested again.
- **How full.** A mix of long songs runs out of room: six random songs with 32 verses between them did not fit. `make mix` measures what each song takes by building it alone (a few minutes), and the page shows a bar of how full the cartridge will be. Against 56 builds of random mixes, every one estimated at 97% or less fitted, one at 99.5% did not, and none over 100% did. A cartridge too full says so in words; so does a name the font cannot draw or that is too wide.
- **Tests after the rebuild.** All thirteen volumes: 0 FAIL, with the same number of checks passed as before (Christmas 394, Sea Shanties 354, Party Songs 366, Nursery 403, Marching 393, Music Hall 337, Around the World 414, Campfire 399, Hymns 398, Originals 368, Lullabies 408, Bush Songs 338, Classics 377). The rebuilt ROMs are now the ones on the site.
- **A mix tested.** The full checks (`tools/test_rom.py mix`) on the five-song mix the page built (Jingle Bells, Deck the Den, Abide with Me, Ode to Joy, Waltzing Matilda, with the Campfire pictures): 350 PASS, 0 FAIL. It is the same ROM, byte for byte, as the one the page made in the browser.

## 2026-12-22: The site after an audit

Michael asked for an audit of the site: is the layout right, and does Build your own make sense?

- **A shorter main page.** From about 14 screens to under 8 on a desktop, and from 19 to 11 on a phone. Build your own now comes straight after the cartridges. How to play is short, because the manual has every setting and picture. The table of songs left out is on the Sources page only, and the ROMs are on the tabs only. The menu has seven links in place of nine and scrolls away on a phone.
- **A joystick for phones.** The player only told people about keys. On a touch screen there is now a round pad and a FIRE button (`site/pad.js`), on both pages. The emulator's own hidden touch zones are off there, since they stopped the page scrolling.
- **Build your own.** The choice goes into the address as it is made, so a reload keeps it. When the choice changes after a build, the page says the cartridge below is the old one. On a phone a bar at the bottom counts the songs and goes to the cartridge.
- **Wording.** The page said every song had all its verses, but some verses were cut. The descriptions for search engines and shared links named only Christmas and sea shanties.
- **Checked** in headless Chrome at desktop and phone size, with simulated touches for the pad.
- **Later, perhaps:** hearing a song in the builder before choosing it, a search box, and ready-made mixes.

## 2026-12-25: Your own songs in Build your own

Michael wanted people to be able to make a cartridge of their own songs, and asked where that belongs: here, in Song to Atari, or in a new project like Picture Cart. He chose here. The thirteen volumes stay a curated series.

- **Getting a song in.** Song to Atari has a "Put it on a cartridge" button. It opens Build your own with the tune in the part of the link after the #, which a browser does not send to a server. The tune joins the cartridge last worked on, so several can be added one after another. A saved song file can also be chosen or dropped on the page.
- **Words** are optional: one syllable for each note, with hyphens. A line of the screen holds about 12 letters, so long lines are broken for you. If the count is wrong, the page says where the words run out or what is left over.
- **Checking.** Each song is built alone first, which finds mistakes and measures how much room it takes.
- **The link** to a cartridge holds your own songs and their words, and the page says so.
- **Tried in Chrome** with no window: two tunes sent from Song to Atari, one with words, built into a cartridge with *Oh My Darling, Clementine*, and played.
- **A mix tested.** The full checks on a cartridge with two songs of our own, one with words typed in, and *Home on the Range*: 318 PASS, 1 FAIL. The one is in *Home on the Range*, which the checks reach only when it is in a mix. It comes out the same on cartridges built with the code from before this change. A note is missed on the very frame that the next is hit, so the streak is 1 and white is the right colour; the check looks at the streak a frame earlier. The check has not been changed.
