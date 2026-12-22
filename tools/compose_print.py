#!/usr/bin/env python3
"""Make the things to print for every volume: the box's front and back, the
cartridge's labels, and PDFs of them to print at 100%.

    python3 tools/compose_print.py              every volume
    python3 tools/compose_print.py christmas    one volume

Writes, in site/print/<volume>/:
  box-front.jpg, box-back.png       the box, 1500 by 2000 each
  two-voices-<volume>-box.pdf       the front and back, 5 by 6 2/3 inches a page
  label-front.jpg                   the cartridge's front label, 2 3/4 by 3 3/8 inches
  label-end.png                     its end label, 2 3/4 by 9/16 inches
  two-voices-<volume>-labels-a4.pdf, two-voices-<volume>-labels-letter.pdf
                                    both labels with crop marks, on A4 or US Letter
  box-front-small.jpg, box-back-small.jpg, label-front-small.jpg
                                    small ones for the web page
All at 300 dots an inch. The labels have 1/8 inch of bleed round them, as
cartridge makers ask for; the crop marks show the trim. The box front
and the front label are JPEGs, not PNGs, to keep the site small; the PDFs
carry the same pictures.

One layout for every volume, so they read as a set on a shelf: a band in
the volume's colour with TWO VOICES in the cartridges' own narrow font, the
volume's name, two rules for the two voices (the site's melody red and bass
blue), and the volume's painting in a window. The layout is the studio's,
from County Seat's tool. The paintings come from an image model that cannot
spell, so they have no lettering and all the type is set here (art/README.md).
The screenshots on the back are the cartridges' own, from `make preview`.
Uses macOS's HelveticaNeue.ttc through Pillow.
"""
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import songc  # noqa: E402  (the narrow font)
import spritec  # noqa: E402  (the NTSC colours)

OUT = os.path.join(ROOT, "site", "print")
DPI = 300
W, H = 1500, 2000
NIGHT = (7, 11, 46)                 # the site's night blue
PAPER = (238, 242, 247)
DIM = (170, 180, 214)
MELODY, BASS = (224, 80, 80), (68, 168, 187)
TTC = "/System/Library/Fonts/HelveticaNeue.ttc"
SITE = "two-voices.retroverse.studio"
TRADEMARK = ("Atari and Atari 2600 are trademarks of their owner.",
             "This is a fan project, not made or endorsed by them.")

