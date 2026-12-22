#!/usr/bin/env python3
"""mix: a cartridge of songs chosen from any of the volumes.

The "Build your own" page (site/mix.html) runs this in the browser, with
Python compiled to WebAssembly (Pyodide), on the same song, scene and
sprite files as the volumes. It runs here too:

  python3 tools/mix.py --name "MY SONGS" --pictures campfire \\
      "campfire:Home on the Range" "hymns:Abide with Me"
                             -> build/mix/two-voices-mix.bin
  python3 tools/mix.py --kit -> site/mix/kit.zip (the files the page
                                builds from) and site/mix/songs.json
                                (the list of songs it offers)

A cartridge holds 1 to 9 songs. Its pictures (scenes, parade, chooser)
come whole from one volume, with that volume's colours.
"""
import argparse
import contextlib
import copy
import glob
import io
import json
import os
import shutil
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import songc  # noqa: E402
import build  # noqa: E402

# The volumes in the order of the site's tabs, with the names it uses.
VOLUMES = [
    ("christmas", "Christmas"), ("sea-shanties", "Sea Shanties"),
    ("birthday-party", "Party Songs"), ("nursery-rhymes", "Nursery"),
    ("marching", "Marching"), ("music-hall", "Music Hall"),
    ("around-the-world", "Around the World"), ("campfire", "Campfire"),
    ("hymns", "Hymns and Spirituals"), ("originals", "Originals"),
    ("lullabies", "Lullabies"), ("bush-songs", "Australian Bush Songs"),
    ("classics", "Popular Classics"),
]
MAX_SONGS = 9
KIT_TOOLS = ["build.py", "songc.py", "picc.py", "spritec.py", "asm2600.py", "m6502.py", "mix.py"]

_parsed = {}


class MixError(Exception):
    """A problem with the choice, in words for the person choosing."""


def volume(vid):
    if vid not in dict(VOLUMES):
        raise MixError(f"there is no volume '{vid}'")
    if vid not in _parsed:
        _parsed[vid] = songc.parse_file(os.path.join(ROOT, "songs", f"{vid}.txt"))
    return _parsed[vid]


def name_width(text):
    """Width in pixels of a line in the cartridge's narrow font, or None
    if a letter is not in the font."""
    w = 0
    for i, ch in enumerate(text):
        g = songc.NARROW.get(ch)
        if g is None:
            return None
        w += len(g[0]) + (1 if i else 0)
    return w


def make_volume(name, picks, pictures):
    """picks: [(volume id, song title)]. Returns a volume as
    songc.parse_file gives it."""
    name = " ".join(name.upper().split()) or "MY SONGS"
    width = name_width(name)
    if width is None:
        bad = sorted({c for c in name if c not in songc.NARROW})
        raise MixError("the cartridge's name can only use the letters A to Z, the digits and "
                       f"' , . ! ? - (not {' '.join(bad)})")
    if width > songc.MAX_LINE_PX:
        raise MixError("the cartridge's name is too long for the title screen: make it shorter")
    if not 1 <= len(picks) <= MAX_SONGS:
        raise MixError(f"a cartridge holds 1 to {MAX_SONGS} songs")
    titles = set()
    songs = []
    for vid, title in picks:
        found = [s for s in volume(vid)["songs"] if s["title"] == title]
        if not found:
            raise MixError(f"{dict(VOLUMES)[vid]} has no song called '{title}'")
        if title in titles:
            raise MixError(f"'{title}' is chosen twice")
        titles.add(title)
        songs.append(copy.deepcopy(found[0]))
    look = volume(pictures)
    return {"name": name, "colours": dict(look["colours"]), "picture": [], "songs": songs}


def build_mix(name, picks, pictures, out=None, use_dasm=None):
    """Build the cartridge. Returns (rom bytes, report text). Raises
    MixError with a message for the person choosing."""
    vol = make_volume(name, picks, pictures)
    out = out or os.path.join(ROOT, "build", "mix", "two-voices-mix.bin")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            build.build("mix", use_dasm, None, vol=vol, pictures=pictures, out=out)
    except SystemExit as e:
        msg = str(e)
        # out of room for the words, or the per-verse tables run the
        # program bank into its end (the vectors at $FFFC)
        if ("need about" in msg or "logic bank is full" in msg or "overlapping code at $FF" in msg
                or "Origin Reverse-indexed" in msg):
            raise MixError("these songs need more room than a cartridge has: take one out, "
                           "or swap a long one for a shorter one") from None
        raise MixError("the cartridge could not be built: " + msg) from None
    work = os.path.join(ROOT, "build", "mix")
    with open(os.path.join(work, "songs.txt"), "w", encoding="utf-8") as fh:
        fh.write(song_file(vol["name"], picks, pictures))
    report = open(os.path.join(work, "report.md")).read()
    return open(out, "rb").read(), report


def song_block(vid, title):
    """The song's lines as its volume's file has them."""
    lines = open(os.path.join(ROOT, "songs", f"{vid}.txt"), encoding="utf-8").read().split("\n")
    start = lines.index(f"song: {title}")
    end = start + 1
    while end < len(lines) and not lines[end].startswith("song:"):
        end += 1
    block = lines[start:end]
    while block and (not block[-1].strip() or block[-1].startswith("#")):
        block.pop()
    return block


