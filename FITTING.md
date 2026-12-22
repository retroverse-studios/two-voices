# Fitting songs into a 2600

The Atari 2600 came out in 1977 and was built to play games, not songs. Its sound chip has two voices, there are 128 bytes of memory, and each Two Voices cartridge holds 32K. This handout covers what that means for a singalong cartridge: which notes the console can play, how a song is moved to fit them, how the words get onto the screen, what fills the cartridge, and where the songs come from.

The facts about the console come from the 2600 scene's public documentation, starting with the *Stella Programmer's Guide*. The people who worked these things out over the years are the experts here. This handout only says how one series of cartridges uses what they found.

![SING on the Christmas cartridge: the tree, then two lines of words with the ball above the syllable being sung](site/img/fitting/sing.png)

## Two voices

The 2600's sound chip has two channels, and each one plays one note at a time. That is where the series gets its name. On every cartridge, one channel plays the tune and the other plays a bass line under it. Two notes at once is not enough for chords, so the bass plays each chord's root and then its fifth, the oom-pah of an old-time band.

A round such as Row, Row, Row Your Boat or Frère Jacques drops the bass. The second channel sings the tune again an octave lower, a few bars behind the first.

Each channel can also choose a kind of sound. Only a few kinds give a clean musical note. The tune uses two square waves that sound alike, and the bass uses a buzzier pulse that reaches lower.

## The notes it can play

A piano has twelve notes in every octave, each the same step apart. The 2600 makes a note by counting: it takes a fast clock and divides it by a whole number from 1 to 32. Each choice of number gives one pitch, and those pitches do not land on the piano's notes. They bunch together at the bottom and spread far apart at the top.

The chart below takes every piano key from C3 to C7 and finds the nearest note the 2600's tune voice can play. A cent is a hundredth of a step on the piano. Under about 25 cents most ears hear the note as in tune. From 25 to 50 it sounds sour, and past 50 it sounds like a wrong note.

![Bar chart: for each piano key from C3 to C7, how many cents the nearest 2600 note is sharp or flat. Most keys from E3 to C6 are within 25 cents. Below E3 there is no note at all, and above C6 more and more keys are a wrong note](site/img/fitting/piano-vs-tia.png)

So a song can't be played in just any key. On these cartridges, a program called the song compiler tries every way of fitting each song:

- it shifts the song up or down, up to an octave either way;
- it moves the bass an octave up or down;
- it tunes the whole song a little sharp or flat, up to half a step, because what matters to a listener is that the notes agree with each other, not with a piano.

It keeps the fit with the smallest errors, and it counts a tune note more than 50 cents out as so bad that it is almost never chosen. A note that far out sounds wrong, however good the rest of the song is.

Across the 93 tunes on the thirteen cartridges, the average tune note is 5 to 22 cents off. No tune note is more than 50 cents off. In 17 tunes even the worst note is within 25 cents. The bass has fewer notes to choose from, and a few of its notes are further out: up to about 70 cents in Shenandoah, Tipperary and We Wish You a Merry Christmas. Each cartridge's build report lists every song's key and its errors.

The 2600 has no way to bend a note into tune, so a few sour notes remain. That is the price of the console's counting.

## How long a note lasts

The 2600 draws 60 pictures a second on an American (NTSC) TV, and the program does its work once per picture. So every note lasts a whole number of sixtieths of a second. A song's speed is chosen so that its shortest note comes out even. Silent Night's quarter note, for instance, is 32 sixtieths, about half a second.

Each note starts loud and fades a little, and the last two sixtieths of every note are silent. Without that gap, two notes of the same pitch in a row would run together into one long note.

On these NTSC cartridges, a PAL console would show a rolling picture and play every note at the wrong pitch.

## The words

The 2600 has no letters built in. Everything on screen, the words included, has to be drawn by the program as it goes, one line of the TV at a time.

The widest picture the console can easily show in one go is 48 dots across. That makes a line of words about 12 letters long, in a narrow font made for the series. Most letters are 3 dots wide, M and W are 5, and I is one.

