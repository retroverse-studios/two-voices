# Sources

Where the songs come from, what was looked at before building, and how Two Voices is made. Kept up to date as volumes are added.

## How Two Voices is made

- **Clean room.** The music engine, the song compiler, the text display, the pictures' code and every screen were written for this project. No code from other 2600 cartridges was copied or adapted. What is known about the console's sound and display comes from the scene's public documentation, starting with the Stella Programmer's Guide; [AI-USE.md](AI-USE.md) names it and the tools.
- **Open source.** The code, the ROMs and the song files are under the MIT licence ([LICENSE](LICENSE)). The documents are under CC BY-NC-SA 4.0 ([LICENSE-DOCS](LICENSE-DOCS)).
- **Free music only.** Every tune and every word is in the public domain, or under a licence that allows any use (CC0 or CC BY), as the studio's own songs are. The tune is taken from an old printed source or a plain transcription of one, not from a recent arrangement or recording, which can carry its own copyright. Each song's `source:` line in `songs/<volume>.txt` says where it came from.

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

Deck the Den's words are the studio's own, written with generative AI models under Michael Borck's direction. They are under the Creative Commons Attribution licence (CC BY 4.0): anyone may use them for anything, with credit.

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

| Song | Tune | Words |
| --- | --- | --- |
| Happy Birthday to You | Mildred J. Hill (died 1916) and Patty Smith Hill (died 1946), "Good-Morning to All", *Song Stories for the Kindergarten*, 1893 | First printed in 1901, in Edith Goodyear Alger's poem "Roy's Birthday" (*A Primer of Work and Play*; Alger died 1952); printed with the tune by 1911 |
| For He's a Jolly Good Fellow | "Malbrough s'en va-t-en guerre", an anonymous French air of the 18th century, known in London as "Malbrook" by 1826 | Anonymous, sung by 1846 (*The Times*, 14 April 1846); "which nobody can deny" in Dickens's *Household Words*, 1857 |
| Auld Lang Syne | As first printed in George Thomson's *Select Scottish Airs*, vol. 2, 1799 | Robert Burns (died 1796), *The Scots Musical Museum*, vol. 5, 1796: all five verses and the chorus |
| Pop Goes the Weasel | The dance published by Jullien & Co., London, 1852, and in Philadelphia, 1853 | Anonymous street verses of the 1850s: the three London verses as given by Iona and Peter Opie; "a penny for a spool of thread" and "all around the cobbler's bench" from the Boston printing of 1858 and the form sung by 1873 |
| Here We Go Round the Mulberry Bush | The 18th-century "Nancy Dawson" air, printed with the rhyme in Walter Crane's *The Baby's Opera*, 1877 | J. O. Halliwell, *Popular Rhymes and Nursery Tales*, 1849, with his five action verses; "on a cold and frosty morning" as in Alice B. Gomme, *The Traditional Games of England, Scotland and Ireland*, 1894 |
| When the Saints Go Marching In | Traditional African-American spiritual, as on its first recording, Paramount Jubilee Singers, 1923 | The 1923 refrain; four verses from R. E. Winsett, *Soul Inspiring Songs*, 1929 (Winsett died 1952) |