# id, name on the box, colour (a TIA colour number), painting, how many lines
# to cut off the painting's bottom (to lose a scribble like a signature),
# how far down the painting each window is centred, the LISTEN scene shown on
# the back, and a few words about the volume.
VOLUMES = [
    ("christmas", "CHRISTMAS", 0x44, 50, 0.55, "house",
     "Seven songs for the season with every verse, from Jingle Bells to Silent Night, "
     "and Deck the Den, the studio's own words about the 2600. The tree's lights follow the tune."),
    ("sea-shanties", "SEA SHANTIES", 0x86, 0, 0.5, "lighthouse",
     "Five shanties to haul and heave to, every verse of them, from Drunken Sailor to "
     "Shenandoah. A ship sails on the waves, and a lighthouse keeps watch."),
    ("birthday-party", "PARTY SONGS", 0x58, 0, 0.55, "party",
     "Six songs for a party, from Happy Birthday to You to When the Saints Go Marching In. "
     "The candles on the cake flicker with the tune, under balloons and confetti."),
    ("nursery-rhymes", "NURSERY", 0xC6, 50, 0.55, "farm",
     "Nine nursery rhymes, from Twinkle Twinkle Little Star to Baa Baa Black Sheep. "
     "Row Row Row Your Boat and Frère Jacques are sung as rounds by the two voices."),
    ("marching", "MARCHING", 0x1C, 0, 0.55, "bandstand",
     "Six marching songs to sing, and three marches with no words to play along to, "
     "with a street parade, a bandstand and flags over the parade ground."),
    ("music-hall", "MUSIC HALL", 0x66, 50, 0.5, "pier",
     "Four songs from the music halls: Daisy Bell, the Seaside, the Good Old Summer Time "
     "and Waiting at the Church. A stage with footlights, a pier, and a bicycle made for two."),
    ("around-the-world", "AROUND THE WORLD", 0xA6, 70, 0.5, "cherry-tree",
     "Nine songs, each in its own language, from the bridge at Avignon to the cherry "
     "blossom of Japan, the streets of Dublin and the banks of Loch Lomond."),
    ("campfire", "CAMPFIRE", 0x38, 50, 0.55, "prairie",
     "Eight songs for round the fire, from Clementine to She'll Be Coming Round the Mountain. "
     "The fire flickers with the tune under the stars."),
    ("hymns", "HYMNS AND SPIRITUALS", 0x9A, 0, 0.5, "sunrise",
     "Eight hymns and spirituals to sing together, from Amazing Grace to Swing Low, "
     "Sweet Chariot. The panes of a stained-glass window change colour with the tune."),
    ("originals", "ORIGINALS", 0x74, 0, 0.55, "rain",
     "Six new songs written for Two Voices: a nursery rhyme, a round, a party song, a "
     "campfire song, a lullaby and a march. Anyone may use their words and tunes, with credit."),
    ("lullabies", "LULLABIES", 0x7A, 0, 0.5, "moonlit-sea",
     "Nine lullabies to sing quietly at bedtime, from Brahms' Lullaby to Rock-a-bye, Baby and "
     "All Through the Night. The pictures stay dim and slow, a crescent moon, a cradle and a "
     "moonlit sea, for a darkened room."),
    ("bush-songs", "AUSTRALIAN BUSH SONGS", 0xE6, 50, 0.6, "campfire",
     "Four songs of the Australian bush, from Waltzing Matilda to Click Go the Shears. "
     "A billy boils on the fire under the Southern Cross."),
    ("classics", "POPULAR CLASSICS", 0x42, 0, 0.53, "ballroom",
     "Nine famous tunes with no words, to play along to, from Ode to Joy to the William Tell "
     "Overture. The organ pipes, the spotlight and the ballroom windows change colour with the music."),
]
# Names as they should be printed, where the song file writes them plainly.
NAMES = {"Frere Jacques": "Frère Jacques", "Funiculi, Funicula": "Funiculì, Funiculà",
         "Fur Elise": "Für Elise"}
VOICES = "Every song is played on the console's two sound channels: two voices at once."
MODES = [("SING", "The words roll by, two lines at a time, with a ball that bounces from syllable to syllable."),
         ("PLAY", "Catch the notes as they fall down three lanes, in time with the tune."),
         ("LISTEN", "The picture fills the screen, and the songs play on.")]
NO_WORDS_MODES = [("SING", "A ball hops along a row of note signs, one for each note of the tune."),
                  MODES[1],
                  ("LISTEN", "The picture fills the screen, and the music plays on.")]
_faces = {}


# ------------------------------------------------------------------ type

def face(*want):
    if want not in _faces:
        _faces[want] = 0
        for i in range(24):
            try:
                f = ImageFont.truetype(TTC, 40, index=i)
            except OSError:
                break
            if all(w.lower() in f.getname()[1].lower() for w in want):
                _faces[want] = i
                break
    return _faces[want]


def font(size, *want):
    return ImageFont.truetype(TTC, size, index=face(*want))


def fit(d, text, start, width, *want):
    size = start
    while d.textlength(text, font=font(size, *want)) > width:
        size -= 2
    return font(size, *want)


def wrap(d, text, f, width):
    lines, cur = [], ""
    for word in text.split():
        if cur and d.textlength(cur + " " + word, font=f) > width:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    return lines + [cur]


def pixel_width(s, k):
    s = s.upper()
    return (sum(len(songc.NARROW[c][0]) for c in s) + max(len(s) - 1, 0)) * k


