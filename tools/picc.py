#!/usr/bin/env python3
"""picc: compile a volume's pictures into cartridge data.

Reads the sprite library (sprites/*.txt, through spritec.py) and the
volume's scene file (scenes/<volume>.txt), and writes three files for the
picture banks:

  sprdata.inc   bank 1: the volume's sprites, the chooser's pages of
                pictures, the big-sprite and parade tables
  scndata.inc   bank 2: the scenes, the mazes, the patterns' tables
  pickdata.inc  bank 3: the chooser's items, their names, the letters

and gives songc.py constants for config.inc and the lines of text it must
add (page names, the TILE / BIG line).

The build calls it twice (tools/build.py). The first time it does not
know where each bank's program ends, so it only defines the labels. The
second time it lays the data out from there, keeping each table that a
screen kernel reads within one page (a read across a page boundary takes a
cycle longer and would upset the kernel's timing).
"""
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import spritec  # noqa: E402

DATA_END = 0xFFF4
DRY_ADDR = 0xF800

BAND_BIG = 80                # lines: keep in step with src/layout.inc
BAND_SING = 120
BAND_LFUL = 188
STEPS_BIG = BAND_BIG // 2
ROWS = 20                    # rows in a scene
GRID = 18                    # pictures on a chooser page

HEADS = {"christmas": "CHRISTMAS", "halloween": "HALLOWEEN", "sea": "AT SEA", "party": "PARTY",
         "birthday": "BIRTHDAY", "nursery": "NURSERY", "marching": "MARCHING", "music-hall": "MUSIC HALL", "world": "WORLD", "folk": "FOLK", "hymns": "HYMNS",
         "lullaby": "LULLABY", "bush": "THE BUSH", "classics": "CLASSICS", "home": "AT HOME",
         "general": "EVERYDAY", "arcade": "ARCADE", "games": "OUR GAMES"}
PATTERNS = [("RAINBOW", "icon-rainbow"), ("CIRCLE OUT", "icon-circle-out"),
            ("CIRCLE IN", "icon-circle-in"), ("PULSE", "icon-pulse"),
            ("FLASH", "icon-flash"), ("MAZE", "icon-maze")]
RULES = {"still": 0, "note": 1, "8": 2, "16": 3, "32": 4, "flicker": 5}
LIGHTS = [0x46, 0x1C, 0x86, 0x0E, 0x56, 0xAA, 0x38, 0xDA]
RAINBOW_HUES = [0x46, 0x38, 0x2A, 0x1C, 0xDA, 0xC8, 0xB8, 0xA8, 0x98, 0x88, 0x76, 0x66, 0x56]
FLASH_HUES = [0x40, 0x20, 0x10, 0xD0, 0xC0, 0xA0, 0x80, 0x60]
MAZE_LEVELS = 8
NMAZES = 2
MAZE_COLS = [0x96, 0x98, 0x9A, 0x9C, 0x9A, 0x98, 0x96, 0x94, 0x86, 0x84,
             0x76, 0x74, 0x66, 0x64, 0x56, 0x54, 0x46, 0x44, 0x36, 0x34]
# the letters of the chooser's names: the narrow font of the words, and &
NAME_GLYPHS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 '-!?.&")
AMPERSAND = [".#.", "#.#", ".#.", "#.#", ".##"]


def fail(msg):
    sys.exit("picc: " + msg)


def colour(text, where):
    t = text.strip().lower()
    if t == "lights":
        return list(LIGHTS)
    return [spritec.colour_of(c, where) for c in t.split("/")]


# ------------------------------------------------------------- scene files

