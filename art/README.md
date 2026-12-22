# Art: Two Voices

The paintings on the boxes and cartridge labels, one for each volume. Made with a generative image model on 22 December 2026: limn, through SwarmUI, with the SDXL model `juggernautXL_v9`, at 896x1152. The model cannot spell, so the prompt asks for no lettering and all the type is set afterwards by `tools/compose_print.py` (`make print`). The method is County Seat's and Wake Diver's. Every volume has the same style line and negative, so they read as a set.

    STYLE="1981 vintage video game box art, epic airbrushed painting, rich saturated gouache and airbrush, 1980s illustration, no text"
    NEG="text, letters, numbers, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime, cartoon, blurry, people faces close up, weapons, guns, national flags"
    limn -m juggernautXL_v9 -s 896x1152 --seed SEED --negative "$NEG" -o VOLUME-SEED.png "$STYLE, PROMPT"

Seeds 11, 23 and 37 were tried for every volume. Marching, Around the World, Originals and Lullabies were painted again with a second prompt at seeds 41, 53 and 67. The seeds not kept are not in git.

| File | Seed | Cut | Notes |
| --- | --- | --- | --- |
| `christmas.png` | 11 | 50 | A green clapboard house in deep snow at night, lit windows, a red door with wreaths, smoke from the chimney, snowy pines and a small tree with a few red baubles. No big tree with coloured lights, which the prompt asked for. 23 is the same house with a tree inside a window; 37 has no Christmas things at all. A scribble like a signature in the bottom left is cut off |
| `sea-shanties.png` | 11 | 0 | A three-masted ship under cream sails on a green sea, gulls, a headland. No lighthouse. 23 and 37 have green sails and a green sky; 37 also has a scribble like a signature |
| `birthday-party.png` | 37 | 0 | A round table in a garden with a cake and candles, jellies, fruit, balloons and bunting, and a second table behind. 11 has two chairs draped in cloths and the cake to one side; 23's cake is small and far off |
| `nursery-rhymes.png` | 37 | 50 | A red barn with lit windows under a full moon and stars, sheep, a stone bridge over a stream, and a child seen from behind rowing a little boat (Row, Row, Row Your Boat). The windows on the box and label are cut from the middle and leave the boat out. 11 and 23 have scribbles like signatures and no boat; 11 has a sheep standing in the stream. A scribble in the bottom right is cut off |
| `marching.png` | 53 | 0 | A red and gold bandstand on a lawn with the band seated inside as small figures, a fountain, tall trees. No brass shows clearly. First prompt (11, 23, 37): 11 is a band in a park with no bandstand; 23 has large figures with faces drawn in a way that could read as caricature, so it was dropped at once; 37 has the band and two bandstands but faces large enough to look wrong, and a signature. Second prompt, below, at 41 and 67: the bandstand small and far off |
| `music-hall.png` | 37 | 50 | A gilded theatre with red curtains, rows of red seats, and a painted backdrop of the sea at night with a castle. 11 has the curtain closed; 23 shows the sea through an arch and has a signature. A scribble in the bottom right is cut off |
| `around-the-world.png` | 41 | 70 | Second prompt. A Dutch windmill, cherry trees in blossom, a mountain, a stone bridge over a river, a cottage, a boat and a hot air balloon. There is no volcano, pagoda or castle, so it reads as three or four lands, not many. The first prompt (11, 23, 37) gave cherry trees, a mountain and a bridge, one land only; 53 has a castle and blossom; 67 a chapel and a mountain. Scribbles in both bottom corners are cut off |
| `campfire.png` | 37 | 50 | A big campfire on the prairie at night, a covered wagon, pines, a moon over rocky mountains, stars. No guitar or saddle. 23 has two moons, one inside the other; 11 is good but the fire is small. A scribble in the bottom right is cut off |
| `hymns.png` | 37 | 0 | A small white chapel on a green hill at sunrise, an oak, a stone wall, a sheep, wildflowers, hills and mist beyond. No figures. 23 is close, with the oak in the middle and more sheep; 11 has no sheep and the chapel close under a big tree |
| `originals.png` | 67 | 0 | Second prompt. A yellow cottage in the rain at dusk, lit windows, a red umbrella over the door, a ginger cat on the step, wet flagstones and flowers. No washing line or socks, and the rain is faint. First prompt (11, 23, 37): the house is a wall and a window, with no cat; 23 has a red umbrella and is the best of the three. 41 is a thatched cottage with a red door and no cat; 53 is darker |
| `lullabies.png` | 41 | 0 | Second prompt. A nursery at night: a wooden rocking cradle with a teddy in it beside a tall window, a crescent moon and stars over the sea outside, a night lamp, a teddy on a patchwork quilt in the corner. The cradle looks more like a rocking chair with sides. First prompt (11, 23, 37): none has a cradle; 11 is a teddy on a chair by a window with the moon over the sea, 23 is close to it, and 37 has two moons, one full and one a crescent. 53 and 67 have a rocking chair and no cradle |
| `bush-songs.png` | 37 | 50 | A campfire on red earth beside a billabong at dusk, ghost gums with white trunks, a sheep with curled horns drinking at the fire's edge, gum trees beyond. No billy, swag or hat, and no Southern Cross. 11 has a tent where the swag should be; 23 is a billabong at sunset with no camp. A scribble like a signature in the bottom right is cut off |
| `classics.png` | 37 | 0 | A gilded opera house with red curtains and boxes, a great chandelier, and a small orchestra with a conductor seen from behind on the lit stage. No organ pipes. 11 has gold organ pipes and a grand piano on the stage, with no conductor; 23 is a long gilded hall with a piano |

