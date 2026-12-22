#!/usr/bin/env python3
"""spritec: read the sprite library (sprites/*.txt) and draw a contact sheet.

  python3 tools/spritec.py                  check every file, print a summary
  python3 tools/spritec.py --sheet out.png  draw every sprite, with names

The library format, one or more sprites a file:

  sprite: santa                  an id: lower case, digits and "-"
  name: SANTA                    the name on the chooser (up to 11 letters)
  tags: christmas                christmas, halloween, sea, party, birthday,
                                 nursery, marching, music-hall, general,
                                 arcade, games, icon,
                                 scene (icons and
                                 scene sprites are not in the chooser's
                                 sprite pages: icons stand for scenes and
                                 patterns, scene sprites move over scenes)
  from: drawn for Two Voices     or the game it came from: "wake-diver
                                 (src/diver.inc)"
  colour: red                    the colour of rows that do not give one
  frame:
    ..XXXX..  white              8 characters of X and ., top row first,
    .XXXXXX.                     then an optional colour for that row
  frame:                         an optional second frame, the same height
    ...
  end

A sprite is 8 pixels wide and 1 to 16 rows tall. On screen every row is two
TV lines tall, so a pixel is a little taller than it is wide.

The cartridge build (picc.py) calls load_library().
"""
import argparse
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SPRITE_DIR = os.path.join(ROOT, "sprites")
MAX_ROWS = 16
NAME_CHARS = re.compile(r"^[A-Z0-9 '\-!?.&]{1,11}$")
TAGS = ("christmas", "halloween", "sea", "party", "birthday", "nursery", "marching",
        "music-hall", "world", "folk", "hymns", "lullaby", "bush", "classics", "home", "general", "arcade", "games", "icon", "scene")

# NTSC colour values by name. Sprites, scenes and song files share these.
PALETTE = {
    "white": 0x0E, "silver": 0x0A, "grey": 0x06, "darkgrey": 0x04, "black": 0x00,
    "yellow": 0x1E, "gold": 0x1A, "orange": 0x2A, "darkorange": 0x36, "skin": 0x3C,
    "red": 0x44, "darkred": 0x42, "pink": 0x5C, "magenta": 0x56, "purple": 0x66,
    "violet": 0x74, "blue": 0x86, "lightblue": 0x9A, "cyan": 0xAA, "teal": 0xB6,
    "green": 0xC4, "lightgreen": 0xC8, "darkgreen": 0xC2, "lime": 0xDA, "olive": 0xE6,
    "brown": 0xF2, "wood": 0xF4, "tan": 0xFA, "snow": 0x0C, "sea": 0x84, "sail": 0x0C,
}


def fail(msg):
    sys.exit("spritec: " + msg)


def colour_of(text, where):
    t = text.strip().lower()
    if t in PALETTE:
        return PALETTE[t]
    m = re.fullmatch(r"\$([0-9a-f]{2})", t)
    if m:
        return int(m.group(1), 16) & 0xFE
    fail(f"{where}: unknown colour '{text}' (names: {', '.join(sorted(PALETTE))})")


def parse(path):
    """The sprites in one file, in order."""
    out, cur, frame = [], None, None
    base = os.path.relpath(path, ROOT)
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        line = raw.split("#", 1)[0].rstrip()
        where = f"{base} line {n}"
        if not line.strip():
            continue
        s = line.strip()
        key, _, val = s.partition(":")
        key = key.strip().lower()
        if key == "sprite" and not line[0].isspace():
            if cur is not None:
                fail(f"{where}: 'sprite:' before the last one's 'end'")
            if not re.fullmatch(r"[a-z0-9][a-z0-9\-]*", val.strip()):
                fail(f"{where}: a sprite id is lower case letters, digits and '-'")
            cur = {"id": val.strip(), "name": None, "tags": [], "from": "", "colour": None,
                   "frames": [], "file": base, "line": n}
            frame = None
        elif cur is None:
            fail(f"{where}: '{s}' outside a sprite")
        elif s == "end":
            finish(cur, where)
            out.append(cur)
            cur = frame = None
        elif key == "frame" and not val.strip():
            frame = []
            cur["frames"].append(frame)
        elif frame is not None and re.fullmatch(r"[X.]{8}(\s+\S+)?", s):
            parts = s.split()
            frame.append((parts[0], colour_of(parts[1], where) if len(parts) > 1 else None))
        elif key == "name":
            cur["name"] = val.strip()
        elif key == "tags":
            cur["tags"] = [t.strip().lower() for t in val.replace(",", " ").split()]
        elif key == "from":
            cur["from"] = val.strip()
        elif key == "colour" or key == "color":
            cur["colour"] = colour_of(val, where)
        else:
            fail(f"{where}: unexpected '{s}'")
    if cur is not None:
        fail(f"{base}: the last sprite has no 'end'")
    return out


