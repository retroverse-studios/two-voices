#!/usr/bin/env python3
"""poster: two A2 posters, every sprite in the library and every scene on
the cartridges, with the lettering in the cartridges' own font.

  python3 tools/poster.py            writes site/posters/{sprites,scenes}.{pdf,png}

The scenes come from the LISTEN screenshots the tests save
(preview/<volume>/vcsemu-listen-<scene>.png), so run `make preview` first.
"""
import os
import re
import sys
import zlib

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import songc  # noqa: E402  (the narrow font)
import spritec  # noqa: E402  (the sprite library and the NTSC colours)

OUT = os.path.join(ROOT, "site", "posters")
DPI = 150
W, H = 2480, 3508                       # A2 portrait at 150 dpi
SKY = spritec.ntsc_rgb(0x80)
INK = spritec.ntsc_rgb(0x0E)
GOLD = spritec.ntsc_rgb(0x1E)
DIM = spritec.ntsc_rgb(0x08)
SITE = "TWO-VOICES.RETROVERSE.STUDIO"

VOLUMES = [("christmas", "CHRISTMAS"), ("sea-shanties", "SEA SHANTIES"),
           ("birthday-party", "PARTY SONGS"), ("nursery-rhymes", "NURSERY"),
           ("marching", "MARCHING"), ("music-hall", "MUSIC HALL"),
           ("around-the-world", "AROUND THE WORLD"), ("campfire", "CAMPFIRE"),
           ("hymns", "HYMNS"), ("originals", "ORIGINALS"),
           ("lullabies", "LULLABIES"), ("bush-songs", "BUSH SONGS"),
           ("classics", "CLASSICS")]

NUMBERS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
GROUPS = {"christmas": "CHRISTMAS", "halloween": "HALLOWEEN", "sea": "THE SEA",
          "party": "PARTY", "birthday": "BIRTHDAY", "nursery": "NURSERY",
          "marching": "MARCHING", "music-hall": "MUSIC HALL", "world": "AROUND THE WORLD",
          "folk": "CAMPFIRE AND FOLK", "hymns": "HYMNS", "lullaby": "LULLABIES",
          "bush": "BUSH SONGS", "classics": "CLASSICS", "home": "HOME",
          "general": "EVERYDAY THINGS", "arcade": "ARCADE",
          "games": "FROM OTHER GAMES"}


# ------------------------------------------------------------------ lettering

def text_width(s, k):
    s = s.upper()
    n = sum(len(songc.NARROW[c][0]) for c in s) + max(len(s) - 1, 0)
    return n * k


def text(d, x, y, s, k, fill, centre=False):
    """Draw s in the cartridge's narrow font, k screen pixels a font pixel
    (each font row two lines tall, as on the TV)."""
    s = s.upper()
    if centre:
        x -= text_width(s, k) // 2
    for c in s:
        g = songc.NARROW[c]
        for r in range(5):
            for cx, ch in enumerate(g[r]):
                if ch == "#":
                    d.rectangle([x + cx * k, y + r * 2 * k, x + cx * k + k - 1,
                                 y + r * 2 * k + 2 * k - 1], fill=fill)
        x += (len(g[0]) + 1) * k
    return x


def text_height(k):
    return 10 * k


# ------------------------------------------------------------------ output

def save_pdf(im, path):
    """A one-page PDF holding the picture losslessly (Flate), at DPI."""
    im = im.convert("RGB")
    w, h = im.size
    pw, ph = w * 72 / DPI, h * 72 / DPI
    data = zlib.compress(im.tobytes(), 9)
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {pw:.2f} {ph:.2f}] "
         f"/Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>").encode(),
        (f"<< /Type /XObject /Subtype /Image /Width {w} /Height {h} /ColorSpace /DeviceRGB "
         f"/BitsPerComponent 8 /Interpolate false /Filter /FlateDecode /Length {len(data)} >>\n"
         f"stream\n").encode() + data + b"\nendstream",
    ]
    content = f"q {pw:.2f} 0 0 {ph:.2f} 0 0 cm /Im0 Do Q".encode()
    objs.append(f"<< /Length {len(content)} >>\nstream\n".encode() + content + b"\nendstream")
    out = bytearray(b"%PDF-1.4\n")
    offs = []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for o in offs:
        out += f"{o:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    open(path, "wb").write(out)


