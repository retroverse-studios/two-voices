# Sources

Where the songs come from, what was looked at before building, and how Two Voices is made. Kept up to date as volumes are added.

## How Two Voices is made

- **Clean room.** The music engine, the song compiler, the text display, the pictures' code and every screen were written for this project. No code from other 2600 cartridges was copied or adapted. What is known about the console's sound and display comes from the scene's public documentation, starting with the Stella Programmer's Guide; [AI-USE.md](AI-USE.md) names it and the tools.
- **Open source.** The code, the ROMs and the song files are under the MIT licence ([LICENSE](LICENSE)). The documents are under CC BY-NC-SA 4.0 ([LICENSE-DOCS](LICENSE-DOCS)).
- **Free music only.** Every tune and every word is in the public domain, or under a licence that allows any use (CC0 or CC BY). The tune is taken from an old printed source or a plain transcription of one, not from a recent arrangement or recording, which can carry its own copyright. Each song's `source:` line in `songs/<volume>.txt` says where it came from.

## The songs

### Christmas

| Song | Tune | Words |
| --- | --- | --- |
| Jingle Bells | James Lord Pierpont, "One Horse Open Sleigh", 1857 | Pierpont, as sung since the 1859 edition |
| We Wish You a Merry Christmas | West Country, origin unknown. First documented in Arthur Warrell's arrangement, Oxford University Press, 1935 (Warrell died 1939) | West Country, as in Warrell's arrangement |
| Deck the Halls | Traditional Welsh, "Nos Galan" | Thomas Oliphant, 1862 |
| Good King Wenceslas | "Tempus adest floridum", *Piae Cantiones*, 1582 | John Mason Neale, 1853 |
| Silent Night | Franz Xaver Gruber, 1818 | Joseph Mohr; English by John Freeman Young, 1859 |
| Hark! The Herald Angels Sing | Felix Mendelssohn, 1840, arranged by William H. Cummings, 1855 | Charles Wesley, 1739, altered by George Whitefield, 1753 |
| Deck the Den | "Nos Galan", as Deck the Halls | RetroVerse Studios, 2026, written for Third Voice |

We Wish You a Merry Christmas is the one carol here not clearly in the public domain everywhere. The tune as sung today is known only from Warrell's 1935 arrangement ([Wikipedia](https://en.wikipedia.org/wiki/We_Wish_You_a_Merry_Christmas), [University of Bristol](https://bristol.ac.uk/news/2017/december/we-wish-merry-christmas.html)). It is free where copyright lasts 70 years after the author's death, as in the UK, the EU and Australia, since 2010. In the United States a 1935 publication can stay protected until the end of 2030. Whether it stays on the cartridge is being decided.

Deck the Den's words are the studio's own. They are published on Third Voice under CC BY-NC-SA 4.0; their licence for the cartridge is being settled so that it matches the cartridge's open licence.

### Sea Shanties