Happy Birthday to You: see below, under Songs left out, for why it is now free to use. In Australia it is clear too: every possible author died before 1955. Who wrote the birthday words is not settled ([Wikipedia](https://en.wikipedia.org/wiki/Happy_Birthday_to_You)), but every candidate died long enough ago.

When the Saints Go Marching In: the 1923 recording and Winsett's 1929 book are the earliest sources found ([Hymnology Archive](https://hymnology.hymnsam.co.uk/w/when-the-saints-go-marching-in), [Winsett 1929 on archive.org](https://archive.org/details/soulinspiringson09wins)). Winsett marked the song as his arrangement; he died in 1952, so his book is in the public domain in the US (published before 1931), the UK, the EU and Australia. Not used: Luther G. Presley's stanzas of 1937 ("I'm just a weary pilgrim"), still in copyright outside the US, and later added lines with no early source ("when the drums begin to bang", "when the stars fall from the sky").

The tunes were transcribed for this cartridge, by note, from the plain melody scores on each song's Wikipedia page (the German page for When the Saints), which follow the sources above. For He's a Jolly Good Fellow's middle part ("And so say all of us, and so say all of us") follows the "ne sait quand reviendra" lines of Malbrough's tune on [its Wikipedia page](https://en.wikipedia.org/wiki/Malbrough_s%27en_va-t-en_guerre).

Other sources used for the words: [Auld Lang Syne](https://en.wikipedia.org/wiki/Auld_Lang_Syne), [Pop Goes the Weasel](https://en.wikipedia.org/wiki/Pop_Goes_the_Weasel) and the [Library of Congress](https://blogs.loc.gov/music/2016/07/sheet-music-spotlight-pop-goes-the-weasel/), [Here We Go Round the Mulberry Bush](https://en.wikipedia.org/wiki/Here_We_Go_Round_the_Mulberry_Bush), Newell's *Games and Songs of American Children*, 1883 ([Project Gutenberg](https://www.gutenberg.org/ebooks/45762)) and Gomme, 1894 ([Project Gutenberg](https://www.gutenberg.org/ebooks/41727)).

### Nursery Rhymes

| Song | Tune | Words |
| --- | --- | --- |
| Twinkle, Twinkle, Little Star | The French air "Ah! vous dirai-je, maman", printed in 1761; sung to these words by 1838 | Jane Taylor (died 1824), "The Star", *Rhymes for the Nursery*, 1806: all five verses |
| Mary Had a Little Lamb | The tune now sung, also known as "Merrily We Roll Along": the chorus of "Good Night, Ladies", E. P. Christy (died 1862), 1847 | Sarah Josepha Hale (died 1879), "Mary's Lamb", *Poems for Our Children*, 1830: all three stanzas |
| Row, Row, Row Your Boat | *The Franklin Square Song Collection*, 1881, with the name of Eliphalet Oram Lyte (died 1913) | Printed in 1852 |
| Hickory Dickory Dock | J. W. Elliott (died 1915), *National Nursery Rhymes and Nursery Songs*, 1870 | *Tommy Thumb's Pretty Song Book*, 1744; "the mouse ran down" from *Mother Goose's Melody*, about 1765 |
| Frere Jacques | French, in a manuscript of about 1780, printed in 1811; words and tune printed together in Paris, 1869 | French: traditional. English ("Are you sleeping, Brother John?"): as printed in Homer Rodeheaver's *Sociability Songs*, 1928 (Rodeheaver died 1955) |
| Old MacDonald Had a Farm | Traditional; first known from the Sam Patterson Trio's recording, 1925 | The animals and their sounds from "Ohio" ("Old Macdougal had a farm"), F. T. Nettleingham, *Tommy's Tunes*, 1917; "Old MacDonald" and "E-I-E-I-O" as on the 1925 recording |
| London Bridge Is Falling Down | A. H. Rosewig, *Illustrated National Nursery Songs and Games*, Philadelphia, 1879 | The first verse as most often sung (Iona and Peter Opie, *The Singing Game*); the building verses as printed by J. O. Halliwell (wood and clay, iron and steel, silver and gold, stone so strong) and by Alice B. Gomme, 1894 (bricks and mortar) |
| Humpty Dumpty | J. W. Elliott (died 1915), *National Nursery Rhymes and Nursery Songs*, 1870 | Samuel Arnold, *Juvenile Amusements*, 1797, in the form sung since the 19th century |
| Baa, Baa, Black Sheep | The "Ah! vous dirai-je, maman" air, as printed with these words by A. H. Rosewig, 1879 | *Tommy Thumb's Pretty Song Book*, 1744, in the form sung since the 19th century |

Old MacDonald Had a Farm: the tune now sung is first known from a commercial recording of 1925 (Edison 51644), sung as a traditional song, and no one has claimed it. As an anonymous work published in 1925 it is in the public domain in the US (published before 1930) and, 70 years after it was made public, in the UK, the EU and Australia.

Frere Jacques: the English words are first found in Rodeheaver's book of 1928. Whoever wrote them, they are in the public domain in the US (published before 1930). In the UK, the EU and Australia they are free if Rodeheaver wrote them (he died in 1955, so his term ended at the end of 2025) or if the writer is unknown.

The tunes were transcribed for this cartridge, by note, from the plain melody scores on each song's Wikipedia page, and from the usual tune where the page has none (Mary Had a Little Lamb, Old MacDonald, Frere Jacques). Sources used for the words: Wikipedia's page for each song; Gomme, 1894 ([Project Gutenberg](https://www.gutenberg.org/ebooks/41727)); Newell, 1883 ([Project Gutenberg](https://www.gutenberg.org/ebooks/45762)); Nettleingham's *Tommy's Tunes*, 1917 ([Google Books](https://books.google.com/books?id=spNQAAAAYAAJ)); Elliott's book ([Internet Archive](https://archive.org/details/mothergoosesnurs00elli)).

### Marching

| Song | Tune | Words |
| --- | --- | --- |
| When Johnny Comes Marching Home | "Louis Lambert" (Patrick S. Gilmore, died 1892), Boston, 1863 | Gilmore: all four verses, as printed in the War Department's *Army Song Book*, 1918 |
| The Grand Old Duke of York | "A-Hunting We Will Go", an old English tune, as printed in Hollis Dann's *First Year Music*, 1914 | Anonymous; first printed in this form in Arthur Rackham's *Mother Goose*, 1913. The whole rhyme |
| The British Grenadiers | Anonymous; printed by Playford, 1728 | Anonymous, 18th century: the first verse and the siege verse ("And when the siege is over"), from Stanford's *National Song Book*, 1906, and William Chappell's *Popular Music of the Olden Time*, 1859 |
| Yankee Doodle | Anonymous; known by about 1756 | "Yankee Doodle came to town, riding on a pony", given by O. G. Sonneck in 1909 as "the only words current"; six verses of the "Father and I went down to camp" ballad and its chorus, as printed in *Heart Songs*, 1909 |
| It's a Long Way to Tipperary | Jack Judge (died 1938) and Harry Williams (died 1924), B. Feldman, London, 1912 | The same writers: all three verses and the chorus |
| Over There | George M. Cohan (died 1942), Leo Feist, New York, 1917 | Cohan: the first verse and the chorus |
| Pack Up Your Troubles | Felix Powell (died 1942), Chappell, London, 1915. A play-along piece: the refrain, twice | None (see Songs left out) |
| The Stars and Stripes Forever | John Philip Sousa (died 1932), John Church Company, 1897. A play-along piece: the trio | None |
| Colonel Bogey | Kenneth J. Alford (F. J. Ricketts, died 1945), composed 1914, Hawkes & Son, London, 1916. A play-along piece: the first strain | None |

The tunes were transcribed for this cartridge, note by note, from scans of old prints on the Internet Archive:

- *Heart Songs Dear to the American People* (Chapple, Boston, 1909): When Johnny Comes Marching Home, p. 484 ([scan](https://archive.org/details/heartsongsdearto00chap)); Yankee Doodle, pp. 382-383 ([scan](https://archive.org/details/heartsongsdeart00chapgoog)).
- *Army Song Book* (War Department, Washington, 1918): When Johnny Comes Marching Home, pp. 40-41; the chorus of Over There, p. 39; the trio of The Stars and Stripes Forever, p. 42; the refrain of Pack Up Your Troubles, p. 43 ([scan](https://archive.org/details/armysongbook00statgoog)).
- Hollis Dann, *First Year Music* (American Book Company, 1914): "A-Hunting We Will Go", p. 88 ([scan](https://archive.org/details/firstyearmusicro00dann)).
- C. V. Stanford, *The National Song Book* (Boosey, 1906): The British Grenadiers, p. 11 ([scan](https://archive.org/details/nationalsongbook00stan)).
- "It's a Long Way to Tipperary", B. Feldman, 1912, song sheet with the tune in tonic sol-fa ([scan](https://archive.org/details/itslonglongwayto00judg)).
- "Over There", Leo Feist, 1917, sheet music: the verse ([scan](https://archive.org/details/overthere00coha)).
- "Colonel Bogey", Hawkes & Son, 1916, piano solo: the top line of the right hand ([scan](https://archive.org/details/SM002654)).
- Pack Up Your Troubles was checked against the 1915 Chappell sheet ([scan](https://archive.org/details/b10147688)).

Words were checked against the same prints, and against Chappell's *Popular Music of the Olden Time* (1859) for the Grenadiers' siege verse ([scan](https://archive.org/details/popularmusicofol00chap)) and O. G. Sonneck's *Report on "The Star-Spangled Banner", "Hail Columbia", "America", "Yankee Doodle"* (Library of Congress, 1909) for Yankee Doodle ([scan](https://archive.org/details/cu31924029540550)).

All nine are free everywhere: every writer named here died before 1955, and every piece was published before 1930. The prints used are old editions, not modern arrangements.

The last three are play-along pieces: tunes with no words, for PLAY and LISTEN. SING shows a row of note signs, one for each note, with the ball hopping along.

### Music Hall

| Song | Tune | Words |
| --- | --- | --- |
| Daisy Bell | Harry Dacre (died 1922), T. B. Harms & Co., New York, 1892 | Dacre: all three verses, each with the chorus |
| Oh! I Do Like to Be Beside the Seaside | John H. Glover-Kind (died 1918), B. Feldman, London, 1907 | Glover-Kind: verses 1 and 3, each with the chorus (verse 2 is left out) |
| In the Good Old Summer Time | George Evans (died 1915), Howley, Haviland & Dresser, New York, 1902 | Ren Shields (died 1913): both verses, each with the chorus |
| Waiting at the Church | Henry E. Pether (died 1932), Francis, Day & Hunter, London, 1906 (US copyright 1905) | Fred W. Leigh (died 1924): verses 1 and 3, each with the chorus (verse 2 is left out) |

The tunes were transcribed for this cartridge, note by note, from scans of the first editions or of editions printed within a few years of them:

- "Daisy Bell", T. B. Harms & Co., New York, 1892, pages 3 to 5 ([scan](https://archive.org/details/daisybell00harr)).
- "Oh! I Do Like to Be Beside the Seaside", Stanley Mullen's sixpenny edition of the Feldman song, Melbourne, about 1910, pages 3 to 7, with the tune also in tonic sol-fa, which was used to check every pitch ([National Library of Australia](https://nla.gov.au/nla.obj-689407430)).
- "In the Good Old Summer Time", Howley, Haviland & Dresser, New York, 1902 ([Levy Sheet Music Collection, Johns Hopkins, box 147 item 102](https://levysheetmusic.mse.jhu.edu/collection/147/102)); the chorus was checked against a second copy of the 1902 printing ([scan](https://archive.org/details/sm_inthegoodoldsummertime)).
- "Waiting at the Church", Allan's Sixpenny Edition, Melbourne, 1906, the music and the words page ([National Library of Australia](https://nla.gov.au/nla.obj-689472037)).

The words are as those prints give them. All four are free everywhere: every writer named here died before 1955, and every song was published before 1930. The prints are old editions, not modern arrangements.

Five of the nine songs planned for Music Hall are not on the cartridge (see Songs left out).

### Around the World

Each song is sung in its own language, in plain capitals: the screen's font has A to Z and no accents, so accents are dropped (TETE, COSI, FUNICULI) and German umlauts are written AE, OE, UE (STAEDTELE, MAEDELE). Sakura is in Hepburn romanisation.

| Song | Tune | Words |
| --- | --- | --- |
| Sur le Pont d'Avignon | French, traditional; Granville Bantock (died 1946), *One Hundred Folksongs of All Nations*, Oliver Ditson, Boston, 1911, no. 20 | French, traditional, from the same print: the refrain and two verses (the drinkers' verse is left out) |
| Funiculì, Funiculà | Luigi Denza (died 1922), 1880; G. Schirmer, New York, 1886 | Giuseppe (Peppino) Turco (died 1903), in Neapolitan: verses 1 and 2 of three, each with the chorus |
| Sakura Sakura | Japanese, Edo period; printed with these words by the Tokyo Music School, 1888; Bantock, 1911, no. 95 | The 1888 verse, sung twice |
| Alouette | French Canadian, traditional; *A Pocket Song Book for McGill College*, Montreal, 1879, p. 9 | From the same print: all six verses (head, beak, nose, back, feet, neck) |
| Molly Malone | Anonymous; *Carmina Collegensia*, Oliver Ditson, Boston, 1876, p. 73 | From the same print: all three verses, each with the chorus |
| Muss i denn | Swabian folk song, 1825, as set by Friedrich Silcher (died 1860); Bantock, 1911, no. 29 | Traditional, and Heinrich Wagner, 1824: the two verses printed under the notes |
| Santa Lucia | Neapolitan barcarolle, published by Teodoro Cottrau (died 1879), 1849; Bantock, 1911, no. 49 | Cottrau, in Italian: verses 1, 2 and 5 of six |
| La Cucaracha | Mexican, traditional; Carl Sandburg, *The American Songbag*, Harcourt, Brace, New York, 1927, pp. 290-291, arranged by Alfred G. Wathall (died 1938) | Anonymous; *El Laud Hispano-Americano*, C. Santos, Los Angeles, 1921, pp. 105-106: the refrain and three verses |
| Loch Lomond | Scottish, traditional; *Heart Songs Dear to the American People*, Chapple, Boston, 1909, pp. 406-407 | From the same print: all three verses, each with the chorus |

The tunes were transcribed for this cartridge, note by note, from scans of these prints on the Internet Archive:

- Bantock, *One Hundred Folksongs of All Nations*, 1911 ([scan](https://archive.org/details/onehundredfolkso00bant)): Sur le Pont d'Avignon (pp. 32-33), Muss i denn (pp. 48-49), Santa Lucia (pp. 84-85, checked against two Library of Congress prints of 1871 and 1872), Sakura (p. 166). Only the original-language words were used, not Bantock's English.
- "Funiculi-Funicula", G. Schirmer, New York, 1886, Library of Congress copy ([scan](https://archive.org/details/loc-american-sheet-mus-2024748124-funicul-funicul)). It prints an Italian translation; Turco's Neapolitan words were fitted to its notes.
- *A Pocket Song Book for the use of the students and graduates of McGill College*, Montreal, 1879 ([scan](https://archive.org/details/McGillLibrary-rbsc_pocket-song-book_M1970P631879-17888)). Its Alouette is not cumulative: each verse names one part.
- *Carmina Collegensia*, edited by Henry Randall Waite, Ditson, 1876 ([scan](https://archive.org/details/carminacollegens00wait)). The pitches were checked against *The Scottish Students' Song Book*; nothing was taken from that book.
- *The American Songbag*, 1927 ([scan](https://archive.org/details/americansongbag00carl)): the tune only. It is the oldest print of the La Cucaracha tune that was found. Its own words (marijuana, Villa and Carranza) are not used. Sandburg (died 1967) compiled the book; the tune is traditional and its arranger died in 1938. The book is free in the US (published 1927) and its music is free in the UK, the EU and Australia.
- *El Laud Hispano-Americano*, 1921 ([scan](https://archive.org/details/ellaudhispanoame00sant)): the La Cucaracha words, a words-only print.
- *Heart Songs*, 1909 ([scan](https://archive.org/details/heartsongsdearto00chap)): Loch Lomond.

Kalinka and Arirang were planned but are not on the cartridge: no print of either tune old enough to be free could be found (see Songs left out). Muss i denn and Loch Lomond, from the planned reserves, took their places.

### Campfire and Folk

| Song | Tune | Words |
| --- | --- | --- |
| Oh My Darling, Clementine | Credited to Percy Montrose, Oliver Ditson, Boston, 1884; H. R. Waite, *College Songs*, Ditson, about 1887, pp. 16-17, which prints Ditson's 1884 setting | From the same print: verses 1 to 4 of seven, each with the chorus. Spellings as printed ("canon" for canyon, "drefful") |
| Home on the Range | Daniel E. Kelley (died 1905); John A. Lomax, *Cowboy Songs and Other Frontier Ballads*, Sturgis & Walton, New York, 1910, pp. 41-43, the voice line only | Brewster M. Higley (died 1911); Lomax, pp. 39-40: verses 1, 2, 4 and 5 of seven, each with the refrain |
| Low Bridge, Everybody Down | Thomas S. Allen (died 1919), 1912; Carl Sandburg, *The American Songbag*, Harcourt, Brace, New York, 1927, pp. 171-173, as "The Erie Canal", the voice line only | Allen, in the folk-sung form Sandburg prints: both verses, each with the refrain |
| On Top of Old Smoky | Appalachian, traditional, as sung by Memory Shelton in 1916; Olive Dame Campbell and Cecil J. Sharp, *English Folk Songs from the Southern Appalachians*, Putnam, New York, 1917, no. 64 ("The Wagoner's Lad") | From the same print: verses 1, 2, 6, 7, 8, 11 and 12 of twelve |
| Red River Valley | Traditional; Sandburg, 1927, pp. 130-131, the voice line only | From the same print: verses 1 to 4 of nine, each with the refrain |
| Down in the Valley | Traditional; Sandburg, 1927, p. 148, the voice line only | From the same print: verses 1 to 5 of nine |
| This Old Man | Traditional; S. Baring-Gould and Cecil J. Sharp, *English Folk-Songs for Schools*, Curwen, London, 1906, no. 46 | From the same print: all ten verses |
| She'll Be Coming Round the Mountain | Traditional; Sandburg, 1927, pp. 372-373, the voice line only | From the same print: all three verses |

The tunes were transcribed for this cartridge, note by note, from scans of these prints on the Internet Archive:

- Waite, *College Songs*, about 1887 ([scan](https://archive.org/details/collegesongscoll00wait)): Clementine. The song was copyrighted by Ditson in 1884 under the name Percy Montrose. Nothing is known of him, and the name may be a pen name. The song was published 142 years ago, and it is free in the US. In the UK, the EU and Australia a work whose author cannot be identified is free 70 years after publication.
- Lomax, *Cowboy Songs*, 1910 ([scan](https://archive.org/details/cowboysongsother00lomauoft)): Home on the Range. Lomax (died 1948) prints it without names; Higley and Kelley are named by later research. The arrangements by Oscar Fox and David Guion are not used.
- Campbell and Sharp, 1917 ([scan](https://archive.org/details/englishfolksongs00camp)): On Top of Old Smoky. Campbell died in 1954 and Sharp in 1924. It is not the 1951 text or tune.
- Baring-Gould and Sharp, 1906 ([scan](https://archive.org/details/englishfolksongs00bari)): This Old Man ("seven ... up in Devon").
- *The American Songbag*, 1927 ([scan](https://archive.org/details/in.ernet.dli.2015.215057)): Low Bridge, Red River Valley, Down in the Valley and She'll Be Coming Round the Mountain. Only the traditional voice lines and words were used, not the piano settings. As with La Cucaracha (Around the World), the book is free in the US (published 1927), and the tunes and words taken from it are traditional, or Allen's (died 1919). For Low Bridge, the 1913 sheet music could not be found; Sandburg's folk form was used. For She'll Be Coming Round the Mountain, the spiritual "When the Chariot Comes" (William E. Barton, *Old Plantation Hymns*, 1899) was checked; its tune is a different one, so Sandburg's notes were used.

The Fox was transcribed too (Baring-Gould and Sharp, 1906, no. 31, the English tune) but is not on the cartridge: its seven verses needed more than 4,000 bytes, and there was no room.

### Hymns and Spirituals

The religious songs have a cartridge of their own, so that no other cartridge carries them and people choose whether to download it.

| Song | Tune | Words |
| --- | --- | --- |
| Amazing Grace | "New Britain", anonymous American, first printed in *Columbian Harmony*, 1829; E. O. Excell (died 1921), *Coronation Hymns*, Chicago, 1910, no. 282, "arr. by E. O. Excell", the soprano line | John Newton (died 1807), *Olney Hymns*, 1779, verses 1 to 3, and the anonymous "When we've been there ten thousand years" (printed in *Uncle Tom's Cabin*, 1852), as Excell prints them |
| All Things Bright and Beautiful | William Henry Monk (died 1889); *Hymns Ancient and Modern*, William Clowes and Sons, London, 1889, hymn 573, the soprano line. Not Martin Shaw's "Royal Oak" | Cecil Frances Alexander (died 1895), *Hymns for Little Children*, 1848: the refrain and five of the print's six verses |
| Michael, Row the Boat Ashore | Spiritual made by enslaved African Americans on the Port Royal Islands, South Carolina; William Francis Allen, Charles Pickard Ware and Lucy McKim Garrison, *Slave Songs of the United States*, A. Simpson, New York, 1867, no. 31, collected by Ware | From the same print: seven of its 22 verses |
| Swing Low, Sweet Chariot | Spiritual made by enslaved African Americans, credited to Wallace Willis, enslaved in the Choctaw Nation; as sung by the Jubilee Singers of Fisk University, in Theodore F. Seward (died 1902), *Jubilee Songs: Complete*, Biglow & Main, New York, 1872, p. 29, the top line | From the same print: all four verses |
| Abide with Me | "Eventide", William Henry Monk, 1861; *Hymns Ancient and Modern*, 1889, hymn 27, the soprano line | Henry Francis Lyte (died 1847): four of the five verses the print gives (Lyte's 1, 2, 6 and 8) |
| Go Tell It on the Mountain | Christmas spiritual made by enslaved African Americans; *Religious Folk Songs of the Negro as Sung on the Plantations*, new edition, Hampton Institute Press, Hampton, Va., 1909, p. 174, the voice line | From the same print: both verses ("When I was a seeker", "He made me a watchman") and the chorus |
| Down by the Riverside | Spiritual made by enslaved African Americans; Homer A. Rodeheaver (died 1955), *Rodeheaver's Plantation Melodies*, Rodeheaver Company, Chicago, 1918, p. 6, the earliest known print, the top line | From the same print: verses 1 to 4 of eight, each with the chorus |
| The Battle Hymn of the Republic | "John Brown's Body" ("Say, Brothers, Will You Meet Us"), attributed to William Steffe (died 1890); Joe Mitchell Chapple (died 1950), ed., *Heart Songs Dear to the American People*, Boston, 1909, p. 312, the top line | Julia Ward Howe (died 1910), *The Atlantic Monthly*, February 1862: stanzas 1, 2, 4 and 5 of five, each with the chorus |

**The spirituals.** Michael, Row the Boat Ashore, Swing Low, Sweet Chariot, Go Tell It on the Mountain and Down by the Riverside were made by enslaved African Americans, whose names were, with few exceptions, not written down. The cartridge takes each from the collection that first printed it with its tune, or the oldest one found:

- *Slave Songs of the United States* (1867), the first book of spirituals with their tunes, gathered during the Civil War by William Francis Allen, Charles Pickard Ware and Lucy McKim Garrison ([scan](https://archive.org/details/slavesongsofunit00alle)). Ware heard Michael, Row the Boat Ashore sung by the oarsmen of the Port Royal Islands, where it kept time with their strokes.
- *Jubilee Songs: Complete* (1872), the songs of the Fisk Jubilee Singers, the students of Fisk University in Nashville, most of them born into slavery, whose concert tours brought the spirituals to audiences in the North and in Europe ([scan](https://archive.org/details/jubileesongscomp00sewa)). The *Encyclopedia of Oklahoma History and Culture* records that Swing Low, Sweet Chariot was one of the songs of Wallace Willis, who was enslaved in the Choctaw Nation, and that the singers learned it in 1871 from Alexander Reid, who had heard Willis sing ([entry](https://www.okhistory.org/publications/enc/entry.php?entry=WI018)).
- *Religious Folk Songs of the Negro as Sung on the Plantations* (1909), the songbook of the Hampton Institute in Virginia, a school founded for freed people ([scan](https://archive.org/details/religiousfolkson00hamp)): Go Tell It on the Mountain. The song's first known printing, the first verse and refrain only, was in Hampton's journal *The Southern Workman* in December 1906 ([Hymnology Archive](https://www.hymnologyarchive.com/go-tell-it-on-the-mountain)).
- *Rodeheaver's Plantation Melodies* (1918), the earliest known print of Down by the Riverside ([scan](https://archive.org/details/rodeheavers-plantation-melodies-1918)).

The old prints write the spirituals' words in a spelling meant to show how the singers spoke ("de", "gwine", "mudder"). The spelling is the editors', not the singers'. The cartridge sings every word as printed, in standard spelling. Only the tune is taken from each print, never its piano or choir parts.

**The hymns.** Amazing Grace was read from E. O. Excell's *Coronation Hymns* (1910), whose form of the tune is the one sung today ([scan](https://archive.org/details/coronationhymns0000eoex_f0r6)). All Things Bright and Beautiful and Abide with Me were read from the 1889 *Hymns Ancient and Modern* ([scan](https://archive.org/details/hmode00chur)); its music editor W. H. Monk wrote both tunes, and its supplement editor Charles Steggall died in 1905. The tune of All Things Bright and Beautiful usually sung in Britain is Martin Shaw's "Royal Oak" of 1915; Shaw died in 1958, so it is in copyright in the UK, the EU and Australia until the end of 2028, and Monk's older tune is used instead. The Battle Hymn of the Republic was read from *Heart Songs* (1909, [scan](https://archive.org/details/heartsongsdearto00chap)).

**Go Tell It on the Mountain.** The 1909 Hampton print names no arranger and no writer: its title page says only "arranged by the musical directors" of the Institute. It is therefore treated as an anonymous work published in 1909: free in the US, and free in the UK, the EU and Australia, where an anonymous work is free 70 years after publication. Only its voice line, the traditional tune, is used. The verses sung in most hymnals today ("While shepherds kept their watching") are not on the cartridge: they were written by John W. Work II (died 1925) but first printed in 1940, and a US publication of 1940 can be protected until the end of 2035.

### Originals

Six new songs, words and tunes, written for Two Voices by RetroVerse Studios in 2026: the studio's own, written with generative AI models under Michael Borck's direction. They are under the Creative Commons Attribution licence (CC BY 4.0): anyone may use them for anything, with credit to "RetroVerse Studios". Each song's `source:` line says so. The words, with verse and chorus headings, are also in [originals/LYRICS.md](originals/LYRICS.md).

| Song | Kind | Tune and words |
| --- | --- | --- |
| The Odd Sock | Nursery rhyme | RetroVerse Studios, 2026, CC BY 4.0 |
| Rain on the Roof | Round, for two voices | RetroVerse Studios, 2026, CC BY 4.0 |
| Pass It On | Party song, for pass the parcel | RetroVerse Studios, 2026, CC BY 4.0 |
| Toast It Slow | Campfire song | RetroVerse Studios, 2026, CC BY 4.0 |
| Sleepy House | Lullaby | RetroVerse Studios, 2026, CC BY 4.0 |
| The Tidy-Up March | March | RetroVerse Studios, 2026, CC BY 4.0 |

The tunes are meant to borrow from no existing song. Each was compared, phrase by phrase, with well-known tunes of its kind, and phrases that came close were rewritten: The Odd Sock's third line began like Ode to Joy, Rain on the Roof's first bar climbed like the bugle call Reveille, and Pass It On's third line ran down the scale as Joy to the World begins. Sleepy House was compared with Away in a Manger and Brahms' Lullaby, The Tidy-Up March with Yankee Doodle and The British Grenadiers, Pass It On with Happy Birthday and Pop Goes the Weasel, and Toast It Slow with Clementine and Home on the Range. A likeness to a song not on those lists may have been missed; please open an issue if you hear one.

Nothing was left out of this volume.

### Lullabies

| Song | Tune | Words |
| --- | --- | --- |
| Brahms' Lullaby | Johannes Brahms (died 1897), Wiegenlied, Op. 49 No. 4, 1868; Albert E. Wier, ed., *Songs the Whole World Sings*, D. Appleton, New York, 1915, p. 192, "Cradle Song", the voice line | The English singing words ("Lullaby and good night, with roses bedight"), printed by Wier with no translator named: both verses |
| Rock-a-bye, Baby | Effie I. Canning (Effie Crockett, died 1940), 1887; Wier, 1915, p. 182, "used by permission of the Oliver Ditson Company", the top line | From the same print: both verses ("Rock-a-bye, baby" and "Hush-a-bye, baby") |
| All Through the Night | Welsh air "Ar Hyd y Nos", first printed in Edward Jones, *Musical and Poetical Relicks of the Welsh Bards*, 1784; *The Golden Book of Favorite Songs*, Hall & McCreary, Chicago, 1923, p. 41, the top line | Sir Harold Boulton (died 1935), 1884, "attributed to H. Boulton" in the same print: both verses |
| Sweet and Low | Joseph Barnby (died 1896), 1863; *The Golden Book of Favorite Songs*, 1923, p. 42, the soprano line of the part-song | Alfred Tennyson (died 1892), *The Princess*, 1850: both verses. In the middle of each verse the print gives two lines of words, one for the sopranos and one for the lower voices; the sopranos' line is sung |
| Golden Slumbers | Traditional English cradle song, printed as "Lullaby of 17th Century"; Charles H. Levermore, ed., *The Abridged Academy Song-Book*, Ginn, Boston, 1918, No. 13, pp. 134-135, the top line | Thomas Dekker (died 1632), *Patient Grissil*, 1603, as the same print gives them: both verses, with its "lov'd ones" where Dekker wrote "wantons" |
| Sleep, Baby, Sleep | German traditional, "Schlaf, Kindlein, schlaf"; Levermore, 1918, No. 16, p. 137, the top line | The English words usually credited to Elizabeth Prentiss (died 1878); the print names no one. Verses 1 and 2 of three |
| Bye, Baby Bunting | Traditional; Joe Mitchell Chapple, ed., *Heart Songs Dear to the American People*, Boston, 1909, p. 101, "Baby Bunting" | Traditional, from the same print: its one verse ("Bye, O Baby Bunting") |
| Fais dodo | French traditional; J.-B. Weckerlin (died 1910), *Chansons et rondes enfantines*, Garnier Frères, Paris, 1870, p. 4, the voice line | French traditional, from the same book: the three versions it prints (pp. 4-5), as four verses. Sung in French in plain capitals, with no accents |
| Lavender's Blue | Traditional; Walter Crane (died 1915), *The Baby's Opera*, Routledge, London, 1877, p. 17 | Traditional, from the same print: all three verses. Not the 1948 song "Lavender Blue (Dilly Dilly)" |

The tunes were transcribed for this cartridge, note by note, from scans of these prints on the Internet Archive:

- Wier, *Songs the Whole World Sings*, 1915 ([scan](https://archive.org/details/songswholeworlds00wier)): Brahms' Lullaby and Rock-a-bye, Baby. Wier died in 1945. Only the tune and the words were taken, never his piano settings. Effie Crockett published Rock-a-bye, Baby in 1887 as Effie I. Canning; she died in 1940, so the song is free in the UK, the EU and Australia as well as the US. The English words of Brahms' Lullaby are the old singing translation found in many 19th- and early 20th-century songbooks; Wier names no translator, and none was found, so they are treated as an anonymous work published more than 70 years ago. A later printing of *The Golden Book of Favorite Songs* (archive.org goldenbookoffavo0021john, p. 81) has a different English text, "translated by Arthur Westbrook"; it was not used, as his dates were not found.
- *The Golden Book of Favorite Songs*, 1923 ([scan](https://archive.org/details/goldenbookoffavo00beat_0)): All Through the Night and Sweet and Low. A later printing on the Internet Archive ([scan](https://archive.org/details/goldenbookoffavo0021john)) has the same engraving. The tune of All Through the Night is the Welsh air of 1784; Boulton's words are from 1884.
- Levermore, *The Abridged Academy Song-Book*, 1918 ([scan](https://archive.org/details/abridgedacademys00leve)): Golden Slumbers and Sleep, Baby, Sleep. Levermore died in 1927. The book names no composer for either tune. *The Golden Book of Favorite Songs* prints Golden Slumbers too, as "I Will Sing a Lullaby, English Cradle Song", a tone higher and with a second verse rewritten ("Mother here safe watch will keep"); the Academy Song-Book's words are closer to Dekker's.
- Chapple, *Heart Songs*, 1909 ([scan](https://archive.org/details/heartsongsdearto00chap)): Bye, Baby Bunting, the traditional tune, with no composer named.
- Weckerlin, *Chansons et rondes enfantines*, 1870 ([scan](https://archive.org/details/chansonsetrondes00weck)): Fais dodo. Weckerlin prints three versions of the words. The one under the notes is "ma p'tit' soeur Virginie"; the familiar one, with Colas, is printed on the next page as another version, with the name Colin. The cartridge sings the Colin version first, then Virginie, then the third version's two Pierrot verses. Where a version prints its first two lines once, they are sung twice, as the tune repeats them. Verse 1 has a tune of its own: "Qui fait du chocolat" has one syllable more than "Qui fait son tracas", so one note is split.
- Crane, *The Baby's Opera*, 1877 ([scan](https://archive.org/details/babysoperabookof00cran)): Lavender's Blue. Crane prints it in 3/8; on the cartridge each pair of his bars is one bar of 6/8, with the same notes. Alfred Moffat's *Little Songs of Long Ago* (Augener, London, 1912, p. 49, [scan](https://archive.org/details/littlesongsoflon00moff)) has the same tune and the same three verses. Moffat died in 1950; only his arrangement was his, and it was not used.

**Changes from the prints.** Semicolons are commas, as the font has none. Sweet and Low's last note is held one eighth shorter than printed. Sleep, Baby, Sleep's bass plays roots only in two bars, where the usual fifth was 81 cents out on the 2600. The tempos are slower than the prints mark, for a darkened room.

### Australian Bush Songs

| Song | Tune | Words |
| --- | --- | --- |
| Waltzing Matilda | Christina Macpherson's tune (1895) as arranged by Marie Cowan (died 1919), 1903; "Waltzing Matilda", song, "printed and published for the proprietors" by James Inglis & Co., Sydney, the Billy Tea edition (this copy catalogued about 1905), the voice line | A. B. Paterson (died 1941), 1895, as printed in the same edition: all four verses, each with the chorus, whose third line changes with the verse |
| Click Go the Shears | Henry Clay Work (died 1884), "Ring the Bell, Watchman!", 1865; the Melbourne edition, W. H. Glen, Collins Street, the voice line and the chorus air | "The Bare Belled Ewe", signed "C. C.", Eynesbury, 20 November 1891, *Bacchus Marsh Express*, 5 December 1891, p. 7, "Tune: Ring the bell, watchman": eight of its eleven stanzas |
| Botany Bay | The tune sung in the burlesque *Little Jack Sheppard* (Gaiety Theatre, London, 1885; music by Meyer Lutz, died 1903, and others); *Selection of Words and Music from Little Jack Sheppard* [1886?], No. 11 "Botany Bay", pp. 42-45, the voice line | H. P. Stephens (died 1903) and William Yardley (died 1900), from the same print: all five verses, each with the "too-ral, li-oor-al" refrain |
| Bound for South Australia | Traditional capstan shanty; Laura Alexandrine Smith (died 1902), *The Music of the Waters*, Kegan Paul, Trench & Co., London, 1888, pp. 49-50 | Traditional, from the same print: the chorus, then eight of its couplets, each with the answers |

The tunes were transcribed for this cartridge, note by note, from scans of these prints:

- "Waltzing Matilda", Inglis edition ([National Library of Australia, nla.obj-166639875](https://nla.gov.au/nla.obj-166639875)). Cover, the song on pages 1 and 2, and the Billy Tea back cover. The arrangement is credited to Marie Cowan, the words to A. B. Paterson. Its words are the Inglis version ("Once a jolly swagman camped by a billabong"), not Paterson's first manuscript; that is the version people sing. The four-bar piano introduction is not played. A later American arrangement of 1941 is not free everywhere and was not used.
- "Ring the Bell Watchman", W. H. Glen edition ([National Library of Australia, nla.obj-167869246](https://nla.gov.au/nla.obj-167869246)). Its cover says it was sung by T. Rainford of Weston & Hussey's Minstrels. Only Work's tune was taken; his words were not.
- *Bacchus Marsh Express*, 5 December 1891 ([Trove, article 89280995](https://trove.nla.gov.au/newspaper/article/89280995)): the words of Click Go the Shears, the earliest print known. They differ from the words sung today ("Out on the board the old shearer stands"), which are later. The 1891 lines have more syllables than Work's tune, so notes are split or joined to fit them, and each verse has a tune of its own. Each verse is sung to Work's verse tune and the stanza after it to his chorus tune. Where the print gives no stanza for the chorus, the "Click goes his shears" stanza is sung again. So the five verses are: the old shearer and the chorus; the boss and the chorus; the colonial experience and the new chum; the tar boy and "Tar on the back, Jack"; the shearing over and the chorus.
- *Selection of Words and Music from Little Jack Sheppard* ([National Library of Australia, nla.obj-167236403](https://nla.gov.au/nla.obj-167236403)). The song is sung by "Mr David James". Notes in the book say part of the show's music came from Boucicault's *Janet Pride* (1854). Who first wrote the Botany Bay tune is not settled; every candidate died long ago. The two bars marked "Whistle" in each half are left out.
- Smith, *The Music of the Waters*, 1888 ([Internet Archive, cu31924022400059](https://archive.org/details/cu31924022400059)). Some sources give Smith's death as 1932 instead of 1902; the book is free either way. One note in the last chorus line is printed as a hollow G; it is read as a quarter, like the same note in the first chorus.

A. B. Paterson's *Old Bush Songs* (Angus & Robertson, Sydney, 1905, [Project Gutenberg 10493](https://www.gutenberg.org/ebooks/10493)) was read for the bush songs that were left out (see "Songs left out, and why").

**Changes from the prints.** Semicolons and colons are commas, as the font has none, and quotation marks are dropped. Waltzing Matilda's "Whose'" (verse 3) is sung as "Who's". Click Go the Shears' "connoiseur" is spelt "connoisseur". Botany Bay keeps the print's spellings ("Old Bailee", "commandier", "cos", "wot", "Dookies"). Where a line of Bound for South Australia is short, a syllable is held.

### Popular Classics

Nine well-known classical tunes with no words, to listen to and play along with. Each is a play-along piece, as Marching's three marches are: SING shows a row of note signs with the ball.

| Song | Tune | Words |
| --- | --- | --- |
| Ode to Joy | Ludwig van Beethoven (died 1827), Symphony No. 9, Op. 125, finale, 1824; Breitkopf & Härtel's arrangement for piano four hands, *Symphonien von L. van Beethoven*, Neue Ausgabe, vol. 2, Leipzig, plate V.A. 42, Secondo p. 240: the theme as the cellos and basses first play it, with its repeat, twice | None |
| Für Elise | Beethoven, Bagatelle in A minor, WoO 59, first published 1867; "Albumblatt für Elise", G. Schirmer, New York, 1880, p. 3: the opening section and the passage after it, with the repeats, A A B A B A | None |
| The Blue Danube | Johann Strauss II (died 1899), Op. 314, 1867; "Blue Danube Waltz", arranged by Carl Hess, M. Gray, San Francisco, 1871, pp. 2-3, the top line: the first waltz, its second strain and the first again | None |
| Can-Can | Jacques Offenbach (died 1880), "Galop infernal", *Orphée aux enfers*, 1858; "Orpheus Galop", arranged by W. S. Milton, J. L. Carncross & Co., Philadelphia, 1870, pp. 2-3, the top line: the tune twice | None |
| Morning | Edvard Grieg (died 1907), "Morgenstimmung", *Peer Gynt* Suite No. 1, Op. 46, 1888, the composer's own piano arrangement; Schirmer's Library vol. 205, G. Schirmer, New York, 1899, p. 3: bars 1 to 8 | None |
| The Entertainer | Scott Joplin (died 1917), John Stark & Son, St. Louis, 1902, the first edition, pp. 2-3, the top line: the introduction and the first strain with its repeat | None |
| Eine kleine Nachtmusik | Wolfgang Amadeus Mozart (died 1791), Serenade in G, K. 525, 1787, first movement; C. F. Peters' arrangement for piano four hands by Otto Singer, Edition Peters no. 8898, Leipzig, Primo p. 3: bars 1 to 10 | None |
| In the Hall of the Mountain King | Grieg, *Peer Gynt* Suite No. 1, 1888, the composer's piano arrangement; Schirmer, 1899, pp. 12-13: bars 1 to 24 | None |
| William Tell Overture | Gioachino Rossini (died 1868), overture to *Guillaume Tell*, 1829, the finale; first-violin part, J. Schott's Edition, 1885, p. 5: the galop's first strain and its repeat | None |

The tunes were transcribed for this cartridge, note by note, from scans of old prints:

- Beethoven's Ninth: Breitkopf & Härtel's four-hand *Symphonien*, vol. 2 ([scan](https://archive.org/details/imslp-no9-op125-beethoven-ludwig-van)).
- Für Elise: G. Schirmer, 1880, Library of Congress ([scan](https://archive.org/details/loc-american-sheet-mus-2023838437-albumblatt-f-r-elise)).
- The Blue Danube: M. Gray, 1871, Library of Congress ([scan](https://archive.org/details/loc-american-sheet-mus-2023816301-blue-danube-waltz-popular-melodies)).
- Can-Can: J. L. Carncross, 1870, Library of Congress ([scan](https://archive.org/details/loc-american-sheet-mus-2023813134-orpheus-galop)).
- Peer Gynt: Schirmer's Library vol. 205, 1899, University of Toronto ([scan](https://archive.org/details/31761045200615)).
- The Entertainer: the 1902 first edition, Library of Congress copy, on Wikimedia Commons ([page 2](https://commons.wikimedia.org/wiki/File:Entertainer_2.jpg), [page 3](https://commons.wikimedia.org/wiki/File:Entertainer_3.jpg)).
- Eine kleine Nachtmusik: Edition Peters no. 8898 ([scan](https://archive.org/details/imslp-kleine-nachtmusik-k525-mozart-wolfgang-amadeus)).
- William Tell: J. Schott's Edition, 1885, Library of Congress ([scan](https://archive.org/details/loc-american-sheet-mus-2023857835-overture-william-tell)).

**How they were chosen.** The tunes most people know by ear, one each from a symphony, a piano piece, a waltz, a galop, a suite, a rag, a serenade and an overture, and two from Peer Gynt. The composers all died long ago, but a modern edition or arrangement can carry its own copyright, so each tune was read from a print published before 1930 and only the tune line was taken. The bass comes from the chords, as on the other volumes. Where the old print is an arrangement (Hess's Blue Danube, Milton's Can-Can, Singer's four-hand Mozart), the arranger's notes were not used: the tune is the composer's, and the arranger's harmony and decoration are left out.

**What was changed to fit.** PLAY needs melody notes at least 4 frames apart, and a tempo that divides every note length.

- Each piece plays at one steady tempo. In the Hall of the Mountain King speeds up all the way through in the print; here it keeps the opening's pace.
- In the Hall of the Mountain King is written two octaves above the print, Ode to Joy one octave above, where the 2600 plays them.
- The Entertainer's introduction falls through three octaves; its last bar is played an octave higher than printed, so that the tune and bass can share one key that sits in tune.
- Für Elise plays B under the second bar of its middle section, where the print's G would be out of tune; the Can-Can's bass keeps to C and G for the same reason.
- The trills and grace notes of Eine kleine Nachtmusik and Für Elise are left out.
- William Tell ends on a held E in place of the next strain's pickup.

## Songs left out, and why

| Song | Why |
| --- | --- |
| The Wellerman | Its words and tune were not found in a source old enough to be sure of; replaced by Spanish Ladies |
| Kookaburra Sits in the Old Gum Tree | Marion Sinclair, 1932; still in copyright, and the copyright has been enforced in court |
| The Wheels on the Bus | Verna Hills, 1939; still in copyright |
| Rudolph the Red-Nosed Reindeer, Frosty the Snowman, White Christmas, Jingle Bell Rock | 20th-century songs, still in copyright |
| Skip to My Lou; Oh Dear, What Can the Matter Be? | Birthday and Party. Both are in the public domain (Skip to My Lou in print by 1911; Oh Dear by 1792), but no plain score of the tune could be fetched to transcribe from in time. Candidates for a later build |
| When the Saints Go Marching In: "when the moon turns into blood" | Birthday and Party. A Winsett verse from the Book of Revelation, left out as not suited to a children's party. The other four Winsett verses are in |
| When the Saints Go Marching In: Luther G. Presley's verses (1937) and later added lines | Presley died in 1974, so his words are still in copyright outside the US; the later lines ("when the drums begin to bang") have no early source |
| Happy Birthday to You: the "how old are you now?" and other added verses | Later additions with no early source |
| Itsy Bitsy Spider | Nursery Rhymes. The words are older, but the tune now sung is first found in print in 1948; who wrote it, and whether it is free everywhere, is not known |
| Hickory Dickory Dock: the verses for two o'clock, three o'clock and so on | Nursery Rhymes. Later additions with no early source |
| London Bridge Is Falling Down: "get a man to watch all night", "perhaps that man might fall asleep" | Nursery Rhymes. From a longer Belfast version (Gomme, 1894) whose story goes on with a dog and a bone; the cartridge ends with Halliwell's "stone so strong" instead. "How shall we build it up again?" is left out to keep the verses in one pattern |
| Old MacDonald Had a Farm: the 1917 verse about an ass | Nursery Rhymes. Left out of a children's cartridge for the word |
| The Hokey Cokey (Hokey Pokey) | A song of the 1940s with several claimed writers; still in copyright |
| If You're Happy and You Know It | First known in the 1950s, with more than one claimed writer; not safe to call free |
| The Lion Sleeps Tonight | From Solomon Linda's "Mbube", 1939; still in copyright |
| Camptown Races, Jimmy Crack Corn, Turkey in the Straw, Dixie, Ten Little Indians | Old enough to be free, but they come from minstrel shows, and their words mock Black people or Native Americans |
| Oh! Susanna | Free, but one of Stephen Foster's verses uses a racial slur. Left out for now; it could come back without that verse |
| Take Me Out to the Ball Game | 1908. Free in the US, but Jack Norworth died in 1959, so it is in copyright in the UK, the EU and Australia until the end of 2029 |
| O Sole Mio | 1898. An Italian court named a third writer, Alfredo Mazzucchi (died 1972), in 2002, which keeps it in copyright in the EU |
| Scotland the Brave: the words | The tune is traditional, but the words are Cliff Hanley's of 1950, still in copyright. The tune could go on a Play-only volume |
| The Ants Go Marching | Marching. No printed source before the 1990 Barney special was found, and that version is credited to Robert D. Singleton. One claim of an 1897 print could not be checked. The tune (When Johnny Comes Marching Home) is free |
| Battle Hymn of the Republic, John Brown's Body | Marching. The words are openly religious ("Glory, hallelujah"), and John Brown's Body is about a dead man "a-mouldering in the grave". The Battle Hymn is on the Hymns and Spirituals cartridge |
| Marching Through Georgia | Marching. Henry Clay Work, 1865. It celebrates Sherman's march and is still resented in the American South |
| Men of Harlech: the words | Marching. Every English text (Oliphant 1862, Baker 1862) is about battle and the dying |
| Hinky Dinky Parlez-vous (Mademoiselle from Armentières) | Marching. The traditional verses are bawdy |
| Pack Up Your Troubles: all its words | Marching. The refrain has "while you've a lucifer to light your fag": a match to light a cigarette, and *fag* is an anti-gay slur in American English today. Michael Borck chose to play it with no words. Verses 2 and 3 also use "Bosche", a wartime slur for Germans |
| Over There: verse 2 | Marching. "Johnny, show the Hun": "the Hun" is a wartime slur for Germans |
| Colonel Bogey: the Second World War words | Marching. Rude. Alford's 1914 tune is played with no words |
| The British Grenadiers: "Those heroes of antiquity", "Whene'er we are commanded", "Then let us fill a bumper" | Marching. Cannon balls to slay foes, hand grenades thrown about the enemies' ears, and a drinking toast. The first verse and the siege verse are sung |
| Yankee Doodle: the other verses of the camp ballad | Marching. The swamping gun and its "deuced little cart", the gun "only a nation louder" and "the deuce was in him" (mild oaths, and the gun), the troopers firing in our faces, "it scared me so, I ran the streets", the graves being dug, Cousin Simon, the stabbing iron, and Uncle Sam's "'lasses cakes" (hard to follow today). Seven verses are sung |
| Anchors Aweigh: the words | Marching. The 1906 lyricist Alfred Miles died in 1972, so the words are still in copyright outside the US |
| There's a Long, Long Trail | Marching. Composer Zo Elliott died in 1964 |
| Bless 'Em All | Marching. Published 1940, with later claimed writers |
| I'm Henery the Eighth, I Am | Music Hall. Fred Murray and R. P. Weston, 1910. No death year for Fred Murray could be found in a source that can be checked (one page gives 1922 with no source), so the song cannot be shown to be free in the UK, the EU and Australia. It can come back if his death year is found |
| Boiled Beef and Carrots | Music Hall. Charles Collins and Fred Murray, 1909. The same reason |
| My Old Man (Said Follow the Van) | Music Hall. Free (Charles Collins died 1923, Fred W. Leigh 1924), but no public-domain print of the 1919 music could be fetched to transcribe from. The copies found online are modern arrangements. A candidate for a later build |
| Let's All Go Down the Strand | Music Hall. Free (Harry Castling died 1933, C. W. Murphy 1913), but no print of the 1909 music could be fetched; only a cover was found |
| Oh! Mr Porter | Music Hall. Free (George Le Brunn died 1905, Thomas Le Brunn 1936), but no print of the 1892 music could be fetched. The one library copy found is digitised wrongly: its pages are another song |
| Oh! I Do Like to Be Beside the Seaside: verse 2 | Music Hall. About drink: Timothy calls for a "wine" at the Wine Lodge "till his nose began to shine" |
| Waiting at the Church: verse 2 | Music Hall. He treats her to port, and "used to squeeze me till I was black and blue" |
| Daisy Bell: the answer verses ("Michael, Michael") | Music Hall. Later parodies, not in the 1892 print |
| Ta-ra-ra Boom-de-ay | Music Hall. First published for George Thatcher's Minstrels' 1891 show *Tuxedo* (a "minstrel farce"). Authorship is tangled. |
| Any Old Iron | Music Hall. 1911. No death years were found for Fred E. Terry or E. A. Sheppard. Its title is also old slang used as an insult. |
| Two Lovely Black Eyes | Music Hall. Charles Coborn (died 1945) to William J. Scanlan's tune (Scanlan died 1898). Free, but the joke is being punched for one's politics. |
| Lily of Laguna | Music Hall. 1898, Leslie Stuart. A "coon song" in fake dialect, sung in blackface. |
| Burlington Bertie from Bow | Music Hall. 1915. William Hargreaves died in 1961, so it is still in copyright outside the US. |
| Knees Up Mother Brown | Music Hall. Published 1938, credited to Bert Lee, Harris Weston and I. Taylor. Not all their death years were found, and the US 1938 date is too late. |
| Has Anybody Here Seen Kelly? | Music Hall. 1908–09. Will Letters' death year was not found. |
| Where Did You Get That Hat? | Music Hall. 1888. Joseph J. Sullivan's and James Rolmaz's death years were not found. |
| I Love a Lassie | Music Hall. 1905. Harry Lauder died in 1950, but co-writer Gerald Grafton's dates were not confirmed. |
| Who Were You With Last Night? | Music Hall. 1912. The writers are free (Mark Sheridan died 1918, Fred Godfrey died 1953), but the song is suggestive. |
| The Man Who Broke the Bank at Monte Carlo | Music Hall. Free (Fred Gilbert died 1903), but it is about a gambler and fraudster. |
| Kalinka | Around the World. Ivan Larionov's song of 1860 is free, but no print of it before the Soviet songbooks could be found; the older songbooks searched (Schindler 1918-19, Wallman 1884, Botsford 1921, Newmarch) do not have it. It can come back if an old print turns up |
| Arirang | Around the World. The tune sung today comes from the 1926 film; no print of it before 1931 was found, and no source names its composer with dates. Hulbert's 1896 "A-ra-rung" in *The Korean Repository* is a different, older tune |
| Sur le Pont d'Avignon: "Les buveurs font comm' ça" | Around the World. The drinkers' verse |
| Funiculì, Funiculà: verse 3 | Around the World. Left out for room on the cartridge; it is a proposal ("Sposamme, oje ne") |
| Santa Lucia: verses 3, 4 and 6 | Around the World. Left out for room on the cartridge |
| Muss i denn: Bantock's third verse | Around the World. Printed as a poem below the music, without the repeated words the tune needs |
| La Cucaracha: the other verses | Around the World. The Songbag's marijuana refrain, its Villa, Carranza and Zapata verses, its verses ranking girls and old women, and "Dona Clara" (a death joke); of *El Laud*'s verses, the insult "Que fea te ves", two whose lines do not fit the tune, one whose meaning is unclear, and one left out for length |
| La Cucaracha: "las dos patitas de atras" and "Dicen que la cucaracha" | Around the World. No print before 1927 was found |
| O Sole Mio | Around the World. Mazzucchi (died 1972) was named a co-writer by an Italian court in 2002 |
| Cielito Lindo | Around the World. Quirino Mendoza y Cortés died in 1957, so it is in copyright in the UK and EU until the end of 2027, and much longer in Mexico |
| Tumbalalaika | Around the World. Written by Abraham Ellstein in 1940 (Ellstein died 1963). Not the old folk song it sounds like |
| Katyusha | Around the World. Matvey Blanter, 1938; Blanter died 1990 |
| Mo Li Hua (the familiar version) | Around the World. He Fang's 1942/1957 version is in copyright. Only Barrow's 1804 or Bantock's 1911 tune is free |
| Korobeiniki | Around the World. The words are a seduction metaphor; the tune was a reserve as a play-along piece, but there was no room |
| O Tannenbaum, Au clair de la lune | Around the World. Reserves, not needed |
| Bella Ciao | Around the World. Origin unclear, first recorded after 1945, and politically charged |
| Guantanamera | Around the World. Joseíto Fernández died 1979 |
| Polly Wolly Doodle | Campfire and Folk. Minstrel song (Virginia Minstrels, 1843). |
| Oh! Susanna | Campfire and Folk. Minstrel song in dialect. Verse 2 has a racial slur, and verse 4 (to be checked against the 1848 print) another. Verses 1 and 3 alone would make a short song, but the minstrel rule applies. |
| I've Been Working on the Railroad | Campfire and Folk. First printed as "Levee Song", Princeton, 1894, in minstrel dialect; "Someone's in the kitchen with Dinah" is from the minstrel stage. |
| Michael, Row the Boat Ashore | Campfire and Folk. Openly religious (a spiritual); now on the Hymns and Spirituals cartridge. |
| Kumbaya | Campfire and Folk. A prayer ("Come by here, my Lord"); not on the Hymns and Spirituals cartridge either (see below). |
| The Ants Go Marching | Campfire and Folk. No source before 1990 found (see Marching). |
| Clementine: the churchyard and father verses | Campfire and Folk. Corpse and suicide jokes. |
| Home on the Range: "The red man was pressed…" | Campfire and Folk. Celebrates removal of Native people. |
| Red River Valley: the "dark maiden's prayer" and "half breed" verses | Campfire and Folk. Religious and racial framing. |
| On Top of Old Smoky: the 1951 Weavers text, and "On Top of Spaghetti" | Campfire and Folk. In copyright (Seeger; Glazer 1963). |
| Down in the Valley: the "Birmingham Jail" verses | Campfire and Folk. From Darby and Tarlton's 1927 song (Tarlton died 1979). |
| Streets of Laredo | Campfire and Folk. Free (printed 1910), but it is a dying cowboy's funeral. |
| Goober Peas | Campfire and Folk. A Confederate soldiers' song. |
| Swing Low, Sweet Chariot | Campfire and Folk. Openly religious; now on the Hymns and Spirituals cartridge. |
| Buffalo Gals, Shoo Fly, Old Dan Tucker | Campfire and Folk. Minstrel songs. |
| The Fox | Campfire and Folk. Free (Baring-Gould and Sharp, 1906) and transcribed, but its seven verses needed more than 4,000 bytes and there was no room |
| Home on the Range, verses 6 and 7; Red River Valley, verses 5 to 8; Down in the Valley, verses 6 to 9; On Top of Old Smoky, verses 5, 9 and 10 | Campfire and Folk. No room |
| On Top of Old Smoky, verses 3 and 4 | Campfire and Folk. The thief and the grave: too dark for a family singalong |
| Michael, Row the Boat Ashore: verses 3 to 5, 7 to 9, 13 and 15 to 21 | Hymns and Spirituals. No room; the seven verses about the boat and the river are kept |
| Michael, Row the Boat Ashore: verse 14 ("I wonder if my maussa deh") | Hymns and Spirituals. It asks after the enslaver; on a singalong screen, without its history, it cannot be understood as it was meant. The separate "Words from Hilton Head" printed with the song are another place's version and are not used either |
| Michael, Row the Boat Ashore: the tune and verses popular since the 1950s | Hymns and Spirituals. They come from later arrangements; the cartridge sings the 1867 tune, which is not the same |
| Swing Low, Sweet Chariot, Michael, Row the Boat Ashore, Go Tell It on the Mountain, Down by the Riverside: the dialect spellings | Hymns and Spirituals. The editors' spellings ("de", "gwine") are written in standard spelling; every word is kept |
| All Things Bright and Beautiful: verse 3 ("The rich man in his castle, the poor man at his gate, God made them, high or lowly, and order'd their estate") | Hymns and Spirituals. It presents a fixed social order as God's will; most hymnals now leave it out |
| All Things Bright and Beautiful: Martin Shaw's tune "Royal Oak" | Hymns and Spirituals. 1915; Shaw died in 1958, so it is in copyright in the UK, the EU and Australia until the end of 2028. W. H. Monk's tune is used |
| Abide with Me: Lyte's verse 7 ("I fear no foe") | Hymns and Spirituals. No room |
| Abide with Me: Lyte's verses 3 to 5 | Hymns and Spirituals. Not in the 1889 print, and seldom sung |
| The Battle Hymn of the Republic: stanza 3 ("I have read a fiery gospel") | Hymns and Spirituals. No room |
| Down by the Riverside: verses 5 to 8 ("Goin' to meet my dear old mother", "father", "the Hebrew children", "my loving Jesus") | Hymns and Spirituals. No room; the print gives them as first lines only, below the music |
| Go Tell It on the Mountain: the verses "While shepherds kept their watching" | Hymns and Spirituals. By John W. Work II (died 1925), but first printed in 1940; a US publication of 1940 can be protected until the end of 2035. The 1909 verses are sung |
| Kumbaya | Hymns and Spirituals. No print of its tune before 1931 was found. The earliest versions are a 1926 field recording by Robert Winslow Gordon and a 1926 manuscript of the words, neither printed; the first print found is Marvin Frey's of 1939 (Frey died 1992). It can come back if an old enough print turns up |
| He's Got the Whole World in His Hands | Hymns and Spirituals. First printed in 1927 in *Spirituals Triumphant, Old and New*, edited and arranged by Edward Boatner, who died in 1981, so the print is in copyright in the UK, the EU and Australia until the end of 2051. No other print before 1931 was found |
| Morning Has Broken | Hymns and Spirituals. Eleanor Farjeon's words of 1931; she died in 1965, so they are in copyright in the UK, the EU and Australia until the end of 2035 |
| Hush, Little Baby | Lullabies. The earliest notations found are Cecil Sharp's, collected in Virginia and North Carolina in 1918 and printed in 1932, edited by Maud Karpeles (died 1976); their tunes differ from the one sung today, which is first known from recordings of the 1940s. No old print of the familiar tune was found |
| Wynken, Blynken and Nod | Lullabies. Eugene Field's poem (1889) is free, but the tune most people know is Lucy Simon's of 1964, still in copyright. The older settings are not the tune people know |
| Sleep, Baby, Sleep: verse 3 ("Our Saviour loves His sheep") | Lullabies. A religious verse; the religious songs have a cartridge of their own (Hymns and Spirituals). Verses 1 and 2 are sung |
| Brahms' Lullaby: Arthur Westbrook's English words | Lullabies. In a later printing of *The Golden Book of Favorite Songs*; his dates were not found. The older anonymous words are sung instead |
| Twinkle, Twinkle, Little Star | Lullabies. Already on Nursery Rhymes |
| The Wild Colonial Boy, Bold Jack Donahoe | Australian Bush Songs. Bushranger ballads that end in a shoot-out and a death. No old print of a tune was found either: the one score found, Joseph M. Crofts' adaptation of about 1920, is by a writer whose death year was not found |
| Moreton Bay | Australian Bush Songs. A convict's lament about floggings that ends by rejoicing in the commandant's killing, and its words for Aboriginal people are of their time. Its tune, "Youghal Harbour", was not looked for |
| The Dying Stockman | Australian Bush Songs. About a death, as Streets of Laredo was left off Campfire |
| Sam Holt | Australian Bush Songs. Its first verse mocks an Aboriginal woman in racist terms |
| The Drover's Dream, Brisbane Ladies, Flash Jack from Gundagai | Australian Bush Songs. Their tunes, and for Brisbane Ladies the words too, were first collected in the 1950s or later. No old print was found. Brisbane Ladies is not in *Old Bush Songs*, 1905 |
| The Old Bark Hut | Australian Bush Songs. The words are in *Old Bush Songs*, 1905; the only tune found is Louis Lavater's setting of 1938, new music whose status was not checked |
| Jimmy Sago, Jackaroo | Australian Bush Songs. The words (*Old Bush Songs*, 1905) are fine, to the air "The Wearing of the Green". The only old print of that air found was in four-part close harmony (*The Scottish Students' Song Book*, 1897, p. 70), and the tune could not be read from it reliably. Could come back with a clearer print |
| The Stockman ("A bright sun and a loosened rein") | Australian Bush Songs. Words in *Old Bush Songs*, 1905, to the air "A Wet Sheet and a Flowing Sea". The air is in *The Scottish Students' Song Book* (as "The Pipe") but was not transcribed in time. Could come back |
| The Maranoa Drovers | Australian Bush Songs. Set to "Little Sally Waters", but which tune of that name was meant is not clear |
| Another Fall of Rain | Australian Bush Songs. Set to Will S. Hays's "The Little Old Log Cabin in the Lane" (1871), a minstrel-stage song |
| Song of Australia | Australian Bush Songs. A patriotic song of 1859, not a bush song |
| Click Go the Shears: the last three stanzas | Australian Bush Songs. The shearers at the bar with the rum and the keg, and the old shearer's death. Eight of the 1891 print's eleven stanzas are sung |
| Botany Bay: the two "Whistle" bars | Australian Bush Songs. Bars for whistling, with no words, in each half of the tune |
| Bound for South Australia: five couplets | Australian Bush Songs. Two about drinking ("I'll drink to the girl that I adore", "a glass of whisky in my hand"), "Those crosses you see at the bottom of the lines" and "My name I'll publish on the main" (meaning not clear), and "If I don't love that girl I hope I may die" |
| The Road to Gundagai | Australian Bush Songs. Jack O'Hagan, 1922; he died in 1987, so it is in copyright |
| Tie Me Kangaroo Down, Sport; Home Among the Gum Trees | Australian Bush Songs. Modern songs, in copyright |
| Advance Australia Fair | Australian Bush Songs. The national anthem; not a bush song, and the official words are of 1984 |
| Vivaldi, Spring (The Four Seasons) | Popular Classics. No print before 1930 could be fetched to read from in time. A candidate for a later build |
| Mozart, Rondo alla Turca | Popular Classics. Nine pieces is the most a cartridge holds; Eine kleine Nachtmusik was chosen as the better-known Mozart |
| Bizet, the Toreador Song | Popular Classics. Nine at most; it is a song with words, better kept for a volume of classics with words |
| Brahms, Hungarian Dance No. 5 | Popular Classics. Nine at most |
| Tchaikovsky, Dance of the Sugar Plum Fairy | Popular Classics. Nine at most; a candidate for a Christmas classics cartridge |
| Peer Gynt, Morning: the rest of the piece | Popular Classics. Only the theme and its answer (bars 1 to 8) are on it; the later bars change key, and the readings were not sure enough |
| William Tell Overture: the galop's second strain | Popular Classics. Its reading from the violin part was not sure enough |

### Still being checked

| Song | What is being checked |
| --- | --- |
| We Wish You a Merry Christmas | On the Christmas cartridge. The familiar tune is first found in Arthur Warrell's arrangement of 1935 (Warrell died 1939): free in the UK, the EU and Australia, but perhaps protected in the US until the end of 2030 |
| Hava Nagila | Around the World, not on it. The tune is a traditional Hasidic melody, but who wrote the words (1918) is disputed, and one claimed writer died in 1981 |
| Las Mañanitas, Cielito Lindo | Much-loved Mexican songs. Mexico protects songs for 100 years after the writer's death, so each needs its own check |
| Ode to Joy | The Breitkopf & Härtel four-hand volume is undated (plate V.A. 42). Its series is of the 19th century, but the year of this printing was not found |
| Eine kleine Nachtmusik | The Peters four-hand edition is undated. Its arranger, Otto Singer, died in 1931, so his arrangement is free everywhere, and only Mozart's tune is taken from it; the year of the printing was not found |
| The Blue Danube, Morning | By ear: Blue Danube bar 15 (F sharp or G) and the second strain's high notes; Morning's last bar, which ends in G sharp major as printed |

Happy Birthday to You was once on this list. It is now in the public domain: a US court declared so in 2016 ([WIPO Magazine](https://www.wipo.int/en/web/wipo-magazine/articles/in-the-courts-court-confirms-legal-status-of-happy-birthday-to-you-55581), [IPWatchdog](https://ipwatchdog.com/2016/07/28/happy-birthday-to-you-settlement/)), and in the European Union its term ended at the start of 2017, 70 years after Patty Hill's death in 1946.

## Pictures

The sprite library (`sprites/*.txt`, 310 sprites, all shown in `preview/sprites.png`) has two kinds of sprite. Each sprite's `from:` line says which.

- **Drawn for Two Voices (264).** Drawn by generative AI models for this project: the Christmas, Halloween, sea, party, birthday, nursery, marching, music hall, world, folk, hymns, lullaby, bush, classics, home, everyday and arcade sprites, the chooser's icons and the scenes' props. The arcade sprites (a tank, an alien, a chalice, a robot and the rest) are new drawings in the spirit of the early games, not copies of any game's graphics.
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

The paintings on the boxes and cartridge labels (`art/<volume>.png`, one per volume) were made for Two Voices on 22 December 2026 by a generative image model, from written descriptions, with no lettering. They copy no existing box or picture. [art/README.md](art/README.md) gives each prompt, every seed tried and why each was kept or dropped. The type on the boxes and labels is set by `tools/compose_print.py` in Helvetica Neue, which comes with macOS, and in the cartridges' own narrow font. The screenshots on the box backs are the cartridges' own.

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