def pixel_height(k):
    return 5 * row(k)


def row(k):
    """A font row's height: a little taller than a pixel is wide, near the
    shape the letters have on a TV."""
    return round(k * 1.25)


def pixel_text(d, x, y, s, k, fill, shadow=None):
    """s in the cartridges' narrow font, k dots a font pixel wide; a shadow
    k/2 down and right if given."""
    if shadow:
        pixel_text(d, x + max(1, k // 2), y + max(1, k // 2), s, k, shadow)
    rh = row(k)
    for c in s.upper():
        g = songc.NARROW[c]
        for r in range(5):
            for cx, ch in enumerate(g[r]):
                if ch == "#":
                    d.rectangle([x + cx * k, y + r * rh, x + cx * k + k - 1, y + r * rh + rh - 1], fill=fill)
        x += (len(g[0]) + 1) * k


# ------------------------------------------------------------------ colour

def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def light(rgb):
    r, g, b = rgb
    return 0.299 * r + 0.587 * g + 0.114 * b > 150


class Vol:
    def __init__(self, vid, name, colour, cut, focus, scene, blurb):
        self.id, self.name, self.cut, self.focus, self.scene, self.blurb = vid, name, cut, focus, scene, blurb
        self.col = spritec.ntsc_rgb(colour)
        self.ink = NIGHT if light(self.col) else PAPER          # type on the band
        self.shadow = mix(self.col, (0, 0, 0), 0.45)
        self.tint = mix(self.col, (255, 255, 255), 0.45)        # the colour as type on night blue
        self.songs = songs(vid)

    def window(self, w, h):
        """The painting cut to w by h."""
        art = Image.open(os.path.join(ROOT, "art", self.id + ".png")).convert("RGB")
        art = art.crop((0, 0, art.width, art.height - self.cut))
        s = max(w / art.width, h / art.height)
        art = art.resize((round(art.width * s), round(art.height * s)), Image.LANCZOS)
        cx = art.width // 2
        cy = min(art.height - h // 2, max(h // 2, int(art.height * self.focus)))
        return art.crop((cx - w // 2, cy - h // 2, cx - w // 2 + w, cy - h // 2 + h))


def songs(vid):
    """The volume's songs, in order, as (name, has words)."""
    text = open(os.path.join(ROOT, "songs", vid + ".txt"), encoding="utf-8").read()
    out = []
    for block in re.split(r"(?m)^song:\s*", text)[1:]:
        name = block.split("\n", 1)[0].strip()
        out.append((NAMES.get(name, name), not re.search(r"(?m)^words:\s*none", block)))
    return out


def rules(d, x0, x1, y, thick, gap):
    """The two voices: the melody's red, and the bass's blue a little shorter."""
    d.rectangle([x0, y, x1, y + thick], fill=MELODY)
    d.rectangle([x0, y + gap, x0 + round((x1 - x0) * 0.7), y + gap + thick], fill=BASS)


def centre(d, y, line, f, fill, w=W):
    d.text(((w - d.textlength(line, font=f)) / 2, y), line, font=f, fill=fill)


# ------------------------------------------------------------------ the box

def box_front(v):
    img = Image.new("RGB", (W, H), NIGHT)
    d = ImageDraw.Draw(img)
    pad = 70
    band = 400
    d.rectangle([0, 0, W, band], fill=v.col)
    f = font(34, "Medium")
    d.text((pad, 56), "RETROVERSE STUDIOS", font=f, fill=v.ink)
    line = "A SINGALONG CARTRIDGE" if any(w for _, w in v.songs) else "A PLAY-ALONG CARTRIDGE"
    d.text((W - pad - d.textlength(line, font=f), 56), line, font=f, fill=v.ink)
    k = min(28, (W - 2 * pad) // pixel_width("TWO VOICES", 1))
    pixel_text(d, (W - pixel_width("TWO VOICES", k)) // 2, 140 + (band - 140 - pixel_height(k)) // 2 - 16,
               "TWO VOICES", k, v.ink, v.shadow)
    tf = fit(d, v.name, 210, W - 2 * pad, "Condensed", "Bold")
    tb = d.textbbox((0, 0), v.name, font=tf)
    ty = band + 60
    d.text((pad, ty - tb[1]), v.name, font=tf, fill=PAPER)
    y = ty + 150 + 36
    sung = sum(1 for _, words in v.songs if words)
    if sung == 0:
        tag = f"{len(v.songs)} PIECES TO PLAY ALONG TO"
    else:
        tag = f"{sung} SONGS" + (f" AND {len(v.songs) - sung} MARCHES" if sung < len(v.songs) else "")
    tag += "  ·  SING  ·  PLAY  ·  LISTEN"
    d.text((pad, y), tag, font=font(38, "Medium"), fill=v.tint)
    y += 78
    rules(d, pad, W - pad, y, 14, 26)
    top, bottom = y + 90, H - 190
    img.paste(v.window(W - 2 * pad, bottom - top), (pad, top))
    d.rectangle([pad, top, W - pad, bottom], outline=PAPER, width=4)
    f = font(33, "Medium")
    centre(d, H - 150, "VIDEO GAME CARTRIDGE  ·  32K  ·  ONE PLAYER", f, PAPER)
    centre(d, H - 100, "FOR THE ATARI 2600  ·  NOT MADE OR ENDORSED BY ATARI", f, DIM)
    return img


def shot(name, vol, w, h):
    im = Image.open(os.path.join(ROOT, "preview", vol, name)).convert("RGB")
    im = im.crop(im.point(lambda c: 255 if c > 8 else 0).getbbox())      # lose the emulator's black edges
    s = min(w / im.width, h / im.height)
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)


def box_back(v):
    img = Image.new("RGB", (W, H), NIGHT)
    d = ImageDraw.Draw(img)
    pad = 70
    band = 290
    d.rectangle([0, 0, W, band], fill=v.col)
    pixel_text(d, pad, 50, "TWO VOICES", 10, v.ink, v.shadow)
    tf = fit(d, v.name, 120, W - 2 * pad, "Condensed", "Bold")
    tb = d.textbbox((0, 0), v.name, font=tf)
    d.text((pad, 150 - tb[1]), v.name, font=tf, fill=v.ink)
    y = band + 40
    rules(d, pad, W - pad, y, 10, 20)
    y += 70
    f = font(40, "Medium")
    for line in wrap(d, v.blurb, f, W - 2 * pad):
        d.text((pad, y), line, font=f, fill=PAPER)
        y += 54
    y += 12
    voices = VOICES if any(w for _, w in v.songs) else VOICES.replace("Every song", "Every piece")
    for line in wrap(d, voices, font(34, "Medium"), W - 2 * pad):
        d.text((pad, y), line, font=font(34, "Medium"), fill=DIM)
        y += 46
    y += 34
    d.text((pad, y), "THE SONGS" if any(w for _, w in v.songs) else "THE PIECES",
           font=font(32, "Bold"), fill=v.tint)
    y += 54
    f = font(34, "Medium")
    half = (len(v.songs) + 1) // 2
    colw = (W - 2 * pad) // 2
    for i, (name, words) in enumerate(v.songs):
        x = pad + (i // half) * colw
        yy = y + (i % half) * 48
        d.text((x, yy), f"{i + 1}", font=font(34, "Bold"), fill=v.tint)
        label = name if words or not any(w for _, w in v.songs) else name + " (no words)"
        lf = fit(d, label, 34, colw - 70, "Medium")
        d.text((x + 52, yy + (34 - lf.size) // 2), label, font=lf, fill=PAPER)
    y += half * 48 + 34
    for mode, what in MODES if any(w for _, w in v.songs) else NO_WORDS_MODES:
        d.text((pad, y), mode, font=font(34, "Bold"), fill=v.tint)
        mf = fit(d, what, 34, W - 2 * pad - 150, "Medium")
        d.text((pad + 150, y), what, font=mf, fill=PAPER)
        y += 50
    gap = 30
    sw = (W - 2 * pad - 2 * gap) // 3
    sh = round(sw * 0.6)
    spec = H - 330
    y += max(34, (spec - y - sh - 50) // 2)
    cf = font(30, "Medium")
    for k, (name, cap) in enumerate((("sing-scene.png", "SING"), ("vcsemu-play-streak-10.png", "PLAY"),
                                     (f"vcsemu-listen-{v.scene}.png", "LISTEN"))):
        x0 = pad + k * (sw + gap)
        im = shot(name, v.id, sw, sh)
        d.rectangle([x0, y, x0 + sw, y + sh], fill=(0, 0, 0))
        img.paste(im, (x0 + (sw - im.width) // 2, y + (sh - im.height) // 2))
        d.rectangle([x0, y, x0 + sw, y + sh], outline=DIM, width=3)
        d.text((x0, y + sh + 10), cap, font=cf, fill=DIM)
    centre(d, spec, "32K  ·  NTSC  ·  ONE PLAYER  ·  JOYSTICK", font(36, "Bold"), PAPER)
    f = font(29, "Medium")
    for k, (line, col) in enumerate((
            ("No extra chips. Made with the help of generative AI models:", DIM),
            (f"the full account, the songbook and the sources are at {SITE}", DIM),
            (TRADEMARK[0], PAPER), (TRADEMARK[1], PAPER))):
        centre(d, H - 236 + 46 * k, line, f, col)
    return img


# ------------------------------------------------------------------ the labels

BLEED = DPI // 8


def label_front(v):
    """2 3/4 by 3 3/8 inches, with 1/8 inch of bleed all round."""
    w, h = round(2.75 * DPI) + 2 * BLEED, round(3.375 * DPI) + 2 * BLEED
    img = Image.new("RGB", (w, h), NIGHT)
    d = ImageDraw.Draw(img)
    safe = BLEED + DPI // 8                     # keep the type an 1/8 inch inside the trim
    k = (w - 2 * safe) // pixel_width("TWO VOICES", 1)
    band = safe + pixel_height(k) + 40
    d.rectangle([0, 0, w, band], fill=v.col)
    pixel_text(d, (w - pixel_width("TWO VOICES", k)) // 2, safe + 8, "TWO VOICES", k, v.ink, v.shadow)
    tf = fit(d, v.name, 120, w - 2 * safe, "Condensed", "Bold")
    tb = d.textbbox((0, 0), v.name, font=tf)
    ty = band + 30
    d.text((safe, ty - tb[1]), v.name, font=tf, fill=PAPER)
    ry = ty + 86 + 20
    rules(d, safe, w - safe, ry, 7, 14)
    top, bottom = ry + 50, h - safe - 62
    img.paste(v.window(w - 2 * safe, bottom - top), (safe, top))
    d.rectangle([safe, top, w - safe, bottom], outline=PAPER, width=3)
    centre(d, h - safe - 42, "RETROVERSE STUDIOS  ·  FOR THE ATARI 2600", font(24, "Medium"), PAPER, w)
    return img


def label_end(v):
    """2 3/4 by 9/16 inches, with 1/8 inch of bleed all round: the volume as
    it shows on a shelf."""
    w, h = round(2.75 * DPI) + 2 * BLEED, round(0.5625 * DPI) + 2 * BLEED
    img = Image.new("RGB", (w, h), NIGHT)
    d = ImageDraw.Draw(img)
    block = BLEED + 230
    d.rectangle([0, 0, block, h], fill=v.col)
    k = 7
    for i, word in enumerate(("TWO", "VOICES")):
        y = h // 2 - pixel_height(k) - 6 + i * (pixel_height(k) + 12)
        pixel_text(d, BLEED + 20 + (190 - pixel_width(word, k)) // 2, y, word, k, v.ink, v.shadow)
    rules(d, block + 30, w - BLEED - 30, h - BLEED - 30, 4, 10)
    tf = fit(d, v.name, 80, w - block - BLEED - 60, "Condensed", "Bold")
    tb = d.textbbox((0, 0), v.name, font=tf)
    d.text((block + 30, (h - 34 - (tb[3] - tb[1])) / 2 - tb[1]), v.name, font=tf, fill=PAPER)
    return img


def crops(d, x, y, w, h, bleed):
    """Crop marks at the trim of a label pasted at x, y with its bleed."""
    length, gap = 60, 12
    for cx, cy in ((x + bleed, y + bleed), (x + w - bleed, y + bleed), (x + bleed, y + h - bleed),
                   (x + w - bleed, y + h - bleed)):
        sx = -1 if cx < x + w / 2 else 1
        sy = -1 if cy < y + h / 2 else 1
        d.line([(cx + sx * (bleed + gap), cy), (cx + sx * (bleed + gap + length), cy)], fill=(0, 0, 0), width=2)
        d.line([(cx, cy + sy * (bleed + gap)), (cx, cy + sy * (bleed + gap + length))], fill=(0, 0, 0), width=2)


def sheet(v, size, front, end):
    """The labels on a page, twice over, with crop marks and a note."""
    page = Image.new("RGB", size, (255, 255, 255))
    d = ImageDraw.Draw(page)
    d.text((150, 150), f"TWO VOICES: {v.name}: CARTRIDGE LABELS", font=font(44, "Condensed", "Bold"),
           fill=(0, 0, 0))
    d.text((150, 215), "Print at 100% (actual size). Cut on the crop marks. Front 2 3/4 x 3 3/8 in, "
           "end 2 3/4 x 9/16 in.", font=font(34, "Medium"), fill=(60, 60, 60))
    for k in range(2):
        x, y = 150 + k * (front.width + 200), 420
        page.paste(front, (x, y))
        crops(d, x, y, front.width, front.height, BLEED)
        y2 = y + front.height + 200
        page.paste(end, (x, y2))
        crops(d, x, y2, end.width, end.height, BLEED)
    return page


def small(im, path):
    im.resize((600, round(600 * im.height / im.width)), Image.LANCZOS).save(path, quality=85)


def make(v):
    out = os.path.join(OUT, v.id)
    os.makedirs(out, exist_ok=True)
    stem = "two-voices-" + v.id
    front, back = box_front(v), box_back(v)
    front.save(os.path.join(out, "box-front.jpg"), quality=85, dpi=(DPI, DPI))
    back.save(os.path.join(out, "box-back.png"), dpi=(DPI, DPI))
    front.save(os.path.join(out, stem + "-box.pdf"), resolution=DPI, save_all=True, append_images=[back],
               quality=90)
    lf, le = label_front(v), label_end(v)
    lf.save(os.path.join(out, "label-front.jpg"), quality=90, dpi=(DPI, DPI))
    le.save(os.path.join(out, "label-end.png"), dpi=(DPI, DPI))
    for name, size in (("letter", (2550, 3300)), ("a4", (2480, 3508))):
        sheet(v, size, lf, le).save(os.path.join(out, f"{stem}-labels-{name}.pdf"), resolution=DPI, quality=90)
    small(front, os.path.join(out, "box-front-small.jpg"))
    small(back, os.path.join(out, "box-back-small.jpg"))
    small(lf, os.path.join(out, "label-front-small.jpg"))
    print(f"{v.id}: box, labels and their PDFs in {os.path.relpath(out, ROOT)}")


def main(want):
    vols = [Vol(*row) for row in VOLUMES if not want or row[0] in want]
    if not vols:
        sys.exit(__doc__)
    for v in vols:
        make(v)


if __name__ == "__main__":
    main(sys.argv[1:])