| Song | Tune transcribed from | Words |
| --- | --- | --- |
| Drunken Sailor | Score on [flutetunes.com](https://www.flutetunes.com/) | Traditional |
| Spanish Ladies | Score on flutetunes.com (Roud 687) | Traditional |
| Blow the Man Down | ABC on [Mainly Norfolk](https://mainlynorfolk.info/), from the BBC's *Singing Together*, 1969 | Traditional |
| Leave Her Johnny | ABC on Mainly Norfolk, from *Singing Together*, 1968 | Traditional |
| Shenandoah | Score on flutetunes.com | Traditional |

The tunes are traditional. To check: that each transcription used is a plain copy of the traditional tune, or else re-transcribe it from a printed collection old enough to be in the public domain.

### Birthday and Party

Being chosen. See [VOLUMES.md](VOLUMES.md).

## Songs left out, and why

| Song | Why |
| --- | --- |
| The Wellerman | Its words and tune were not found in a source old enough to be sure of; replaced by Spanish Ladies |
| Kookaburra Sits in the Old Gum Tree | Marion Sinclair, 1932; still in copyright, and the copyright has been enforced in court |
| The Wheels on the Bus | Verna Hills, 1939; still in copyright |
| Rudolph the Red-Nosed Reindeer, Frosty the Snowman, White Christmas, Jingle Bell Rock | 20th-century songs, still in copyright |

Happy Birthday to You was once on this list. It is now in the public domain: a US court declared so in 2016 ([WIPO Magazine](https://www.wipo.int/en/web/wipo-magazine/articles/in-the-courts-court-confirms-legal-status-of-happy-birthday-to-you-55581), [IPWatchdog](https://ipwatchdog.com/2016/07/28/happy-birthday-to-you-settlement/)), and in the European Union its term ended at the start of 2017, 70 years after Patty Hill's death in 1946.

## Pictures

The sprite library (`sprites/*.txt`, 168 sprites, all shown in `preview/sprites.png`) has two kinds of sprite. Each sprite's `from:` line says which.

- **Drawn for Two Voices (122).** Drawn by generative AI models for this project: the Christmas, Halloween, sea, party, everyday and arcade sprites, the chooser's icons and the scenes' props. The arcade sprites (a tank, an alien, a chalice, a robot and the rest) are new drawings in the spirit of the early games, not copies of any game's graphics.
- **Taken from the studio's own games (46).** Sprites from RetroVerse Studios' earlier 2600 games, copied from their source and, where a sprite was wider than 8 pixels or taller than 16 rows, redrawn to fit. The `from:` line gives the file and table each came from and what was changed.

| Game | Sprites | Which |
| --- | --- | --- |
| Wake Diver (`wake-diver`) | 7 | Diver, Seabed walk, Air tank, Shark, Anglerfish, Chest, Ship's bell |
| Keepers (`keepers`) | 18 | Keeper, Arcade, Iguanodon, Stegosaur, Triceratops, Brachiosaur, Allosaur, T. rex, Tank engine, Goods loco, Car, Gas station, Sailboat, Rain cloud, Storm cloud, Airliner, Light plane, In flight |
| Deep Six (`deep-six`) | 10 | Climber, Miner, Mine cart, Lantern, Gem, Sea mine, Jellyfish, Wreck, Hang glider, Bird |
| Last Spur (`last-spur`) | 3 | Horse, Cowboy, Campfire |
| Dot & Dash (`dot-and-dash`) | 2 | Courier, Van |
| Lot & Block (`lot-and-block`) | 3 | House, School, Fire house |
| Stella's Evolution (`stellas-evolution`) | 1 | Stella |
| Many Worlds (`many-worlds`) | 2 | Crown, Rocket |

The scenes (`scenes/<volume>.txt`) were drawn for Two Voices: the Christmas tree and the ship come from version 1's pictures, the rest are new. The mazes are made by the picture compiler.

## Other cartridges with songs

Carols on the 2600 have been done before. These were found in a search in December 2026, after version 1 was built; none of their code was looked at or used. As far as the search found, none shows the words with a bouncing ball, and none has a play-along mode.

| Cartridge | What it is | Code |
| --- | --- | --- |
| *A Very 2600 Christmas*, Ben Larson, 2011 | Eight Christmas songs; the joystick changes song ([AtariAge](https://forums.atariage.com/topic/189972-a-very-2600-christmas/), [Atari Projects](https://atariprojects.org/?p=505)) | ROM only |
| *Reindeer Rescue*, Bob Montgomery, 2005 AtariAge holiday cartridge | A game with seven carols as its music ([AtariAge Store](https://store.atariage.com/products/reindeer-rescue-atari-2600)) | Source posted on AtariAge in 2006 ([blog](https://forums.atariage.com/blogs/entry/966-reindeer-rescue-bug/)); no licence found |
| *Stella's Stocking*, 2007 AtariAge holiday cartridge | Five Christmas games by several authors on a 64K cartridge, with a music menu ([AtariAge Store](https://store.atariage.com/products/stellas-stocking-atari-2600)) | ROMs only |
| AtariAge Holiday Greetings cartridges, 2003 to 2007 | Holiday cartridges given away by AtariAge ([MobyGames](https://www.mobygames.com/group/10861/atariage-holiday-greetings-cartridges/)) | Not found |
| *Mean Santa* | A Christmas game; its source was released free in 2019 ([AtariAge](https://forums.atariage.com/topic/299264-mean-santa-rom-full-source-code-manual-now-available-free/)) | Source, free |

What Two Voices adds: the words on screen two lines at a time with a bouncing ball (Sing), a play-along mode (Play), a series of volumes built from plain song files by one compiler, and all of it open source.

If you know of a 2600 cartridge that does this already, please [open an issue](https://github.com/retroverse-studios/two-voices/issues), and it will be added here.