Each line of words is stored on the cartridge as a small finished picture of 30 bytes. A cartridge with words holds every line of every verse, between 216 lines on Party Songs and 465 on Campfire, so the words take up the most room: up to about 14K, nearly half of a 32K cartridge. The music is small by comparison: every note of both voices of every song on a cartridge takes 1 to 3½K.

The font has capital letters only. The Around the World songs are sung in their own languages, but their accents are dropped: "FUNICULI, FUNICULA".

### Fitting the words to the notes

In SING, the ball lands on each syllable as its note starts, so every syllable needs a note. When a later verse has more syllables than the tune has notes, one note is split in two: Jingle Bells' second verse turns some long notes into a shorter one and a quick one. When a verse has fewer, a syllable is held over two notes. The song files mark every one of these choices. Another singer might fit a verse differently.

A word too long for a line is split at a syllable and carries on below, as in a printed hymn book. Small slips happen: The British Grenadiers' "Hercules" once showed on screen as "HERCU LES", because the word crossed a bar line, and had to be fixed.

## What fills a cartridge

Each cartridge is 32K, eight blocks of 4K, and the console can only see one 4K block at a time. The program switches between them as it goes. That is the usual way to make a 2600 cartridge bigger than 4K, and it needs no extra chips.

| What | Roughly how much |
| --- | --- |
| The words | 6 to 14K (Popular Classics has no words; its note signs take 2K) |
| The pictures: scenes, patterns, sprites and their code | 7 to 9K |
| The screens and the program | about 6K |
| The music | 1 to 3½K |
| Left over | 1 to 12K, depending on the volume |

When a cartridge runs out of room, the words go first. Santa Lucia lost three of its six verses and Funiculì, Funiculà one. Otherwise every traditional verse is on the cartridge.

The console has 128 bytes of working memory. Everything the cartridge must remember while a song plays fits in there: where each voice is in its tune, the ball, the score, the settings. That is why some things that look easy are left out: the start screens have no picture strip because there is no memory left for it.

## Where the songs come from

Every tune and every word on the cartridges is free to use: in the public domain, or the studio's own songs under CC BY 4.0. A song goes on only if both its tune and its words are free.

- **Old prints.** Each tune is taken from an old printed source, not a modern arrangement or a recording, which can carry a copyright of its own. Good King Wenceslas comes from *Piae Cantiones* (1582), Jingle Bells from Pierpont's 1857 sheet music, and Sakura Sakura from a Japanese school book of 1888.
- **Countries differ.** A song can be free in one country and not another. Cielito Lindo's writer died in 1957, so it stays protected in the UK and the EU until the end of 2027. Five tunes come from Carl Sandburg's *American Songbag* of 1927, and only their traditional notes and words were taken, not his own settings.
- **Songs left out.** Some songs everyone knows turned out not to be free: Katyusha (1938), Tumbalalaika (1940), the familiar Mo Li Hua (1942). Others were free but left out for their words, such as songs from minstrel shows.
- **Hymns on their own.** Hymns and spirituals have a cartridge of their own, so no other cartridge carries religious songs.

[Sources](SOURCES.md) names the source of every song and every song left out, with the reason. Each cartridge's songbook prints every verse with its source.

## What is still rough

- A few notes sit between 25 and 50 cents off, and some bass notes more.
- Tunes were transcribed from old prints and may not match the way you learned a song.
- The 12-letter lines were judged from emulator pictures. A real TV is blurrier.
- The Around the World songs have lost their accents, and their words still need checking by people who speak the languages.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/two-voices/issues) or send a pull request.

## About this handout

Two Voices is made by RetroVerse Studios with the help of generative AI models, under the direction of Michael Borck. [How AI was used](AI-USE.md) gives the full account, and [the manual](MANUAL.md) says how to play. More of the studio's 2600 work is at [2600.retroverse.studio](https://2600.retroverse.studio/). This handout is under CC BY-NC-SA 4.0.