def finish(sp, where):
    w = f"{where} (sprite {sp['id']})"
    if not sp["name"] or not NAME_CHARS.match(sp["name"]):
        fail(f"{w}: 'name:' is 1 to 11 of A-Z, 0-9, space and ' - ! ? . &")
    if not sp["tags"] or any(t not in TAGS for t in sp["tags"]):
        fail(f"{w}: 'tags:' is one or more of {', '.join(TAGS)}")
    if not sp["from"]:
        fail(f"{w}: say where it comes from with 'from:'")
    if sp["colour"] is None:
        fail(f"{w}: give a 'colour:'")
    if not 1 <= len(sp["frames"]) <= 2:
        fail(f"{w}: one or two frames")
    h = len(sp["frames"][0])
    if not 1 <= h <= MAX_ROWS:
        fail(f"{w}: 1 to {MAX_ROWS} rows")
    if any(len(f) != h for f in sp["frames"]):
        fail(f"{w}: both frames must have the same number of rows")
    # colours per row: a row without one takes the sprite's colour, and
    # frame 2 takes frame 1's colours (the cartridge keeps one set)
    cols = [c if c is not None else sp["colour"] for _, c in sp["frames"][0]]
    sp["rows"] = [[int(r.replace("X", "1").replace(".", "0"), 2) for r, _ in f] for f in sp["frames"]]
    sp["cols"] = cols
    sp["height"] = h
    sp["solid"] = len(set(c for c, r in zip(cols, sp["rows"][0]) if r)) <= 1


def load_library(path=SPRITE_DIR):
    sprites, seen = [], {}
    for f in sorted(glob.glob(os.path.join(path, "*.txt"))):
        for sp in parse(f):
            if sp["id"] in seen:
                fail(f"{sp['file']}: sprite id '{sp['id']}' is also in {seen[sp['id']]}")
            seen[sp["id"]] = sp["file"]
            sprites.append(sp)
    if not sprites:
        fail(f"no sprites in {path}")
    return sprites


# ------------------------------------------------------------------ preview

def ntsc_rgb(c):
    sys.path.insert(0, HERE)
    import vcsemu
    return vcsemu.ntsc_rgb(c)


def sheet(sprites, path, sky=0x80, cols=10):
    """Every sprite, both frames, with its id and name, as the cartridge
    draws it (each row two lines tall). For Michael to judge by eye."""
    from PIL import Image, ImageDraw, ImageFont
    px = 5                       # screen pixel -> sheet pixels (width)
    cw, ch = 8 * px * 2 + 30, 16 * 2 * 4 + 44
    order = sorted(sprites, key=lambda s: (TAGS.index(s["tags"][0]), s["id"]))
    rows = (len(order) + cols - 1) // cols
    im = Image.new("RGB", (cols * cw + 20, rows * ch + 60), (24, 24, 32))
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 13)
        big = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 20)
    except OSError:
        font = big = ImageFont.load_default()
    d.text((12, 12), f"Two Voices sprite library: {len(order)} sprites "
           f"(each row is drawn two TV lines tall; second frame on the right)", fill=(230, 230, 230), font=big)
    skyc = ntsc_rgb(sky)
    for i, sp in enumerate(order):
        x0, y0 = 10 + (i % cols) * cw, 50 + (i // cols) * ch
        d.rectangle([x0, y0, x0 + cw - 8, y0 + ch - 8], fill=skyc)
        h = sp["height"]
        for fi, rows_ in enumerate(sp["rows"]):
            fx = x0 + 6 + fi * (8 * px + 12)
            fy = y0 + 6 + (16 - h) * 8
            for r, bits in enumerate(rows_):
                c = ntsc_rgb(sp["cols"][r])
                for b in range(8):
                    if bits >> (7 - b) & 1:
                        d.rectangle([fx + b * px, fy + r * 8, fx + b * px + px - 1, fy + r * 8 + 7], fill=c)
        d.text((x0 + 4, y0 + ch - 40), sp["id"], fill=(255, 255, 255), font=font)
        d.text((x0 + 4, y0 + ch - 24), f"{sp['name']}  [{sp['tags'][0]}]", fill=(200, 210, 255), font=font)
    im.save(path)
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sheet", help="write a contact sheet PNG")
    ap.add_argument("--dir", default=SPRITE_DIR)
    args = ap.parse_args()
    sp = load_library(args.dir)
    by = {}
    for s in sp:
        by.setdefault(s["tags"][0], []).append(s["id"])
    for t in TAGS:
        if t in by:
            print(f"{t:10s} {len(by[t]):3d}  {' '.join(by[t])}")
    two = sum(1 for s in sp if len(s["frames"]) == 2)
    print(f"{len(sp)} sprites, {two} with two frames")
    if args.sheet:
        print("sheet:", sheet(sp, args.sheet))


if __name__ == "__main__":
    main()