def song_file(name, picks, pictures):
    """A record of what the cartridge holds, in the song file format: each
    song as its own volume's file has it (tools/test_rom.py counts the
    verses from it). The build does not read it."""
    look = volume(pictures)["colours"]
    out = [f"# Two Voices: {name}, built by tools/mix.py from songs on other volumes.",
           f"# The pictures and colours are {dict(VOLUMES)[pictures]}'s.", "",
           f"volume: {name}"]
    out += [f"{k}: ${v:02X}" for k, v in look.items()
            if k != "volume" and v != songc.DEFAULT_COLOURS.get(k)]
    for vid, title in picks:
        out += ["", "", f"# from {dict(VOLUMES)[vid]} (songs/{vid}.txt)"] + song_block(vid, title)
    return "\n".join(out) + "\n"


def catalogue():
    """The songs on offer, with what the page needs to show them."""
    vols = []
    for vid, label in VOLUMES:
        v = volume(vid)
        songs = []
        for s in v["songs"]:
            words = not (len(s["verses"]) == 1 and s["verses"][0]["text"].strip().lower() == "none")
            songs.append({"title": s["title"], "verses": len(s["verses"]) if words else 0,
                          "round": bool(s.get("round"))})
        vols.append({"id": vid, "name": label, "cart": v["name"], "songs": songs})
    widths = {ch: len(g[0]) for ch, g in songc.NARROW.items()}
    return {"volumes": vols, "max_songs": MAX_SONGS, "name_px": songc.MAX_LINE_PX, "font": widths}


def measure():
    """How much room each song takes, for the page's estimate of how full a
    cartridge is. Every cartridge has some fixed text (FIXED bytes); each
    song adds its words, music and tables (its "bytes"), and its own rows
    in the program bank's tables, which take room from the words. Measured
    by building each song alone, and two songs that share no words to find
    the fixed part. The music must also fit in one bank: its room too."""
    def one(picks, pictures="campfire"):
        build_mix("MEASURE", picks, pictures)
        work = os.path.join(ROOT, "build", "mix")
        meta = json.load(open(os.path.join(work, "meta.json")))
        lay = json.load(open(os.path.join(work, "symbols.json")))["layout"]["F4"]
        return meta["data_bytes"], meta["music_bytes"], sum(e - s for s, e in lay), lay
    a, b = ("classics", "Ode to Joy"), ("hymns", "Abide with Me")
    da, _, ra, lay = one([a])
    db, _, rb, _ = one([b])
    dab, _, rab, _ = one([a, b])
    fixed = da + db - dab
    room0 = ra + rb - rab              # the room with no song's tables
    songs = {}
    for vid, _ in VOLUMES:
        for s in volume(vid)["songs"]:
            d, m, r, _ = one([(vid, s["title"])])
            songs[(vid, s["title"])] = {"bytes": d - fixed + room0 - r, "music": m}
    rooms = {vid: one([a], vid)[2] + room0 - ra for vid, _ in VOLUMES}
    music_room = lay[-2][1] - lay[-2][0]
    return {"fixed": fixed, "rooms": rooms, "music_room": music_room, "songs": songs}


def make_kit(outdir):
    """The files the page unpacks into the browser's Python, and the list of songs."""
    os.makedirs(outdir, exist_ok=True)
    files = [os.path.join("tools", f) for f in KIT_TOOLS]
    for pat in ("src/*.asm", "src/*.inc", "sprites/*.txt"):
        files += sorted(os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, pat)))
    for vid, _ in VOLUMES:
        files += [f"songs/{vid}.txt", f"scenes/{vid}.txt"]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            # a fixed date, so the zip only changes when a file does
            info = zipfile.ZipInfo(f, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, open(os.path.join(ROOT, f), "rb").read())
    open(os.path.join(outdir, "kit.zip"), "wb").write(buf.getvalue())
    cat = catalogue()
    sizes = measure()
    for v in cat["volumes"]:
        for s in v["songs"]:
            s.update(sizes["songs"][(v["id"], s["title"])])
    cat["room"] = {"fixed": sizes["fixed"], "pictures": sizes["rooms"], "music": sizes["music_room"]}
    with open(os.path.join(outdir, "songs.json"), "w") as fh:
        json.dump(cat, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print(f"{outdir}: kit.zip ({len(buf.getvalue())} bytes, {len(files)} files) and songs.json")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("songs", nargs="*", help="volume:title, e.g. 'campfire:Home on the Range'")
    ap.add_argument("--name", default="MY SONGS", help="the name on the title screen")
    ap.add_argument("--pictures", default="campfire", help="the volume whose pictures to use")
    ap.add_argument("--out", help="where to write the ROM")
    ap.add_argument("--asm2600", action="store_true", help="use the Python assembler, as the page does")
    ap.add_argument("--kit", action="store_true", help="write site/mix/kit.zip and songs.json")
    args = ap.parse_args()
    if args.kit:
        make_kit(os.path.join(ROOT, "site", "mix"))
        return
    picks = []
    for s in args.songs:
        vid, sep, title = s.partition(":")
        if not sep:
            sys.exit(f"mix: '{s}' should be volume:title")
        picks.append((vid, title))
    try:
        rom, report = build_mix(args.name, picks, args.pictures, args.out,
                                False if args.asm2600 else None)
    except MixError as e:
        sys.exit("mix: " + str(e))
    print(report)


if __name__ == "__main__":
    main()