def parse_scenes(path):
    vol = {"tags": [], "parades": [], "scenes": []}
    cur, frame = None, None
    base = os.path.relpath(path, ROOT)
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        line = raw.split("#", 1)[0].rstrip() if not re.match(r"^\s+[.#]{20}", raw) else raw.rstrip()
        where = f"{base} line {n}"
        if not line.strip():
            continue
        s = line.strip()
        key, _, val = s.partition(":")
        key = key.strip().lower()
        val = val.strip()
        if frame is not None and re.fullmatch(r"[.#]{20}(\s+\S+)?", s):
            parts = s.split()
            frame.append((parts[0], colour(parts[1], where) if len(parts) > 1 else None))
            continue
        if cur is None:
            if key == "sprites":
                vol["tags"] = val.split()
            elif key == "parade":
                m = re.fullmatch(r"(\S+) ([123])( flip)? (\S+) ([123])( flip)? gap (\d+) speed (\d+)", val)
                if not m:
                    fail(f"{where}: a parade is <sprite> <1-3> [flip] <sprite> <1-3> [flip] gap <n> speed <n>")
                vol["parades"].append({"a": m.group(1), "na": int(m.group(2)), "fa": bool(m.group(3)),
                                       "b": m.group(4), "nb": int(m.group(5)), "fb": bool(m.group(6)),
                                       "gap": int(m.group(7)), "speed": int(m.group(8)), "where": where})
            elif key == "scene":
                cur = {"id": val, "name": None, "icon": None, "sky": 0x80, "frames": [],
                       "frule": "still", "crule": "still", "props": [], "snow": 0,
                       "snowx": 78, "where": where}
            else:
                fail(f"{where}: unexpected '{s}'")
            continue
        if s == "end":
            vol["scenes"].append(cur)
            cur = frame = None
        elif key == "frame":
            frame = []
            cur["frames"].append(frame)
        elif key == "name":
            cur["name"] = val
        elif key == "icon":
            cur["icon"] = val
        elif key == "sky":
            cur["sky"] = colour(val, where)[0]
        elif key == "snow":
            # snow: <colour> [ball <x>]: flakes drawn with the missiles and
            # the ball; the ball falls at x (78 if not given)
            words = val.split()
            if len(words) not in (1, 3) or (len(words) == 3 and words[1] != "ball"):
                fail(f"{where}: snow: <colour> [ball <x>]")
            cur["snow"] = colour(words[0], where)[0] or 0x02
            if len(words) == 3:
                cur["snowx"] = int(words[2])
                if not 8 <= cur["snowx"] <= 150:
                    fail(f"{where}: the ball's x is 8 to 150")
        elif key == "frames":
            if val not in RULES:
                fail(f"{where}: frames: one of {', '.join(RULES)}")
            cur["frule"] = val
        elif key == "colours":
            if val not in RULES and val != "frames":
                fail(f"{where}: colours: one of {', '.join(RULES)} or frames")
            cur["crule"] = val
        elif key == "prop":
            words = val.split()
            p = {"sprite": words[0], "x": 0, "y": 0, "colour": 0x0E, "copies": 0, "move": False,
                 "fall": False, "anim": 0, "where": where}
            i = 1
            while i < len(words):
                w = words[i]
                if w in ("move", "fall"):
                    p[w] = True
                    i += 1
                elif w in ("x", "y", "copies", "anim") and i + 1 < len(words):
                    p[w] = int(words[i + 1])
                    i += 2
                elif w == "colour" and i + 1 < len(words):
                    p["colour"] = colour(words[i + 1], where)[0]
                    i += 2
                else:
                    fail(f"{where}: in a prop, unexpected '{w}'")
            if p["anim"] not in (0, 8, 16, 32):
                fail(f"{where}: anim is 8, 16 or 32")
            cur["props"].append(p)
        else:
            fail(f"{where}: unexpected '{s}'")
    if cur is not None:
        fail(f"{base}: the last scene has no 'end'")
    if not vol["tags"]:
        fail(f"{base}: say which sprites go in with 'sprites:'")
    if not vol["scenes"]:
        fail(f"{base}: a volume needs at least one scene")
    if not vol["parades"]:
        fail(f"{base}: a volume needs at least one parade")
    for sc in vol["scenes"]:
        w = f"{sc['where']} (scene {sc['id']})"
        if not sc["name"] or not spritec.NAME_CHARS.match(sc["name"]):
            fail(f"{w}: 'name:' is 1 to 11 of A-Z, 0-9, space and ' - ! ? . &")
        nf = len(sc["frames"])
        if nf not in (1, 2, 4, 8):
            fail(f"{w}: 1, 2, 4 or 8 frames")
        for f in sc["frames"]:
            if len(f) != ROWS:
                fail(f"{w}: a frame has {ROWS} rows")
        if len(sc["props"]) > 2:
            fail(f"{w}: at most two props")
        if sc["crule"] != "frames" and any(c is not None for f in sc["frames"][1:] for _, c in f):
            fail(f"{w}: only the first frame gives colours (or say 'colours: frames')")
    return vol


# ----------------------------------------------------------------- the data

def pf_bytes(pattern):
    px = [ch == "#" for ch in pattern]
    pf0 = sum(1 << (4 + i) for i in range(4) if px[i])
    pf1 = sum(0x80 >> (i - 4) for i in range(4, 12) if px[i])
    pf2 = sum(1 << (i - 12) for i in range(12, 20) if px[i])
    return pf0, pf1, pf2