"Cut" is how many lines `tools/compose_print.py` cuts off the bottom of the painting, to lose a scribble like a signature. It also sets, for each volume, how far down the painting each window is centred.

## The prompts

    christmas: a snowy country house at night with warm lit windows, a tall decorated Christmas tree with coloured lights in the front garden, deep snow, a starry night sky, a sleigh track in the snow, pine trees, falling snow, cosy and festive

    sea-shanties: a tall three-masted sailing ship under full white sails on a rolling blue-green sea, spray over the bow, gulls, towering clouds, golden late afternoon light, a distant harbour lighthouse on a headland

    birthday-party: a party table in a sunny garden with a big birthday cake with lit candles in the middle, bunches of colourful balloons, bunting strung between trees, paper party hats, jellies and sandwiches and presents wrapped in ribbon, confetti in the air, no people

    nursery-rhymes: a little farm under a moonlit night sky with one big bright twinkling star, a red barn and a farmhouse with lit windows, a small stone bridge over a stream, sheep and a white lamb in a meadow, a little rowing boat by the bank, soft blue night, storybook

    marching (first, 11 23 37): a brass band in red tunics and white caps playing in an ornate Victorian park bandstand seen from across the lawn, small figures, gleaming brass horns and a big bass drum, bunting, tall trees, a sunny summer afternoon, a crowd of small figures on the grass

    marching (second, 41 53 67): an ornate white and red Victorian bandstand in a sunny park seen from far across the lawn, a brass band playing inside it as small distant figures in red tunics, gleaming brass horns, a big bass drum, bunting strung from the bandstand roof, empty deck chairs on the lawn, tall summer trees, a fountain, blue sky with white clouds

    music-hall: an ornate Victorian music hall stage with red velvet curtains drawn back, a gilded proscenium arch, glowing gas footlights, a painted backdrop of a seaside pier and the sea, empty stage, warm golden light, the edge of the orchestra pit and the front rows of seats

    around-the-world (first, 11 23 37): a fanciful painted landscape gathering landmarks of many lands, an old stone arched bridge over a river, a volcano over a blue bay with a funicular railway up its side, a pink cherry blossom tree beside a pagoda, a Scottish loch with mountains, sunny sky, a world of travel, no flags

    around-the-world (second, 41 53 67): a whimsical sunny landscape where many lands meet like a travel poster, a Dutch windmill, a Japanese pagoda beside pink cherry blossom, an Italian volcano over a blue bay with a little white town, a Scottish castle by a loch, a medieval stone arched bridge over a river, rolling hills between them, a hot air balloon in a blue sky, no flags

    campfire: a campfire on the open prairie under a huge starry night sky, a covered wagon behind it, a coffee pot on the flames, a guitar leaning on a saddle, glowing sparks, distant mountains under a full moon, no people

    hymns: a quiet small white country chapel with a little steeple on a green hill at sunrise, golden light breaking over the hills, mist in the valley below, sheep grazing, wildflowers, a stone wall and an old oak tree, peaceful, no people

    originals (first, 11 23 37): a cosy little cottage in the rain at dusk, warm yellow lit windows, rain running off the roof, puddles on the garden path, a washing line with colourful socks, a cat sitting in a lit window, a red umbrella by the door, wet garden flowers

    originals (second, 41 53 67): a cosy little thatched cottage seen whole from the garden gate in the rain at dusk, warm yellow lit windows, a ginger cat sitting in a lit window, rain falling and running off the roof, puddles on the garden path, a washing line with a row of colourful socks, a red umbrella by the front door, smoke from the chimney, wet flowers

    lullabies (first, 11 23 37): a child's bedroom at night seen from the open doorway, lit only by a small warm glowing night lamp, a wooden cradle with a patchwork quilt beside a tall window, a crescent moon and stars over a quiet sea outside the window, a teddy bear sitting on a wooden chair, soft deep blues and violets with a little gold lamplight, peaceful and sleepy, no people

    lullabies (second, 41 53 67): a quiet nursery at night, an old wooden rocking cradle with a patchwork quilt in the middle of the room beside a tall open window, outside a crescent moon and stars over a calm moonlit sea, a small warm night lamp glowing on a little table, a teddy bear on a wooden chair, a rocking horse in the shadows, soft deep blues and violets with a little gold lamplight, peaceful and sleepy, no people

    bush-songs: a swagman's camp at dusk beside a billabong in the Australian bush, white-trunked ghost gum eucalyptus trees leaning over still water that holds the last orange light, a small campfire on the bank with a blackened billy can hanging over it, a rolled swag and a battered bush hat beside the fire, a few merino sheep at the water's edge on the far bank, a deep blue sky with the first stars and the Southern Cross low over the gum trees, dry golden grass, no people

    classics: a grand concert hall seen from the back of the stalls in the evening, a gilded proscenium arch and curving tiers of red and gold theatre boxes, an orchestra as small distant figures on a brightly lit stage, tall golden organ pipes rising behind the orchestra, a conductor with a raised arm in silhouette seen from behind, a great crystal chandelier glowing overhead, rows of red velvet seats, warm golden light