def save(im, name):
    os.makedirs(OUT, exist_ok=True)
    save_pdf(im, os.path.join(OUT, name + ".pdf"))
    im.resize((im.width // 2, im.height // 2), Image.NEAREST).save(
        os.path.join(OUT, name + ".png"), optimize=True)
    print("poster:", os.path.join("site", "posters", name), "pdf and png")


def header(d, title, sub):
    y = 110
    text(d, W // 2, y, "TWO VOICES", 18, GOLD, centre=True)
    y += text_height(18) + 50
    text(d, W // 2, y, title, 9, INK, centre=True)
    y += text_height(9) + 30
    text(d, W // 2, y, sub, 5, DIM, centre=True)
    return y + text_height(5) + 90


def footer(d):
    text(d, W // 2, H - 110, SITE, 5, DIM, centre=True)


# ------------------------------------------------------------------ sprites

def wrap(s, k, width):
    lines, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if cur and text_width(t, k) > width:
            lines.append(cur)
            cur = word
        else:
            cur = t
    return lines + [cur]


HEADER = 600                            # where the header ends
BOTTOM = H - 170                        # where the footer starts


def sprites_poster():
    lib = [s for s in spritec.load_library() if s["tags"][0] in GROUPS]
    cells = []
    for t, label in GROUPS.items():
        sps = [s for s in lib if s["tags"][0] == t]
        if sps:
            cells.append(("label", label))
            cells += [("sprite", sp) for sp in sps]
    name_k = 2

    def layout(px, draw=None):
        rowh = px * 1.6                  # a sprite row is two TV lines
        cellw = int(max(8 * px, 48 * name_k)) + 30
        cols = (W - 160) // cellw
        x0 = (W - cols * cellw) // 2
        y = HEADER
        for i in range(0, len(cells), cols):
            row = cells[i:i + cols]
            hmax = round(max((c[1]["height"] for c in row if c[0] == "sprite"), default=8) * rowh)
            for j, (kind, v) in enumerate(row):
                cx = x0 + j * cellw + cellw // 2
                if not draw:
                    continue
                if kind == "label":
                    lines = wrap(v, 3, cellw - 16)
                    ly = y + hmax - len(lines) * (text_height(3) + 10) + 10
                    for ln in lines:
                        text(draw, cx, ly, ln, 3, GOLD, centre=True)
                        ly += text_height(3) + 10
                    draw.rectangle([cx - cellw // 2 + 14, y + hmax + 14,
                                    cx + cellw // 2 - 14, y + hmax + 17], fill=GOLD)
                    continue
                top = y + hmax - v["height"] * rowh
                left = cx - 4 * px
                R = lambda a: int(round(a))  # noqa: E731
                for r, bits in enumerate(v["rows"][0]):
                    c = spritec.ntsc_rgb(v["cols"][r])
                    for b in range(8):
                        if bits >> (7 - b) & 1:
                            draw.rectangle([R(left + b * px), R(top + r * rowh),
                                            R(left + (b + 1) * px) - 1,
                                            R(top + (r + 1) * rowh) - 1], fill=c)
                text(draw, cx, y + hmax + 12, v["name"], name_k, INK, centre=True)
            y += hmax + 12 + text_height(name_k) + 28
        return y

    px = 14.0
    while px > 3 and layout(px) > BOTTOM:
        px -= 0.25
    im = Image.new("RGB", (W, H), SKY)
    d = ImageDraw.Draw(im)
    header(d, "THE SPRITE LIBRARY", f"ALL {len(lib)} SPRITES, EACH 8 PIXELS WIDE")
    layout(px, d)
    footer(d)
    save(im, "sprites")
    return len(lib), px


# ------------------------------------------------------------------ scenes

def scene_list():
    out = []
    for vol, label in VOLUMES:
        for line in open(os.path.join(ROOT, "scenes", vol + ".txt"), encoding="utf-8"):
            m = re.match(r"name:\s*(.+)", line)
            if m:
                name = m.group(1).strip()
                png = os.path.join(ROOT, "preview", vol,
                                   "vcsemu-listen-" + name.lower().replace(" ", "-") + ".png")
                if not os.path.exists(png):
                    sys.exit(f"poster: no picture for {vol}'s {name}: {png} (run make preview)")
                out.append((label, name, png))
    return out


def scenes_poster():
    scenes = scene_list()
    gap = 36
    im = Image.new("RGB", (W, H), SKY)
    d = ImageDraw.Draw(im)
    y0 = header(d, "THE SCENES", f"{len(scenes)} PICTURES FROM THE {NUMBERS[len(VOLUMES)].upper()} CARTRIDGES")
    # six across, or more and smaller when the scenes would not fit the page
    cols = 6
    while True:
        tw = (W - 200 - (cols - 1) * gap) // cols
        th = tw * 3 // 5
        rows = (len(scenes) + cols - 1) // cols
        cellh = th + 20 + text_height(4) + 14 + text_height(3) + 44
        if y0 + rows * cellh <= H - 200:
            break
        cols += 1
    y0 += max(0, (H - 200 - y0 - rows * cellh) // 2)
    for i, (vol, name, png) in enumerate(scenes):
        r, c = divmod(i, cols)
        n_in_row = min(cols, len(scenes) - r * cols)
        x0 = (W - (n_in_row * tw + (n_in_row - 1) * gap)) // 2
        x, y = x0 + c * (tw + gap), y0 + r * cellh
        pic = Image.open(png).convert("RGB").resize((tw, th), Image.NEAREST)
        im.paste(pic, (x, y))
        d.rectangle([x - 3, y - 3, x + tw + 2, y + th + 2], outline=DIM, width=3)
        text(d, x + tw // 2, y + th + 20, name, 4, INK, centre=True)
        text(d, x + tw // 2, y + th + 20 + text_height(4) + 14, vol, 3, GOLD, centre=True)
    footer(d)
    save(im, "scenes")
    return len(scenes)


if __name__ == "__main__":
    print("sprites:", sprites_poster())
    print("scenes:", scenes_poster())