def colour_columns(rows):
    """rows: one list of colours a row (top first). Returns the columns,
    bottom row first: as many as the longest list (1, 2, 4 or 8)."""
    n = max(len(c) for c in rows)
    if n not in (1, 2, 4, 8):
        fail(f"a row has {n} colours; give 1, 2, 4 or 8")
    return [[c[k % len(c)] for c in reversed(rows)] for k in range(n)]


def make_maze(seed):
    """A maze on the left half of the screen (9 x 9 cells, cells on odd
    rows and columns), mirrored by the playfield; returns MAZE_LEVELS
    frames of 20 rows, each opening more of it in the order it was dug."""
    rng = random.Random(seed)
    W, H = 9, 9
    seen = {(0, H // 2)}
    order = [(0, H // 2)]
    links = []
    stack = [(0, H // 2)]
    while stack:
        x, y = stack[-1]
        nb = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
              if 0 <= x + dx < W and 0 <= y + dy < H and (x + dx, y + dy) not in seen]
        if not nb:
            stack.pop()
            continue
        n = rng.choice(nb)
        seen.add(n)
        order.append(n)
        links.append(((x, y), n))
        stack.append(n)
    # the middle: two openings from the last column across the mirror
    mids = rng.sample(range(H), 2)
    frames = []
    for lv in range(MAZE_LEVELS):
        upto = len(order) * (lv + 1) // MAZE_LEVELS
        open_cells = set(order[:upto])
        grid = [["#"] * 20 for _ in range(ROWS)]
        for (cx, cy) in open_cells:
            grid[2 * cy + 1][2 * cx + 1] = "."
        for a, b in links:
            if a in open_cells and b in open_cells:
                grid[a[1] + b[1] + 1][a[0] + b[0] + 1] = "."
        for my in mids:
            if (W - 1, my) in open_cells:
                grid[2 * my + 1][19] = "."
        frames.append(["".join(r) for r in grid])
    return frames


def circle_profiles():
    """Half widths (columns from the middle, 0-20) for each step's distance
    from the band's middle (0-19), for 16 radii and for the whole band.
    A column is 4 pixels, about 8 lines: 4 steps."""
    out = []
    for r in range(16):
        R = (r + 1) * 82 / 16.0
        prof = []
        for d in range(20):
            dd = d + 0.5
            w = 0 if dd >= R else round((R * R - dd * dd) ** 0.5 / 4)
            prof.append(min(20, w))
        out.append(prof)
    out.append([20] * 20)
    return out


def pf_width_tables():
    w0, w1, w2 = [], [], []
    for w in range(21):
        pat = "." * (20 - w) + "#" * w
        a, b, c = pf_bytes(pat)
        w0.append(a)
        w1.append(b)
        w2.append(c)
    return w0, w1, w2


def name_codes(text, where):
    out = []
    for ch in text:
        if ch not in NAME_GLYPHS:
            fail(f"{where}: the names' font has no '{ch}'")
        out.append(NAME_GLYPHS.index(ch))
    out[-1] |= 0x80
    return out


def name_font():
    import songc
    rows, widths = [], []
    for ch in NAME_GLYPHS:
        g = AMPERSAND if ch == "&" else songc.NARROW[ch]
        widths.append(len(g[0]))
        for r in range(5):
            b = 0
            for x, c in enumerate(g[r]):
                if c == "#":
                    b |= 0x80 >> x
            rows.append(b)
    return rows, widths


# ------------------------------------------------------------ layout helpers

class Bank:
    """Items of data for one bank, laid out by place()."""

    def __init__(self, name):
        self.name = name
        self.items = []         # dicts: label, bytes, rule, addr

    def add(self, label, data, rule="any"):
        it = {"label": label, "bytes": list(data), "rule": rule, "addr": None}
        self.items.append(it)
        return it

    def place(self, start):
        free = [[start, DATA_END]]

        def put(it):
            n = len(it["bytes"])
            for f in free:
                a = f[0]
                if it["rule"] == "align16":
                    a = (a + 15) & ~15
                elif it["rule"] == "page" and (a & 0xFF) + n > 256:
                    a = (a | 0xFF) + 1
                if a + n <= f[1]:
                    if a > f[0]:
                        free.insert(free.index(f), [f[0], a])
                    f[0] = a + n
                    it["addr"] = a
                    return
            fail(f"{self.name}: the pictures do not fit (need {sum(len(i['bytes']) for i in self.items)} "
                 f"bytes from ${start:04X}); take a tag out of 'sprites:' in the scene file")
        timed = [i for i in self.items if i["rule"] != "any"]
        rest = [i for i in self.items if i["rule"] == "any"]
        for it in sorted(timed, key=lambda i: (i["rule"] != "align16", -len(i["bytes"]))):
            put(it)
        for it in sorted(rest, key=lambda i: -len(i["bytes"])):
            put(it)
        return max(i["addr"] + len(i["bytes"]) for i in self.items)

    def addr(self, label):
        for it in self.items:
            if it["label"] == label:
                return it["addr"]
        raise KeyError(label)

    def write(self, path, dry, header):
        L = [f"; {os.path.basename(path)}: generated by tools/picc.py. Do not edit.", ";"]
        L += ["; " + h for h in header] + [""]
        if dry:
            L.append("; a dry run: the labels only, so the program can be measured")
            for it in self.items:
                L.append(f"{it['label']} = ${DRY_ADDR:04X}")
            L.append(f"{self.name.upper()}_DATA_END = ${DRY_ADDR:04X}")
        else:
            for it in sorted(self.items, key=lambda i: i["addr"]):
                L.append(f"    org ${it['addr']:04X}")
                L.append(it["label"])
                d = it["bytes"]
                for k in range(0, len(d), 16):
                    L.append("    .byte " + ", ".join(f"${v:02X}" for v in d[k:k + 16]))
            end = max(i["addr"] + len(i["bytes"]) for i in self.items)
            L.append(f"    org ${end:04X}")
        open(path, "w").write("\n".join(L) + "\n")


# ----------------------------------------------------------------- compile

def compile_pictures(volume, outdir, starts=None):
    """starts: {"spr": addr, "scn": addr, "pick": addr} where each bank's
    program ends, or None for the first (dry) pass. Returns a dict with
    config lines, the text lines songc must add, the banks' data ends and
    what the tests need to know."""
    path = os.path.join(ROOT, "scenes", f"{volume}.txt")
    if not os.path.exists(path):
        fail(f"no scene file {path}")
    vol = parse_scenes(path)
    lib = spritec.load_library()
    by_id = {s["id"]: s for s in lib}

    def sprite(sid, where):
        if sid not in by_id:
            fail(f"{where}: no sprite '{sid}' in the library")
        return by_id[sid]

    # ---- the chooser's items and pages
    scenes = vol["scenes"]
    nsc = len(scenes)
    first_pat = 2 + nsc
    first_spr = first_pat + len(PATTERNS)
    items = [{"name": "AUTO", "kind": "auto", "icon": "icon-auto"},
             {"name": "CYCLE", "kind": "cycle", "icon": "icon-cycle"}]
    for sc in scenes:
        if not sc["icon"]:
            fail(f"{sc['where']}: give the scene an 'icon:'")
        items.append({"name": sc["name"], "kind": "scene", "icon": sc["icon"]})
    for nm, ic in PATTERNS:
        items.append({"name": nm, "kind": "pattern", "icon": ic})
    pages = [{"head": "PICTURES", "first": 0, "count": len(items)}]
    if len(items) > GRID:
        fail("too many scenes for the first page")
    # 'sprites:' names tags (all their sprites) and single sprites (which
    # join their tag's pages); pages go in the order the tags first appear
    want, order = [], []
    for w in vol["tags"]:
        if w in HEADS:
            got = [s for s in lib if s["tags"][0] == w]
        elif w in by_id and by_id[w]["tags"][0] in HEADS:
            got = [by_id[w]]
        else:
            fail(f"{path}: 'sprites:' has '{w}', which is neither a tag ({', '.join(HEADS)}) "
                 f"nor a sprite of one")
        for s in got:
            if s not in want:
                want.append(s)
                if s["tags"][0] not in order:
                    order.append(s["tags"][0])
    chosen = []
    for tag in order:
        group = [s for s in want if s["tags"][0] == tag]
        np_ = (len(group) + GRID - 1) // GRID
        for k in range(np_):
            part = group[k * GRID:(k + 1) * GRID]
            head = HEADS[tag] + (f" {k + 1}" if np_ > 1 else "")
            pages.append({"head": head, "first": len(items), "count": len(part)})
            for s in part:
                items.append({"name": s["name"], "kind": "sprite", "icon": s["id"], "sprite": s})
                chosen.append(s)
    if len(items) > 127:
        fail(f"{len(items)} items on the chooser; it holds 127. Take a tag out of 'sprites:'")
    # CYCLE goes through the scenes, the patterns, then CYCSPR sprites
    # spread through the sprite pages, every CYCSTEP-th, TILE and BIG by turns
    ncyc_spr = min(6, len(chosen))
    if not ncyc_spr:
        fail("CYCLE needs at least one sprite in 'sprites:'")
    cyc_step = len(chosen) // ncyc_spr
    if len(pages) * GRID > 255:
        fail("too many chooser pages")
    for p in vol["parades"]:
        for k in ("a", "b"):
            s = sprite(p[k], p["where"])
            if s not in chosen:
                fail(f"{p['where']}: '{p[k]}' is in the parade but not in the cartridge's sprites")

    # ---- sprite bank
    spr = Bank("spr")
    slots = [[0] * 16]
    slot_of = {}

    def slot(rows):
        data = list(reversed(rows)) + [0] * (16 - len(rows))
        key = tuple(data)
        if key not in slot_of:
            slot_of[key] = len(slots)
            slots.append(data)
        return slot_of[key]

    # the sprites the program can show (chooser sprites), then the icons
    icons = []
    for it in items:
        if it["kind"] != "sprite":
            icons.append(sprite(it["icon"], path))
    shown = chosen
    sa, sb, sh, colkeys = [], [], [], []
    for s in shown:
        a = slot(s["rows"][0])
        b = slot(s["rows"][-1])
        sa.append(a)
        sb.append(b)
        sh.append(s["height"])
        colkeys.append(tuple(reversed(s["cols"])))
    for s in icons:
        slot(s["rows"][0])
    if len(slots) > 255:
        fail(f"{len(slots)} sprite frames; a bank holds 255. Take a tag out of 'sprites:'")
    # colour columns: only a sprite's own rows need one (rows above it
    # have no pixels), so a column can be part of a longer one
    blocks = []                 # [item, data]
    sprcols = []
    # longest first, then in the order the sprites come: not in a set's
    # order, which differs between Pythons (the page's is 32-bit)
    for k in sorted(dict.fromkeys(colkeys), key=len, reverse=True):
        for it in blocks:
            d = it["bytes"]
            at = next((j for j in range(len(d) - len(k) + 1) if tuple(d[j:j + len(k)]) == k), None)
            if at is not None:
                break
        else:
            it = spr.add(f"SprCol{len(blocks)}", list(k))
            blocks.append(it)
    col_at = {}
    for k in set(colkeys):
        for it in blocks:
            d = it["bytes"]
            at = next((j for j in range(len(d) - len(k) + 1) if tuple(d[j:j + len(k)]) == k), None)
            if at is not None:
                col_at[k] = (it, at)
                break
    sprcols = [col_at[k] for k in colkeys]
    slots_it = spr.add("SLOTS", [b for s in slots for b in s], "align16")
    n = len(shown)
    t_cl = spr.add("SprCL", [0] * n)
    t_ch = spr.add("SprCH", [0] * n)
    spr.add("SprA", sa)
    spr.add("SprB", sb)
    spr.add("SprH", sh)
    t_pl = spr.add("PageLo", [0] * (len(pages) * GRID))
    t_ph = spr.add("PageHi", [0] * (len(pages) * GRID))
    # BIG: for each band (title, SING, LISTEN) and each height
    # 1-16, the lines a row, the lines of rows and the first row shown.
    big = {}
    allrep, alllin, alltop = [], [], []
    for nm, band in (("T", BAND_BIG), ("S", BAND_SING), ("L", BAND_LFUL)):
        rep, lin, top = [], [], []
        for h in range(1, 17):
            hh = h
            r = max(2, min(8, band // hh))
            R = min(16, band // r)
            rep.append(r)
            lin.append(R * r)
            top.append(min(15, hh - 1 + (R - hh) // 2))
        allrep += rep
        alllin += lin
        alltop += top
        big[nm] = (rep, lin, top)
    spr.add("BigRep", allrep)
    spr.add("BigLin", alllin)
    spr.add("BigTop", alltop)
    pidx = {s["id"]: i for i, s in enumerate(shown)}
    nus = {1: 0, 2: 1, 3: 3}
    spr.add("ParA", [pidx[p["a"]] for p in vol["parades"]])
    spr.add("ParB", [pidx[p["b"]] for p in vol["parades"]])
    spr.add("ParN0", [nus[p["na"]] | (8 if p["fa"] else 0) for p in vol["parades"]])
    spr.add("ParN1", [nus[p["nb"]] | (8 if p["fb"] else 0) for p in vol["parades"]])
    spr.add("ParSpd", [p["speed"] for p in vol["parades"]])
    spr.add("ParGap", [p["gap"] for p in vol["parades"]])

    # ---- scene bank
    scn = Bank("scn")
    frames_pf = []              # per frame: (pf0, pf1, pf2) columns
    colv = []                   # colour columns
    col_cache = {}

    def col_item(column):
        key = tuple(column)
        if key not in col_cache:
            col_cache[key] = scn.add(f"ColData{len(col_cache)}", column, "page")
        return col_cache[key]

    pf_cache = {}

    def pf_item(column):
        key = tuple(column)
        if key not in pf_cache:
            pf_cache[key] = scn.add(f"ScPF{len(pf_cache)}", column, "page")
        return pf_cache[key]

    def add_frame(rows):
        bs = [pf_bytes(r) for r in reversed(rows)]
        frames_pf.append(tuple(pf_item([b[k] for b in bs]) for k in range(3)))
        return len(frames_pf) - 1

    sc_tab = {k: [] for k in ("ScSky", "ScFRule", "ScFMask", "ScFr0", "ScCRule", "ScCMask",
                              "ScCol0", "ScPr0", "ScPr1", "ScSnow", "ScSnowX")}
    props = [None]
    for sc in scenes:
        w = f"{sc['where']} (scene {sc['id']})"
        f0 = None
        for f in sc["frames"]:
            k = add_frame([r for r, _ in f])
            f0 = k if f0 is None else f0
        nf = len(sc["frames"])
        # with snow, a row with no colour and nothing drawn takes the
        # snow's colour: the ball's flake is drawn in the row's colour
        def none_col(r):
            return [sc["snow"]] if sc["snow"] and "#" not in r else [0]
        if sc["crule"] == "frames":
            cols = []
            for f in sc["frames"]:
                rows = [c if c is not None else none_col(r) for r, c in f]
                cc = colour_columns(rows)
                if len(cc) != 1:
                    fail(f"{w}: with 'colours: frames' each row has one colour")
                cols.append(cc[0])
            crule, cmask = RULES[sc["frule"]], nf - 1
        else:
            rows = [c if c is not None else none_col(r) for r, c in sc["frames"][0]]
            cols = colour_columns(rows)
            crule, cmask = RULES[sc["crule"]], len(cols) - 1
        sc_tab["ScCol0"].append(len(colv))
        for c in cols:
            colv.append(col_item(c))
        sc_tab["ScSky"].append(sc["sky"])
        sc_tab["ScFRule"].append(RULES[sc["frule"]])
        sc_tab["ScFMask"].append(nf - 1)
        sc_tab["ScFr0"].append(f0)
        sc_tab["ScCRule"].append(crule)
        sc_tab["ScCMask"].append(cmask)
        pr = []
        for p in sc["props"]:
            s = sprite(p["sprite"], p["where"])
            if p["fall"] and s["height"] != 16:
                fail(f"{p['where']}: a falling prop needs a sprite 16 rows tall")
            h = s["height"]
            props.append({"p": p, "s": s, "h": h})
            pr.append(len(props) - 1)
        pr += [0] * (2 - len(pr))
        sc_tab["ScPr0"].append(pr[0])
        sc_tab["ScPr1"].append(pr[1])
        sc_tab["ScSnow"].append(sc["snow"])
        sc_tab["ScSnowX"].append(sc["snowx"])
    maze_fr0 = []
    for m in range(NMAZES):
        lv = make_maze(1225 + 7 * m)
        maze_fr0.append(len(frames_pf))
        for rows in lv:
            add_frame(rows)
    maze_col = scn.add("MazeCol", list(reversed(MAZE_COLS)), "page")
    if len(frames_pf) > 255 or len(colv) > 255:
        fail("too many scene frames")
    for k, v in sc_tab.items():
        scn.add(k, v)
    scn.add("MazeFr0", maze_fr0)
    t_fr = {k: scn.add(k, [0] * len(frames_pf)) for k in
            ("FrP0L", "FrP0H", "FrP1L", "FrP1H", "FrP2L", "FrP2H")}
    t_colvl = scn.add("ColVL", [0] * len(colv))
    t_colvh = scn.add("ColVH", [0] * len(colv))
    # props
    pr_tab = {k: [] for k in ("PrH", "PrM", "PrO", "PrFall", "PrX", "PrMove", "PrAnim",
                              "PrCol", "PrNus")}
    pr_pics = []
    for i, pp in enumerate(props):
        if pp is None:
            for k in pr_tab:
                pr_tab[k].append(0)
            pr_pics.append((None, None))
            continue
        p, s, h = pp["p"], pp["s"], pp["h"]
        a = scn.add(f"PrPicA{i}", list(reversed(s["rows"][0])), "page")
        b = scn.add(f"PrPicB{i}", list(reversed(s["rows"][-1])), "page") if len(s["rows"]) > 1 else a
        pr_pics.append((a, b))
        pr_tab["PrH"].append(16 if p["fall"] else h)
        pr_tab["PrM"].append(15 if p["fall"] else 0xFF)
        # the top row (h - 1) at the step y from the top: stp = 39 - y
        pr_tab["PrO"].append(0 if p["fall"] else (h - 1 - (STEPS_BIG - 1 - p["y"])) & 0xFF)
        pr_tab["PrFall"].append(1 if p["fall"] else 0)
        pr_tab["PrX"].append(p["x"])
        pr_tab["PrMove"].append(1 if p["move"] else 0)
        pr_tab["PrAnim"].append(p["anim"] if len(s["rows"]) > 1 else 0)
        pr_tab["PrCol"].append(p["colour"])
        pr_tab["PrNus"].append(p["copies"])
    for k, v in pr_tab.items():
        scn.add(k, v)
    t_pr = {k: scn.add(k, [0] * len(props)) for k in ("PrAL", "PrAH", "PrBL", "PrBH")}
    # patterns
    # Maps from a step of the band (0 at the bottom) to a row of the
    # picture (scenes), or to how far the step is from the middle
    # (patterns). Each band has two steps a row: RowMapL is LISTEN's, with five steps more of the bottom
    # row under it and two of the top row over it; the title, SING and
    # LISTEN with its title showing start five steps into it. The patterns
    # are centred in each band: FoldMapL is LISTEN's (with its title
    # showing, five steps into it), FoldMapT the title's and SING's.
    rows_l = [0] * 5 + [s >> 1 for s in range(STEPS_BIG)] + [STEPS_BIG // 2 - 1] * 2
    far = STEPS_BIG // 2 - 1
    fold_l = [min(far, abs(s - (len(rows_l) - 1) // 2)) for s in range(len(rows_l))]
    scn.add("RowMapL", rows_l, "page")
    scn.add("FoldMapL", fold_l, "page")
    scn.add("FoldMapT", [abs(2 * s - (STEPS_BIG - 1)) // 2 for s in range(STEPS_BIG)], "page")
    profs = circle_profiles()
    prof_items = [scn.add(f"Prof{i}", p, "page") for i, p in enumerate(profs)]
    t_profl = scn.add("ProfL", [0] * len(profs))
    t_profh = scn.add("ProfH", [0] * len(profs))
    w0, w1, w2 = pf_width_tables()
    scn.add("PfW0", w0)
    scn.add("PfW1", w1)
    scn.add("PfW2", w2)
    steps_l = len(rows_l)
    rb = [RAINBOW_HUES[(i // 2) % len(RAINBOW_HUES)] for i in range(steps_l + 32)]
    scn.add("Rainbow", rb, "page")
    scn.add("ZeroCol", [0] * steps_l, "page")
    scn.add("FlashHue", FLASH_HUES)

    # ---- chooser bank
    pick = Bank("pick")
    font_rows, font_w = name_font()
    pick.add("Font", font_rows)
    pick.add("FontW", font_w)
    name_items = []
    for i, it in enumerate(items):
        name_items.append(pick.add(f"Name{i}", name_codes(it["name"], f"item {it['name']}")))
    t_nl = pick.add("ItemNL", [0] * len(items))
    t_nh = pick.add("ItemNH", [0] * len(items))
    pick.add("PageFirst", [p["first"] for p in pages])
    pick.add("PageCount", [p["count"] for p in pages])
    pick.add("PageHead", [0] * len(pages))           # filled by songc's numbering below
    pick.add("PageBase", [k * GRID for k in range(len(pages))])
    pick.add("CellRow", [c // 6 for c in range(GRID)])
    pick.add("CellX", [36 + 16 * (c % 6) + 1 for c in range(GRID)])

    # ---- lay out, then fill in addresses
    dry = starts is None
    ends = {}
    if not dry:
        for name, bank in (("spr", spr), ("scn", scn), ("pick", pick)):
            ends[name] = bank.place(starts[name])
        for i, (it, at) in enumerate(sprcols):
            t_cl["bytes"][i] = (it["addr"] + at) & 0xFF
            t_ch["bytes"][i] = (it["addr"] + at) >> 8
        base = slots_it["addr"]
        for pg, p in enumerate(pages):
            for c in range(GRID):
                k = p["first"] + c
                a = base
                if c < p["count"]:
                    it = items[k]
                    s = it.get("sprite") or by_id[it["icon"]]
                    a = base + 16 * slot_of[tuple(list(reversed(s["rows"][0])) + [0] * (16 - s["height"]))]
                t_pl["bytes"][pg * GRID + c] = a & 0xFF
                t_ph["bytes"][pg * GRID + c] = a >> 8
        for k, f in enumerate(frames_pf):
            for j, it in enumerate(f):
                t_fr[f"FrP{j}L"]["bytes"][k] = it["addr"] & 0xFF
                t_fr[f"FrP{j}H"]["bytes"][k] = it["addr"] >> 8
        for k, it in enumerate(colv):
            t_colvl["bytes"][k] = it["addr"] & 0xFF
            t_colvh["bytes"][k] = it["addr"] >> 8
        for k, (a, b) in enumerate(pr_pics):
            if a is None:
                continue
            t_pr["PrAL"]["bytes"][k] = a["addr"] & 0xFF
            t_pr["PrAH"]["bytes"][k] = a["addr"] >> 8
            t_pr["PrBL"]["bytes"][k] = b["addr"] & 0xFF
            t_pr["PrBH"]["bytes"][k] = b["addr"] >> 8
        for k, it in enumerate(prof_items):
            t_profl["bytes"][k] = it["addr"] & 0xFF
            t_profh["bytes"][k] = it["addr"] >> 8
        for k, it in enumerate(name_items):
            t_nl["bytes"][k] = it["addr"] & 0xFF
            t_nh["bytes"][k] = it["addr"] >> 8

    # the lines of text songc adds, in order (CL_ numbers)
    heads = []
    for p in pages:
        if p["head"] not in heads:
            heads.append(p["head"])
    lines = [("PICTURE", "PICTURE"), ("FIRECHOOSE", "FIRE TO PICK"), ("OPTTILE", None), ("OPTBIG", None)]
    nfixed = len(lines)
    lines += [(f"HEAD{k}", h) for k, h in enumerate(heads)]

    def finish(const_base):
        """const_base: songc's CL_ number of the first line above. Fills
        PageHead and writes the files."""
        for it in pick.items:
            if it["label"] == "PageHead":
                it["bytes"] = [const_base + nfixed + heads.index(p["head"]) for p in pages]
        spr.write(os.path.join(outdir, "sprdata.inc"), dry,
                  [f"{len(shown)} sprites ({len(slots) - 1} frames in slots) and {len(icons)} icons"])
        scn.write(os.path.join(outdir, "scndata.inc"), dry,
                  [f"{nsc} scenes, {NMAZES} mazes, the patterns"])
        pick.write(os.path.join(outdir, "pickdata.inc"), dry,
                   [f"{len(items)} items on {len(pages)} pages"])

    cfg = ["", "; pictures (tools/picc.py)",
           f"NSCENES    = {nsc}", f"FIRSTPAT   = {first_pat}", f"FIRSTSPR   = {first_spr}",
           f"NITEMS     = {len(items)}", f"NPAGES     = {len(pages)}",
           f"CYCPICS    = {first_spr - 2}", f"CYCSPR     = {ncyc_spr}",
           f"CYCSTEP    = {cyc_step}", f"NCYCLE     = {first_spr - 2 + ncyc_spr}",
           f"NPARADES   = {len(vol['parades'])}", f"NSPRITES   = {len(shown)}",
           "PAT_RAINBOW = 0", "PAT_OUT    = 1", "PAT_IN     = 2", "PAT_PULSE  = 3",
           "PAT_FLASH  = 4", "PAT_MAZE   = 5",
           f"MAZE_LEVELS = {MAZE_LEVELS}", f"NMAZES     = {NMAZES}",
           "PATSKY     = $00", "MAZESKY    = $00",
           "GRIDCOL0   = $0E", "GRIDCOL1   = $1C", "CURSORCOL  = $1E"]
    sizes = {name: sum(len(i["bytes"]) for i in b.items) for name, b in
             (("spr", spr), ("scn", scn), ("pick", pick))}
    meta = {"items": [{"name": it["name"], "kind": it["kind"], "icon": it["icon"]} for it in items],
            "pages": pages, "first_pat": first_pat, "first_spr": first_spr, "nscenes": nsc,
            "parades": [{k: p[k] for k in ("a", "b", "na", "nb", "gap", "speed")} for p in vol["parades"]],
            "sprites": [s["id"] for s in shown], "slots": len(slots), "sizes": sizes,
            "scenes": [sc["id"] for sc in scenes],
            "cycle": list(range(2, first_spr)) +
                     [(first_spr + k * cyc_step) | (0x80 if k & 1 else 0) for k in range(ncyc_spr)]}
    return {"cfg": cfg, "lines": lines, "finish": finish, "ends": ends, "meta": meta,
            "big": big}


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("volume")
    ap.add_argument("-o", "--out", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    r = compile_pictures(args.volume, args.out, None)
    r["finish"](20)
    print(r["meta"]["sizes"], len(r["meta"]["items"]), "items")


if __name__ == "__main__":
    main()