## The series design

Every box and label has the same parts: a band in the volume's colour with TWO VOICES in the cartridges' own narrow font, the volume's name in Helvetica Neue Condensed Bold, two rules for the two voices (the site's melody red, and its bass blue a little shorter), and the painting in a window. The colours are TIA colours, so each could be shown on the console:

| Volume | Colour |
| --- | --- |
| Christmas | $44 red |
| Sea Shanties | $86 blue |
| Party Songs | $58 pink |
| Nursery | $C6 green |
| Marching | $1C gold |
| Music Hall | $66 purple |
| Around the World | $A6 teal |
| Campfire | $38 orange brown |
| Hymns and Spirituals | $9A light blue |
| Originals | $74 indigo |
| Lullabies | $7A lavender |
| Australian Bush Songs | $E6 olive |
| Popular Classics | $42 deep red |

The back has the volume's songs, a line for each mode, three screenshots from the cartridge (SING, PLAY and a LISTEN scene, from `preview/<volume>/`), the specification line, the site's address, a line on how AI was used, as County Seat's box has, and the trademark line. The labels carry no AI or credit line. Popular Classics has no words, so its box says A PLAY-ALONG CARTRIDGE where the others say A SINGALONG CARTRIDGE, counts PIECES, not SONGS, and its SING line describes the note signs.

Michael has not yet said whether he likes these paintings or the design. They are a first try.

Under CC BY-NC-SA 4.0 with the docs: `LICENSE-DOCS`.
