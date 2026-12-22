# Two Voices: the manual

Two Voices is a series of singalong cartridges for the Atari 2600. Each cartridge is a volume of songs: Christmas, Sea Shanties, Party Songs, Nursery, Marching, Music Hall, Around the World, Campfire, Hymns and Spirituals, and Originals. The console's sound chip has two voices. One sings the tune and the other plays a bass line under it.

Every cartridge works the same way, so this one manual covers them all. Each one has four things to do with its songs:

- **SING**: the words on screen, two lines at a time, with a ball that bounces from syllable to syllable.
- **PLAY**: the notes of the tune fall down the screen, and the tune only sounds when you catch them in time.
- **LISTEN**: the picture fills the screen and the songs play one after another.
- **OPTIONS**: the level, the picture, what LISTEN does at the end of a song, and how the joystick moves in PLAY.

![The Christmas title screen: a tree in the snow, the names, and a parade of reindeer](site/img/christmas/title.png)

## Getting started

**In your browser.** The [Two Voices site](https://two-voices.retroverse.studio/) runs each cartridge's own ROM in the page. Choose a cartridge, press **Switch on**, click the screen, then use the arrow keys for the joystick and Space for fire. M turns the sound off and on. A gamepad works too. The buttons under the screen are the console's SELECT and RESET switches and the left difficulty switch.

**In Stella.** Download a ROM from the site and open it in [Stella](https://stella-emu.github.io/), the free 2600 emulator. The keys:

| Key | What it is |
| --- | --- |
| Arrow keys | The joystick |
| Space | Fire |
| F1 | Game Select |
| F2 | Game Reset |
| F5 and F6 | The left difficulty switch, A and B |

On a Mac laptop, hold Fn with the F keys: Fn+F2 is Reset.

**On a 2600.** Copy the ROM to a flash cartridge such as the Harmony and play it on the console. The cartridges are NTSC, 32K each, with F4 bank switching and no extra chips.

You never need the console's switches. Everything they do can be done with the joystick and the OPTIONS screen (see [Switches and the joystick](#switches-and-the-joystick)).

## The menu

Press fire on the title to reach the menu. It has two rows.

- **The song.** A small picture, the song's number and its title. Push up and down to choose.
- **The mode.** SING, PLAY, LISTEN or OPTIONS. Push left and right to choose.

The first two bars of the chosen song play quietly while you choose. Press fire to start.

![The menu: SONG 3 OF 7, DECK THE HALLS, and SING between two arrows](site/img/manual/menu.png)

## SING

The picture fills the top of the screen. The words come two lines at a time below it. The line being sung is bright and the next one waits below it in grey. The ball hops along the words and lands on each syllable as it is sung.

Every verse on the cartridge is sung. Then the menu comes back with the next song chosen.

- Push right for the next song, or left for the one before. Each starts from its beginning.
- Press fire to stop and go back to the menu.

A few pieces on Marching are marches with no words: Pack Up Your Troubles, The Stars and Stripes Forever and Colonel Bogey. In SING the cartridge shows a row of note signs for them, one for each note, and the ball hops along those.

![SING: Jingle Bells, with the Christmas tree above the words](site/img/christmas/sing.png)

## PLAY

The notes of the tune fall down the screen in three lanes: low notes on the left, middle notes in the middle and high notes on the right. A catcher sits on the line at the bottom. Move it to the note's lane and press fire as the note reaches the line.

- A note you catch plays. A note you miss is silent, and the bass plays on, so you hear the tune only as well as you play it.
- A little early or a little late still counts.
- Hits and your current streak show at the top of the screen.
- **Streak colours.** The notes change colour as your streak grows: white, then yellow at 10, orange at 20, red at 30 and purple at 40. A miss turns them white again.
- **Stopping.** At NORMAL the song stops after 10 misses in a row, and at HARD after 5. When you are three misses from stopping, the notes flash red as a warning. At EASY the song never stops.
- **Back to the menu.** Hold fire down for about 2 seconds.

![PLAY: notes falling in three lanes towards the line](site/img/christmas/play-difficulty-a.png)

![PLAY with a streak of 22: the notes have turned orange](site/img/christmas/play-streak.png)

![PLAY after several misses in a row: the notes flash red](site/img/christmas/play-warning.png)

**The result.** At the end of the song the screen says FINISHED, or STOPPED if too many notes were missed in a row. Then it shows the notes you hit, out of how many, your score as a percentage, and your longest streak. Press fire to go back to the menu.

![The result: FINISHED, notes hit 52 out of 52, score 100%, best streak 52](site/img/christmas/result-finished.png)

## LISTEN

The picture fills the whole screen and the song plays, every verse. For the first few seconds the song's title shows at the bottom, a line at a time, then it goes.

The picture is the one chosen under PICTURE on the OPTIONS screen. Choose CYCLE there and LISTEN goes through the pictures on its own, a new one about every 17 seconds (see [Pictures](#pictures)).

When the song ends, the AFTER setting on the OPTIONS screen decides what happens next. As it starts, LISTEN plays on round the whole cartridge for as long as you like.

- Push right for the next song, or left for the one before.
- Press fire to stop and go back to the menu.

![LISTEN with the title showing under the picture](site/img/manual/listen-title.png) ![LISTEN: the picture over the whole screen](site/img/christmas/listen.png)

## OPTIONS

Choose OPTIONS on the menu and press fire. Push up and down to choose a line, and left and right to change it.

![The options screen: LEVEL NORMAL, PICTURE, AFTER LOOP, STICK STEP and BACK](site/img/christmas/options.png)

| Line | Settings | What it does |
| --- | --- | --- |
| LEVEL | EASY, NORMAL, HARD | **EASY**: one lane, press fire only, and the song never stops early. **NORMAL**: three lanes; the song stops after 10 misses in a row. **HARD**: three lanes, less time either side of each note, and the song stops after 5 misses in a row. It starts at NORMAL. |
| PICTURE | AUTO, CYCLE, or one picture | Press fire to open the picture chooser (see [Pictures](#pictures)). It starts at AUTO. |
| AFTER | STOP, NEXT, LOOP | What LISTEN does when a song ends. **STOP**: back to the menu. **NEXT**: play the next song, and stop after the last. **LOOP**: play the next song, and go round from the last to the first. It starts at LOOP. |
| STICK | STEP, HOLD, CATCH | How the catcher moves in PLAY (below). It starts at STEP. |
| BACK | | Back to the menu. Fire on any line but PICTURE does this too. |

**STICK.** Three ways to move the catcher in PLAY:

- **STEP.** Each push left or right moves the catcher one lane, and it stays there when you let go. From the high lane, right goes round to the low lane; from the low lane, left goes round to the high lane. Each song starts in the middle lane.
- **HOLD.** The catcher follows the stick: left for the low lane, centre for the middle, right for the high lane.
- **CATCH.** The catcher moves as at STEP, and a note in its lane plays by itself as it reaches the line. There is no fire to press. It is for young children, who can play by steering alone.

At EASY there is one lane and fire plays the notes, whatever STICK says.

![PLAY at STICK CATCH: the catcher steers into the lane of the next note](site/img/manual/play-catch.png)

The settings hold until the console is switched off.

## Switches and the joystick

The 2600's switches work, and the joystick can do everything they do.

| Switch | What it does | Or with the joystick |
| --- | --- | --- |
| Game Select | The next song, from anywhere. In LISTEN the next song plays. | In SING and LISTEN, push right |
| Game Reset | Back to the menu, from anywhere | Fire in SING and LISTEN; hold fire for 2 seconds in PLAY |
| Left difficulty switch | Moving it to B sets LEVEL to EASY; moving it to A sets NORMAL | LEVEL on the OPTIONS screen |

The difficulty switch counts only when it is moved, not by where it sits. The cartridge always starts at NORMAL, whichever way the switch is set. The switch and the OPTIONS screen both set LEVEL, and the last change counts.

Each push or press acts once: holding it down does not repeat it. A fire press still held when a song starts does nothing until you let go and press again.

## Pictures

Choose OPTIONS, then PICTURE, and press fire. The chooser opens.

- **The first page** has AUTO, CYCLE, the volume's scenes and six patterns.
- **The other pages** are sprites, the small drawings the cartridge carries, six to a row.

Push the stick to move the cursor; the name of the picture under it shows at the bottom. Left and right go to the previous or next picture, page after page. Up and down move a row. On a sprite page, push down to the **TILE / BIG** line: TILE shows the sprite as a row of six small tiles that drift and bob to the beat, BIG shows one sprite four times as wide. Press fire to choose, and the chooser goes back to the options.

![The picture chooser: AUTO, CYCLE, the scenes and the patterns](site/img/christmas/pick.png)

- **AUTO.** Each song has a scene of its own: song 1 the first scene, song 2 the second, and so on. The title shows the first scene. The cartridge starts at AUTO.
- **CYCLE.** The picture changes by itself about every 17 seconds: each of the volume's scenes, then the six patterns, then six of its sprites, as tiles and BIG by turns, then round again. It is meant for LISTEN, and it works in SING, on the title and on the menu too.
- **Scenes.** Each volume has its own (listed under [The ten cartridges](#the-ten-cartridges)). Lights, flames and candles in them change with the tune.
- **Patterns.** RAINBOW (moving bands of colour), CIRCLE OUT and CIRCLE IN (a circle growing out or in), PULSE and FLASH (on every note), and MAZE (a maze that draws itself path by path).
- **Sprites.** Each cartridge carries the sprites that suit its volume. Some come from the studio's other 2600 games: the diver from Wake Diver, the keeper and the dinosaurs from Keepers, and more. The whole library is on the [contact sheet](site/img/sprites.png).
- **The title parade.** Under the title, a few of the volume's sprites walk or fly across. Four parades take turns.

The picture you choose shows in SING, LISTEN, on the title and on the menu, until the console is switched off.

![SING with tiles: a row of small Christmas trees](site/img/christmas/sing-sprite-tile.png) ![SING with one big sprite: a sprig of holly](site/img/christmas/sing-sprite-big.png) ![SING with the rainbow pattern](site/img/christmas/sing-pattern-rainbow.png)

## The ten cartridges

Each cartridge has its songs, its scenes and a songbook. The songbooks have every word the cartridges sing, and where each song comes from. Download them from the [site](https://two-voices.retroverse.studio/#songbooks).

### Christmas

Jingle Bells, We Wish You a Merry Christmas, Deck the Halls, Good King Wenceslas, Silent Night, Hark! The Herald Angels Sing, and Deck the Den, new words to Deck the Halls written for the studio's Third Voice albums.

Scenes: a Christmas tree whose lights follow the tune, a log fire, a snowman, a house in the snow, Santa.

![The Christmas title](site/img/christmas/title.png)

### Sea Shanties

Drunken Sailor, Spanish Ladies, Blow the Man Down, Leave Her Johnny, Shenandoah.

Scenes: a ship on the waves, a lighthouse whose lamp follows the tune.

![The Sea Shanties title](site/img/sea-shanties/title.png)

### Party Songs

Happy Birthday to You, For He's a Jolly Good Fellow, Auld Lang Syne, Pop Goes the Weasel, Here We Go Round the Mulberry Bush, When the Saints Go Marching In. In Happy Birthday the screen shows NAME where you sing the name.

Scenes: a birthday cake whose candles flicker with the tune, a party table, fireworks.

![The Party Songs title](site/img/birthday-party/title.png)

### Nursery

Twinkle, Twinkle, Little Star, Mary Had a Little Lamb, Row, Row, Row Your Boat, Hickory Dickory Dock, Frère Jacques, Old MacDonald Had a Farm, London Bridge Is Falling Down, Humpty Dumpty, Baa, Baa, Black Sheep. Row, Row, Row Your Boat and Frère Jacques are sung as rounds: the second voice sings the tune two bars behind the first.

Scenes: a starry night, a farm, a river, a clock tower.

![The Nursery title](site/img/nursery-rhymes/title.png)

### Marching

When Johnny Comes Marching Home, The Grand Old Duke of York, The British Grenadiers, Yankee Doodle, It's a Long Way to Tipperary, Over There. Three marches to play along with, with no words: Pack Up Your Troubles, The Stars and Stripes Forever, Colonel Bogey.

Scenes: a parade, a hill, a bandstand, flags.

![The Marching title](site/img/marching/title.png)

### Music Hall

Daisy Bell, Oh! I Do Like to Be Beside the Seaside, In the Good Old Summer Time, Waiting at the Church.

Scenes: a stage with curtains and footlights, a pier, a bicycle made for two.

![The Music Hall title](site/img/music-hall/title.png)

### Around the World

Sur le Pont d'Avignon, Funiculì, Funiculà, Sakura Sakura, Alouette, Molly Malone, Muss i denn, Santa Lucia, La Cucaracha, Loch Lomond, each in its own language. The title screen calls it World Songs. The screen's font has A to Z and no accents, so the words are in plain capitals; the songbook gives them their accents.

Scenes: the bridge at Avignon, Vesuvius, a cherry tree, a globe, a Dublin street.

![The World Songs title](site/img/around-the-world/title.png)

### Campfire

Oh My Darling, Clementine, Home on the Range, Low Bridge, Everybody Down (the Erie Canal), On Top of Old Smoky, Red River Valley, Down in the Valley, This Old Man, She'll Be Coming Round the Mountain.

Scenes: a campfire under the stars, the prairie at night, a canal, a mountain with a train.

![The Campfire title](site/img/campfire/title.png)

### Hymns and Spirituals

Amazing Grace, All Things Bright and Beautiful, Michael, Row the Boat Ashore, Swing Low, Sweet Chariot, Abide with Me, Go Tell It on the Mountain, Down by the Riverside, The Battle Hymn of the Republic. The religious songs have a cartridge of their own, so that no other cartridge carries them. The four spirituals were made by enslaved African Americans; the cartridge takes each from the collection that first printed it.

Scenes: a stained-glass window whose panes change colour with the tune, a sunrise, a riverside, a chariot in the evening sky.

![The Hymns title](site/img/hymns/title.png)

### Originals

Six new songs written for Two Voices: The Odd Sock, Rain on the Roof (a round), Pass It On, Toast It Slow, Sleepy House, The Tidy-Up March. Their words and tunes are under the Creative Commons Attribution licence (CC BY 4.0): anyone may use them, with credit to RetroVerse Studios.

Scenes: a house with a washing line, the house in the rain, a party, a campfire, the house at bedtime.

![The Originals title](site/img/originals/title.png)

## About these cartridges

Two Voices is made by RetroVerse Studios with the help of generative AI models, under the direction of Michael Borck. The models transcribed the tunes, fitted the words to the notes, wrote the song compiler, the 6507 code and the tests, drew the pictures, and wrote the words and tunes of the six Originals and the words of Deck the Den. Michael had the idea, chose the volumes and their songs, and decided what each cartridge should do. The songs are traditional or by their composers and writers, long in the public domain; the tools the cartridges are built and checked with, such as the dasm assembler and the Stella emulator, were written by people.

Michael checks every cartridge by playing it in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, and will test on an UnoCart and a Wi-Fi cartridge next. He does not review the code line by line; automated checks run every cartridge in two emulators and test every screen, every verse and every setting. [How AI was used](AI-USE.md) gives the full account.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/two-voices/issues) or send a pull request.

The code, the ROMs and the song files are open source under the MIT licence. The documents, this manual among them, are under CC BY-NC-SA 4.0. Every tune and every word is in the public domain, apart from the studio's own, which are under CC BY 4.0. [Sources](SOURCES.md) says where each song comes from. More of the studio's 2600 work is at [2600.retroverse.studio](https://2600.retroverse.studio/), and the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/) says how the studio works with generative AI models.

Atari and Atari 2600 are trademarks of their owner. This is a fan project, not made or endorsed by them.
