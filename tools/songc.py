#!/usr/bin/env python3
"""songc: compile a Two Voices volume (songs/<volume>.txt) into cartridge data.

The volume's pictures are in scenes/<volume>.txt (tools/picc.py); the
song file's old picture: block, if any, is read and ignored.

For each song it fits the tune to the TIA's pitches (the tuning search from
version 1: transposition, global detune and bass octave), matches the words'
syllables to the melody's notes, renders every line of text to a 48-pixel
picture, sorts the notes into three lanes for PLAY, and lays the data out in
the cartridge's banks.

Outputs (all in the output folder):
  config.inc   constants for every bank: bank scheme, colours, fixed lines
  music.inc    the logic bank's data: tunes and per-song tables
  shared.inc   bank 0's data: big digits, the fixed lines' table
  bank<N>.inc  the words and text pictures in display bank N
  meta.json    what the tests need to know
  report.md    tuning and words report

Usage (tools/build.py runs it twice: a dry run to measure the program, then
for real with the free space in each bank):
  python3 tools/songc.py songs/christmas.txt -o build/christmas
"""
import argparse
import bisect
import json
import math
import os
import re
import sys

# --------------------------------------------------------------------- layout
# Addresses in every 4K bank ($F000-$FFFF as the processor sees it).
DATA_END = 0xFFF4            # $FFF4-$FFFB switch banks in 32K (F4), $FFF6-$FFF9 in 16K,
                             # $FFF8-$FFF9 in 8K; $FFFC-$FFFF the start vectors
DRY_ADDR = 0xF800            # a dry run's stand-in address for every piece of data
DRY_SHARED = 0xFC00          # and for the shared data
DRY_MUSIC = 0xF000           # and for the music, which can fill most of a bank
LINE_BYTES = 30              # 6 columns x 5 rows
# Bank-switching schemes, smallest first: the build takes the first that fits.
SCHEMES = ("F4",)                            # 32K: the pictures need its banks
SCHEME_OF = {2: "F8", 4: "F6", 8: "F4"}
MAX_LINE_PX = 48

# ----------------------------------------------------------------- TIA tuning
TIA_CLK = 3579545.0 / 114.0
MODE_DIV = {4: 2, 12: 6, 6: 31, 1: 15}
LEAD_MODES = (4, 12)
BASS_MODES = (6, 12)
LEAD_RANGE = (150.0, 1200.0)
BASS_RANGE = (50.0, 270.0)

DUR = {"w": 16, "h": 8, "q": 4, "e": 2, "s": 1}
NOTE_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
TOKEN = re.compile(r"^(?:(R)|([A-G])([#b]?)(-?\d))([whqes])(\.?)((?:~[whqes]\.?)*)([+-]?)$")
TIE = re.compile(r"~([whqes])(\.?)")
BARTIE = re.compile(r"^~([whqes])(\.?)$")
CHORD = re.compile(r"^([A-G])([#b]?)[^:]*(?::(\d+))?$")

# --------------------------------------------------------------------- fonts
# The narrow font: 5 rows, most letters 3 pixels wide, M and W 5, N 4, I 1.
# Letters are 1 pixel apart, words 3.
NARROW = {
    "A": [".#.", "#.#", "###", "#.#", "#.#"],
    "B": ["##.", "#.#", "##.", "#.#", "##."],
    "C": [".##", "#..", "#..", "#..", ".##"],
    "D": ["##.", "#.#", "#.#", "#.#", "##."],
    "E": ["###", "#..", "##.", "#..", "###"],
    "F": ["###", "#..", "##.", "#..", "#.."],
    "G": [".##", "#..", "#.#", "#.#", ".##"],
    "H": ["#.#", "#.#", "###", "#.#", "#.#"],
    "I": ["#", "#", "#", "#", "#"],
    "J": ["..#", "..#", "..#", "#.#", ".#."],
    "K": ["#.#", "#.#", "##.", "#.#", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "###"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"],
    "N": ["#..#", "##.#", "#.##", "#..#", "#..#"],
    "O": [".#.", "#.#", "#.#", "#.#", ".#."],
    "P": ["##.", "#.#", "##.", "#..", "#.."],
    "Q": [".#.", "#.#", "#.#", "##.", ".##"],
    "R": ["##.", "#.#", "##.", "#.#", "#.#"],
    "S": [".##", "#..", ".#.", "..#", "##."],
    "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"],
    "V": ["#.#", "#.#", "#.#", "#.#", ".#."],
    "W": ["#...#", "#...#", "#.#.#", "##.##", "#...#"],
    "X": ["#.#", "#.#", ".#.", "#.#", "#.#"],
    "Y": ["#.#", "#.#", ".#.", ".#.", ".#."],
    "Z": ["###", "..#", ".#.", "#..", "###"],
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "1": [".#", "##", ".#", ".#", ".#"],
    "2": ["##.", "..#", ".#.", "#..", "###"],
    "3": ["##.", "..#", ".#.", "..#", "##."],
    "4": ["#.#", "#.#", "###", "..#", "..#"],
    "5": ["###", "#..", "##.", "..#", "##."],
    "6": [".##", "#..", "###", "#.#", "###"],
    "7": ["###", "..#", ".#.", ".#.", ".#."],
    "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "##."],
    "'": ["#", "#", ".", ".", "."],
    ",": [".", ".", ".", "#", "#"],
    ".": [".", ".", ".", ".", "#"],
    "!": ["#", "#", "#", ".", "#"],
    "?": ["##.", "..#", ".#.", "...", ".#."],
    "-": ["...", "...", "###", "...", "..."],
    "<": ["..#", ".#.", "#..", ".#.", "..#"],
    "*": [".##", ".#.", ".#.", "##.", "##."],     # a note: tunes without words
    ">": ["#..", ".#.", "..#", ".#.", "#.."],
    " ": ["."] * 5,
}

# Big digits for numbers the cartridge works out as it runs (the score).
# Each is one 8-pixel column of the 48-pixel line.
WIDE = {
    "0": [".####.", "##..##", "##..##", "##..##", ".####."],
    "1": ["..##..", ".###..", "..##..", "..##..", ".####."],
    "2": ["#####.", "....##", ".####.", "##....", "######"],
    "3": ["#####.", "....##", "..###.", "....##", "#####."],
    "4": ["##..##", "##..##", "######", "....##", "....##"],
    "5": ["######", "##....", "#####.", "....##", "#####."],
    "6": [".####.", "##....", "#####.", "##..##", ".####."],
    "7": ["######", "....##", "...##.", "..##..", "..##.."],
    "8": [".####.", "##..##", ".####.", "##..##", ".####."],
    "9": [".####.", "##..##", ".#####", "....##", ".####."],
    " ": ["......"] * 5,
    "%": ["##..##", "##.##.", "..##..", ".##.##", "##..##"],
}
WIDE_ORDER = list("0123456789 %")

COLOURS = {
    "lights": 0xFF, "yellow": 0x1E, "gold": 0x1A, "green": 0xC4, "darkgreen": 0xC2,
    "brown": 0xF2, "white": 0x0E, "snow": 0x0C, "grey": 0x08, "red": 0x44,
    "blue": 0x86, "sea": 0x84, "lightblue": 0x9A, "sail": 0x0C, "wood": 0xF4,
    "orange": 0x2A,
}

DEFAULT_COLOURS = {
    "sky": 0x80, "ball": 0x1E, "words": 0x0E, "next": 0x06, "dim": 0x04,
    "title": 0x0E, "number": 0x1C, "mode": 0x1E, "hint": 0x08, "series": 0x0E,
    "volume": 0x1E, "score": 0x1E, "notes": 0x1C, "hitline": 0x0E,
    "catch": 0x86, "flash": 0x4E,
}

LIGHTS = [0x46, 0x1C, 0x86, 0x0E, 0x56, 0xAA, 0x38, 0xDA]


def fail(msg):
    sys.exit("songc: " + msg)


# ------------------------------------------------------------------- parsing

def parse_colour(text, where):
    t = text.strip().lower()
    if t in COLOURS:
        return COLOURS[t]
    m = re.fullmatch(r"\$([0-9a-f]{1,2})", t)
    if m:
        return int(m.group(1), 16)
    fail(f"{where}: unknown colour '{text}'")


def parse_file(path):
    vol = {"name": None, "colours": dict(DEFAULT_COLOURS), "picture": [], "songs": []}
    cur, section = None, None
    for lineno, raw in enumerate(open(path, encoding="utf-8"), 1):
        line = raw.rstrip("\n")
        # "#" starts a comment at the start of a line or after a space,
        # so sharps like F#4 survive.
        line = re.split(r"(?:^|\s)#(?:\s|$)", line + " ", maxsplit=1)[0].rstrip()
        if not line.strip():
            continue
        s = line.strip()
        indented = line[0] in " \t"
        key, _, val = s.partition(":")
        key = key.strip().lower()
        where = f"line {lineno}"
        if not indented and key == "song":
            cur = {"title": val.strip(), "melody": "", "chords": "", "verses": [],
                   "line": lineno, "source": "", "title_lines": None}
            vol["songs"].append(cur)
            section = None
        elif not indented and cur is None:
            if key == "volume":
                vol["name"] = val.strip()
            elif key == "picture":
                section = "picture"
            elif key in DEFAULT_COLOURS:
                vol["colours"][key] = parse_colour(val, where)
            else:
                fail(f"{where}: unexpected '{s}' before the first song")
        elif indented and section == "picture" and cur is None:
            parts = s.split()
            if len(parts) != 2 or not re.fullmatch(r"[.#]{20}", parts[0]):
                fail(f"{where}: a picture row is 20 characters of . and # then a colour")
            vol["picture"].append((parts[0], parse_colour(parts[1], where)))
        elif cur is None:
            fail(f"{where}: unexpected '{s}'")
        elif s == "end" and not indented:
            cur, section = None, None
        elif not indented and key in ("time", "tempo", "source", "tune", "round", "transpose"):
            cur[key] = val.strip()
            section = "source" if key == "source" else None
        elif indented and section == "source":
            cur["source"] += " " + s
        elif not indented and key == "title":
            cur["title_lines"] = [t.strip() for t in val.split("/")]
            section = None
        elif not indented and key in ("melody", "chords") and cur["verses"]:
            # after a verse's words: a tune of the verse's own (the same
            # pitches with notes split or joined to fit its words)
            section = "v" + key
            cur["verses"][-1][key] = cur["verses"][-1].get(key, "") + " " + val
        elif not indented and key in ("melody", "chords"):
            section = key
            cur[section] += " " + val
        elif not indented and key in ("words", "verse"):
            section = "words"
            cur["verses"].append({"text": val, "line": lineno})
        elif indented and section == "words":
            cur["verses"][-1]["text"] += " " + s
        elif indented and section in ("melody", "chords"):
            cur[section] += " " + s
        elif indented and section in ("vmelody", "vchords"):
            cur["verses"][-1][section[1:]] += " " + s
        else:
            fail(f"{where}: unexpected '{s}'")
    if not vol["name"]:
        fail("the file needs a 'volume:' line")
    if not vol["songs"]:
        fail("no songs")
    by_title = {s["title"]: s for s in vol["songs"]}
    for s in vol["songs"]:
        if s.get("tune"):
            src = by_title.get(s["tune"])
            if not src:
                fail(f"{s['title']}: tune '{s['tune']}' is not a song in this file")
            for k in ("melody", "chords", "time", "tempo"):
                s[k] = src[k]
            s.setdefault("transpose", src.get("transpose"))
        for k in ("time", "tempo"):
            if not s.get(k):
                fail(f"{s['title']}: missing '{k}:'")
        if not s["verses"]:
            fail(f"{s['title']}: no words")
        if not s["source"]:
            fail(f"{s['title']}: say where the tune and words come from with 'source:'")
    return vol


def bar_units(time_sig):
    num, den = (int(x) for x in time_sig.split("/"))
    unit_per_beat = {4: 4, 8: 2}[den]
    return num * unit_per_beat, unit_per_beat


def parse_melody(song):
    full, _ = bar_units(song["time"])
    bars = [b.split() for b in song["melody"].split("|")]
    bars = [b for b in bars if b]
    notes, bar_lens = [], []
    for i, bar in enumerate(bars):
        total = 0
        for j, tok in enumerate(bar):
            # "~q" at the start of a bar ties the note before over the bar
            # line: it carries on, with no new note and no syllable.
            m = BARTIE.match(tok)
            if m and j == 0 and notes:
                d, dot = m.groups()
                if dot and DUR[d] == 1:
                    fail(f"{song['title']}: dotted sixteenth not supported")
                units = DUR[d] * 3 // 2 if dot else DUR[d]
                notes[-1]["units"] += units
                total += units
                continue
            m = TOKEN.match(tok)
            if not m:
                fail(f"{song['title']}: bad note '{tok}' in bar {i + 1}")
            rest, name, acc, octv, d, dot, ties, lean = m.groups()
            if rest and lean:
                fail(f"{song['title']}: a rest cannot be sharp or flat: '{tok}' in bar {i + 1}")
            units = 0
            for d, dot in [(d, dot)] + TIE.findall(ties):
                if dot and DUR[d] == 1:
                    fail(f"{song['title']}: dotted sixteenth not supported")
                units += DUR[d] * 3 // 2 if dot else DUR[d]
            midi = None
            if not rest:
                midi = 12 * (int(octv) + 1) + NOTE_PC[name] + {"#": 1, "b": -1, "": 0}[acc]
            notes.append({"midi": midi, "units": units, "bar": i + 1, "pos": j + 1, "tok": tok,
                          "lean": lean or None})
            total += units
        bar_lens.append(total)
        first, last = i == 0, i == len(bars) - 1
        if total != full and not ((first and total < full) or (last and total < full)):
            fail(f"{song['title']}: bar {i + 1} has {total} sixteenths, expected {full}")
    return notes, bar_lens


def place_bass(pc):
    return 41 + ((pc - 41) % 12)


def slice_events(events, start, end):
    """The part of a list of (midi, units) between two unit counts."""
    out, pos = [], 0
    for m, u in events:
        a, b = max(pos, start), min(pos + u, end)
        if a < b:
            out.append((m, b - a))
        pos += u
    return out


def round_bass(mel, bass, bar_lens, bars, prev, title):
    """The second voice of a round: the tune an octave down, coming in
    'bars' bars after the first. In the first verse the chords' bass plays
    until it comes in; in later verses (prev given) the second voice is
    still finishing the verse before."""
    if not 1 <= bars < len(bar_lens):
        fail(f"{title}: round: needs a number of bars shorter than the tune")
    lag = sum(bar_lens[:bars])
    total = sum(u for _, u in mel)
    low = [(None if m is None else m - 12, u) for m, u in mel]
    if prev is None:
        head = slice_events(bass, 0, lag)
    else:
        prev_low = [(None if m is None else m - 12, u) for m, u in prev]
        n = sum(u for _, u in prev_low)
        head = slice_events(prev_low, n - lag, n)
    return head + slice_events(low, 0, total - lag)


def parse_chords(song, bar_lens):
    full, upb = bar_units(song["time"])
    bars = [b.split() for b in song["chords"].split("|")]
    bars = [b for b in bars if b]
    if len(bars) != len(bar_lens):
        fail(f"{song['title']}: {len(bars)} chord bars but {len(bar_lens)} melody bars")
    out = []
    for i, (bar, length) in enumerate(zip(bars, bar_lens)):
        last = i == len(bars) - 1
        if bar == ["-"]:
            out.append((None, length))
            continue
        segs = []
        for tok in bar:
            m = CHORD.match(tok)
            if not m:
                fail(f"{song['title']}: bad chord '{tok}' in bar {i + 1}")
            name, acc, beats = m.groups()
            pc = NOTE_PC[name] + {"#": 1, "b": -1, "": 0}[acc]
            segs.append([pc, int(beats) * upb if beats else None])
        unset = [s for s in segs if s[1] is None]
        fixed = sum(s[1] for s in segs if s[1] is not None)
        if unset:
            share, rem = divmod(length - fixed, len(unset))
            if rem:
                fail(f"{song['title']}: bar {i + 1} chords do not split evenly; use Name:beats")
            for s in unset:
                s[1] = share
        if sum(s[1] for s in segs) != length:
            fail(f"{song['title']}: bar {i + 1} chord lengths do not fill the bar")
        for pc, units in segs:
            root = place_bass(pc)
            fifth = root + 7 if root + 7 <= 55 else root - 5
            if len(segs) == 1 and not last and length == full:
                first = {16: 8, 12: 8 if upb == 4 else 6, 8: 4, 6: 4}[full]
                out.append((root, first))
                out.append((fifth, length - first))
            else:
                out.append((root, units))
    return out


# ----------------------------------------------------------------- tuning

def tone_list(modes):
    tones = []
    for mode in modes:
        for n in range(32):
            f = TIA_CLK / (MODE_DIV[mode] * (n + 1))
            tones.append((1200 * math.log2(f), mode, n, f))
    tones.sort()
    return tones


def nearest(tones, keys, cents):
    i = bisect.bisect_left(keys, cents)
    best = None
    for j in (i - 1, i):
        if 0 <= j < len(tones):
            err = tones[j][0] - cents
            if best is None or abs(err) < abs(best[0]):
                best = (err, tones[j])
    return best


def beside(tones, keys, cents, lean):
    """The tone just above a pitch ("+") or just below it ("-"), when a note
    asks for one with a mark; the nearest when it does not."""
    i = bisect.bisect_left(keys, cents) - (lean == "-")
    if lean is None or not 0 <= i < len(tones):
        return nearest(tones, keys, cents)
    return tones[i][0] - cents, tones[i]


def parse_transpose(song):
    """'transpose: +2' fixes the key; without it the search chooses."""
    t = song.get("transpose")
    if t is None:
        return None
    if not re.fullmatch(r"[+-]?\d{1,2}", t) or not -12 <= int(t) <= 12:
        fail(f"{song['title']}: transpose: takes a whole number of semitones, -12 to +12")
    return int(t)


def midi_cents(m):
    f = 440.0 * 2 ** ((m - 69) / 12)
    return 1200 * math.log2(f), f


def optimise(mel, bass, bass_modes=BASS_MODES, bass_range=BASS_RANGE,
             transpose=None, leans=None):
    """transpose fixes the key. leans has a mark or None for each melody
    entry; the search does not look at them, so marking a note never changes
    the song's key or detune."""
    lead_t, bass_t = tone_list(LEAD_MODES), tone_list(bass_modes)
    lead_k, bass_k = [t[0] for t in lead_t], [t[0] for t in bass_t]
    mel_p = [m for m, _ in mel if m is not None]
    bass_p = [m for m, _ in bass if m is not None]
    best = None
    for t in range(-12, 13) if transpose is None else [transpose]:
        if not all(LEAD_RANGE[0] <= midi_cents(m + t)[1] <= LEAD_RANGE[1] for m in mel_p):
            continue
        for b in (-12, 0, 12):
            if not all(bass_range[0] <= midi_cents(m + t + b)[1] <= bass_range[1] for m in bass_p):
                continue
            for d in range(-50, 51, 2):
                em = [nearest(lead_t, lead_k, midi_cents(m + t)[0] + d)[0] for m in mel_p]
                eb = [nearest(bass_t, bass_k, midi_cents(m + t + b)[0] + d)[0] for m in bass_p]
                am = sum(abs(e) for e in em) / len(em)
                ab = sum(abs(e) for e in eb) / len(eb)
                mm = max(abs(e) for e in em)
                cost = 2 * am + ab + 0.6 * mm + 0.2 * max([abs(e) for e in eb] or [0])
                # a melody note more than 50 cents out is a wrong note:
                # avoid it even at some cost to the average
                cost += 10 * max(0, mm - 50)
                if best is None or cost < best[0]:
                    best = (cost, t, b, d, am, max(abs(e) for e in em), ab, max(abs(e) for e in eb))
    if best is None:
        fail("no transposition fits the TIA ranges" if transpose is None else
             f"transpose: {transpose:+d} puts the song outside the TIA ranges")
    _, t, b, d, am, mm, ab, mb = best

    def assign(seq, shift, tones, keys, leans=None):
        out = []
        for (m, units), lean in zip(seq, leans or [None] * len(seq)):
            if m is None:
                out.append((None, units))
            else:
                _, tone = beside(tones, keys, midi_cents(m + shift)[0] + d, lean)
                out.append(((tone[1], tone[2]), units))
        return out

    if leans and any(leans):
        errs = [abs(beside(lead_t, lead_k, midi_cents(m + t)[0] + d, lean)[0])
                for (m, _), lean in zip(mel, leans) if m is not None]
        am, mm = sum(errs) / len(errs), max(errs)
    return {
        "transpose": t, "bass_octave": b, "detune": d,
        "mel_avg": am, "mel_max": mm, "bass_avg": ab, "bass_max": mb,
        "mel": assign(mel, t, lead_t, lead_k, leans),
        "bass": assign(bass, t + b, bass_t, bass_k),
    }


def to_events(seq, frames_per_unit, title):
    ev = []
    for tone, units in seq:
        fr = units * frames_per_unit
        if fr != int(fr):
            fail(f"{title}: tempo does not divide note lengths evenly")
        fr = int(fr)
        if tone is None and ev and ev[-1][1] is None:
            ev[-1][0] += fr
        else:
            ev.append([fr, tone])
    out = []
    for fr, tone in ev:
        while fr > 255:
            if tone is not None:
                fail(f"{title}: a note longer than 255 frames; lower the tempo value")
            out.append((255, None))
            fr -= 255
        out.append((fr, tone))
    return out


# --------------------------------------------------------------------- text

def glyph(ch, where):
    g = NARROW.get(ch)
    if g is None:
        fail(f"{where}: the font has no '{ch}'")
    return g


def render_line(text, where):
    """Render text centred in 48 pixels. Returns (rows, char x ranges)."""
    cols, spans = [], []
    for i, ch in enumerate(text):
        g = glyph(ch, where)
        if i:
            cols.append(0)                      # 1 pixel between letters
        start = len(cols)
        for x in range(len(g[0])):
            cols.append(sum(1 << r for r in range(5) if g[r][x] == "#"))
        spans.append((start, len(cols) - 1))
    width = len(cols)
    if width > MAX_LINE_PX:
        fail(f"{where}: '{text}' is {width} pixels wide; a line holds {MAX_LINE_PX} "
             f"(about 12 letters). Break it with /")
    left = (MAX_LINE_PX - width) // 2
    rows = [[0] * MAX_LINE_PX for _ in range(5)]
    for x, bits in enumerate(cols):
        for r in range(5):
            if bits >> r & 1:
                rows[r][left + x] = 1
    return rows, [(a + left, b + left) for a, b in spans]


def render_placed(parts, where):
    """Render several pieces of text, each centred on its own x."""
    rows = [[0] * MAX_LINE_PX for _ in range(5)]
    for text, centre in parts:
        r, spans = render_line(text, where)
        lo = min(a for a, _ in spans)
        hi = max(b for _, b in spans)
        shift = centre - (lo + hi + 1) // 2
        for y in range(5):
            for x in range(MAX_LINE_PX):
                if r[y][x]:
                    nx = x + shift
                    if not 0 <= nx < MAX_LINE_PX:
                        fail(f"{where}: '{text}' does not fit at x {centre}")
                    rows[y][nx] = 1
    return rows


def line_bytes(rows):
    """Six columns of five bytes, bottom row first (the kernel counts down)."""
    out = []
    for c in range(6):
        for r in range(4, -1, -1):
            b = 0
            for x in range(8):
                if rows[r][c * 8 + x]:
                    b |= 0x80 >> x
            out.append(b)
    return out


def wide_bytes(ch):
    g = WIDE[ch]
    out = []
    for r in range(4, -1, -1):
        b = 0
        for x, c in enumerate(g[r]):
            if c == "#":
                b |= 0x80 >> (x + 1)
        out.append(b)
    return out


# --------------------------------------------------------------------- words

def tune_words(notes, per_line=8):
    """'words: none' (a piece to play along to, with no words): a note sign
    for each note of the tune, eight to a line, a new line at a bar line
    where one falls near the end, so the ball hops from note to note."""
    bars = {}
    for n in notes:
        if n["midi"] is not None:
            bars[n["bar"]] = bars.get(n["bar"], 0) + 1
    out, on_line = [], 0
    for b in range(1, max(n["bar"] for n in notes) + 1):
        k = bars.get(b, 0)
        if b > 1:
            out.append("|")
        if on_line and on_line + k > per_line:
            out.append("/")
            on_line = 0
        for _ in range(k):
            if on_line == per_line:
                out.append("/")
                on_line = 0
            out.append("*")
            on_line += 1
    return " ".join(out)


def parse_words(song, vnum, text, notes, bar_lens):
    """Match syllables to the melody's notes.

    Returns a list of lines (each the text and its syllable spans) and one
    entry per melody note: (line index, syllable index on the line, hold).
    """
    title = song["title"]
    where = f"{title}, verse {vnum}"
    toks = text.replace("/", " / ").split()
    lines = [[]]            # each: list of words; each word: list of syllables
    marks = []              # positions (in the note sequence) of bar marks
    seq = []                # per note: (line, word, syllable, hold)

    def hold():
        if not seq:
            fail(f"{where}: '_' holds the syllable before it, but nothing comes before")
        li, wi, si, _ = seq[-1]
        if li != len(lines) - 1:
            fail(f"{where}: a line cannot start with '_'; put the _ before the /")
        seq.append((li, wi, si, True))

    joining = False         # the token before ended in "+"
    for tok in toks:
        if tok == "/":
            if not lines[-1]:
                fail(f"{where}: an empty line (two / together)")
            if joining:
                fail(f"{where}: a '+' cannot join across a /")
            lines.append([])
            continue
        # A word: syllables joined by "-". A "|" before a syllable marks a
        # bar line there ("to-|night"); a syllable "_" holds the one before
        # ("Si-_-lent"). A token of only "|" or "_" stands alone.
        trail = len(tok) - len(tok.rstrip("|"))
        core = tok.rstrip("|")
        # A word that ends in "+" runs into the next word: its last syllable
        # and the next word's first are sung on one note, as when Italian
        # elides two vowels ("sa-je+ ad-do" sings "je ad" on one note).
        join_next = core.endswith("+") and len(core) > 1
        if join_next:
            core = core[:-1]
        # A word that ends in "-" carries on at the start of the next line;
        # the screen shows the hyphen ("Right-eous- / ness").
        split_word = core.endswith("-") and len(core) > 1
        if split_word:
            core = core[:-1]
        sylls = lines[-1][-1] if joining else []
        first = joining
        for part in core.split("-") if core else []:
            lead = len(part) - len(part.lstrip("|"))
            part = part.lstrip("|")
            marks.extend([len(seq)] * lead)
            if part == "_":
                if first:
                    fail(f"{where}: '{tok}' follows a '+', so it cannot start with '_'")
                hold()
            elif not part:
                fail(f"{where}: '{tok}' has an empty syllable")
            elif first:
                sylls[-1] += " " + part.upper()
                first = False
            else:
                if not sylls:
                    lines[-1].append(sylls)
                sylls.append(part.upper())
                seq.append((len(lines) - 1, len(lines[-1]) - 1, len(sylls) - 1, False))
        if split_word:
            if not sylls:
                fail(f"{where}: '{tok}' has nothing before its hyphen")
            sylls[-1] += "-"
        marks.extend([len(seq)] * trail)
        joining = join_next
    if joining:
        fail(f"{where}: the words end with a '+'")
    if not lines[-1]:
        lines.pop()

    note_idx = [i for i, n in enumerate(notes) if n["midi"] is not None]
    # optional bar marks: check each bar
    if marks:
        bars = len(bar_lens)
        if len(marks) != bars - 1:
            fail(f"{where}: {len(marks)} bar marks '|' but the tune has {bars} bars "
                 f"(mark every bar or none)")
        bounds = [0] + marks + [len(seq)]
        for b in range(bars):
            want = sum(1 for n in notes if n["bar"] == b + 1 and n["midi"] is not None)
            got = bounds[b + 1] - bounds[b]
            if want != got:
                words = " ".join(word_text(lines, seq[k]) for k in range(bounds[b], bounds[b + 1]))
                fail(f"{where}, bar {b + 1}: {want} notes but {got} syllables ({words or 'none'})")
    if len(seq) != len(note_idx):
        if len(seq) < len(note_idx):
            n = notes[note_idx[len(seq)]]
            fail(f"{where}: {len(note_idx)} notes but {len(seq)} syllables; "
                 f"the words run out at bar {n['bar']}, note {n['pos']} ({n['tok']})")
        n = notes[note_idx[-1]]
        extra = " ".join(word_text(lines, s) for s in seq[len(note_idx):])
        fail(f"{where}: {len(note_idx)} notes but {len(seq)} syllables; "
             f"after the last note (bar {n['bar']}) these are left over: {extra}")

    # render each line and find each syllable's centre
    out_lines = []
    for li, words in enumerate(lines):
        display = " ".join("".join(w) for w in words)
        rows, spans = render_line(display, f"{where}, line {li + 1}")
        centres = []
        pos = 0
        for wi, w in enumerate(words):
            for s in w:
                chars = range(pos, pos + len(s))
                letters = [c for c in chars if display[c].isalnum()] or list(chars)
                lo = min(spans[c][0] for c in letters)
                hi = max(spans[c][1] for c in letters)
                centres.append((wi, (lo + hi + 1) // 2))
                pos += len(s)
            pos += 1
        out_lines.append({"text": display, "rows": rows, "centres": centres, "words": words})
    per_note = []
    for li, wi, si, hold in seq:
        # syllable index on the line
        k = sum(len(w) for w in lines[li][:wi]) + si
        per_note.append({"line": li, "syll": k, "hold": hold,
                         "x": out_lines[li]["centres"][k][1]})
    return out_lines, per_note


def word_text(lines, entry):
    li, wi, si, hold = entry
    return "_" if hold else lines[li][wi][si]


# ------------------------------------------------------------------ compile

def compile_volume(vol, outdir, layout=None, pics=None):
    """Compile a volume. layout gives the free space in each bank:
    {"shared_org": address, "F4": [(start, end), ...]}. None means a dry
    run (see below). pics is tools/picc.py's result for the volume: the
    constants and lines of text the pictures need."""
    songs = vol["songs"]
    if not 1 <= len(songs) <= 9:
        fail("a volume holds 1 to 9 songs")
    compiled, tone_ids = [], {}
    for s in songs:
        # The song's tune, then any tune a verse has of its own. All of a
        # song's tunes share one key, detune and bass octave.
        # A round (round: <bars>) gives every verse a tune of its own, as
        # the second voice carries on from the verse before.
        tunes = []
        for vi, v in enumerate([None] + s["verses"]):
            if vi and "melody" not in v and not s.get("round"):
                continue
            src = s if not vi else {"title": f"{s['title']}, verse {vi}", "time": s["time"],
                                    "melody": v.get("melody", s["melody"]),
                                    "chords": v.get("chords", s["chords"])}
            notes, bar_lens = parse_melody(src)
            mel = [(n["midi"], n["units"]) for n in notes]
            bass = parse_chords(src, bar_lens)
            if s.get("round"):
                if not s["round"].strip().isdigit():
                    fail(f"{s['title']}: round: takes a number of bars")
                bass = round_bass(mel, bass, bar_lens, int(s["round"]),
                                  tunes[-1]["mel"] if tunes else None, src["title"])
            if sum(u for _, u in mel) != sum(u for _, u in bass):
                fail(f"{src['title']}: melody and bass lengths differ")
            tunes.append({"title": src["title"], "notes": notes, "bar_lens": bar_lens,
                          "mel": mel, "bass": bass, "verse": vi})
        # A round's second voice sings the tune, so it may use the lead's
        # pure tones and range as well as the bass's.
        rnd = bool(s.get("round"))
        res = optimise([x for t in tunes for x in t["mel"]], [x for t in tunes for x in t["bass"]],
                       BASS_MODES + LEAD_MODES if rnd else BASS_MODES,
                       (BASS_RANGE[0], LEAD_RANGE[1]) if rnd else BASS_RANGE,
                       parse_transpose(s), tuple(n["lean"] for t in tunes for n in t["notes"]))
        fpu = int(s["tempo"]) / 4.0
        mi = bi = 0
        for t in tunes:
            t["mel_tones"] = res["mel"][mi:mi + len(t["mel"])]
            t["bass_tones"] = res["bass"][bi:bi + len(t["bass"])]
            mi += len(t["mel"])
            bi += len(t["bass"])
            t["mel_ev"] = to_events(t["mel_tones"], fpu, t["title"])
            t["bass_ev"] = to_events(t["bass_tones"], fpu, t["title"])
            for ev in (t["mel_ev"], t["bass_ev"]):
                for _, tone in ev:
                    if tone is not None and tone not in tone_ids:
                        tone_ids[tone] = None
            # note start frames (melody, notes only)
            tt, starts = 0, []
            for fr, tone in t["mel_ev"]:
                if tone is not None:
                    starts.append(tt)
                tt += fr
            t["starts"] = starts
            t["length"] = tt
            for a, b in zip(starts, starts[1:]):
                if b - a < 4:
                    fail(f"{t['title']}: two melody notes start {b - a} frames apart; PLAY needs "
                         f"at least 4. Raise the tempo value")
        base = tunes[0]
        # PLAY plays the first verse, so its notes and lanes come from the
        # first verse's tune when it has one of its own
        play = next((t for t in tunes if t["verse"] == 1), base)
        res["song"] = s
        res["tunes"] = tunes
        res["notes"] = notes = play["notes"]
        res["bar_lens"] = bar_lens = base["bar_lens"]
        res["fpu"] = fpu
        res["starts"] = starts = play["starts"]
        res["length"] = play["length"]
        if len(starts) > 255:
            fail(f"{s['title']}: {len(starts)} notes; PLAY counts up to 255")
        # lanes by pitch within the song's range
        pitches = [n["midi"] for n in notes if n["midi"] is not None]
        lo, hi = min(pitches), max(pitches)
        span = max(1, hi - lo)
        lanes = []
        for p in pitches:
            f = (p - lo) / span
            lanes.append(0 if f < 1 / 3 else 1 if f < 2 / 3 else 2)
        res["lanes"] = lanes
        # preview: the pickup and two bars; intro: the pickup and four bars
        full, _ = bar_units(s["time"])
        pick = 1 if bar_lens[0] < full else 0
        res["preview"] = int(sum(bar_lens[:2 + pick]) * fpu)
        res["intro"] = int(sum(bar_lens[:4 + pick]) * fpu)
        # words, each verse to its own tune
        res["verses"] = []
        tune_of = {t["verse"]: t for t in tunes}
        for vi, v in enumerate(s["verses"]):
            t = tune_of.get(vi + 1, base)
            text = v["text"]
            if text.strip().lower() == "none":
                text = tune_words(t["notes"])
            lines, per_note = parse_words(s, vi + 1, text, t["notes"], t["bar_lens"])
            res["verses"].append({"lines": lines, "notes": per_note, "tune": t})
        compiled.append(res)

    ordered = sorted(tone_ids, key=lambda t: (t[0], t[1]))
    for i, t in enumerate(ordered, 1):
        tone_ids[t] = i
    if len(ordered) > 255:
        fail("too many distinct tones")

    # ------------------------------------------------------- text pictures
    texts = {}            # bytes tuple -> line record

    def add_text(rows, label):
        b = tuple(line_bytes(rows))
        if b not in texts:
            texts[b] = {"bytes": list(b), "labels": [label], "rows": rows}
        else:
            texts[b]["labels"].append(label)
        return b

    def add_plain(text, label):
        rows, _ = render_line(text.upper(), label)
        return add_text(rows, label)

    blank_key = add_text([[0] * 48 for _ in range(5)], "blank")
    consts = {}
    consts["BLANK"] = blank_key
    consts["SERIES"] = add_plain("TWO VOICES", "series name")
    consts["VOLUME"] = add_plain(vol["name"], "volume name")
    consts["PRESSFIRE"] = add_plain("PRESS FIRE", "press fire")
    # The title's row: the mode between arrows (left and right), and the
    # start screens' headings. In order, as the program picks them by
    # number (M_...).
    for name, text in (("MSING", "SING"), ("MPLAY", "PLAY"), ("MLISTEN", "LISTEN")):
        consts[name] = add_text(render_placed([("<", 3), (text, 24), (">", 45)], "mode"),
                                f"mode {text.lower()}")
    for name, text in (("HSING", "SING"), ("HPLAY", "PLAY"), ("HLISTEN", "LISTEN")):
        consts[name] = add_plain(text, f"heading {text.lower()}")
    consts["HEADER"] = add_text(render_placed([("HITS", 12), ("STREAK", 36)], "header"), "header")
    consts["NOTESHIT"] = add_plain("NOTES HIT", "notes hit")
    consts["OUTOF"] = add_plain("OUT OF", "out of")
    consts["SCORE"] = add_plain("SCORE", "score")
    consts["BEST"] = add_plain("BEST STREAK", "best streak")
    consts["FINISHED"] = add_plain("FINISHED", "finished")
    consts["STOPPED"] = add_plain("STOPPED", "stopped")
    # The start screens' rows. Each setting's lines are in the order of its
    # values (LV_..., ST_... / 16, PL_... / 4): the program picks them by
    # number.
    for name, label, value in (("LVEASY", "LEVEL", "EASY"), ("LVNORM", "LEVEL", "NORMAL"),
                               ("LVHARD", "LEVEL", "HARD"),
                               ("STSTEP", "STICK", "STEP"), ("STHOLD", "STICK", "HOLD"),
                               ("STCATCH", "STICK", "CATCH")):
        consts[name] = add_text(render_placed([(label, 9), (value, 35)], "option"), name.lower())
    consts["PLAYLIST"] = add_plain("PLAYLIST", "playlist")
    for name, value in (("PLONE", "ONE"), ("PLALL", "ALL"), ("PLLOOP", "LOOP ALL"),
                        ("PLLOOPONE", "LOOP ONE")):
        consts[name] = add_plain(value, name.lower())
    consts["START"] = add_plain("START", "start")
    const_order = ["BLANK", "SERIES", "VOLUME", "PRESSFIRE", "MSING", "MPLAY", "MLISTEN",
                   "HSING", "HPLAY", "HLISTEN",
                   "HEADER", "NOTESHIT", "OUTOF", "SCORE", "BEST", "FINISHED", "STOPPED",
                   "LVEASY", "LVNORM", "LVHARD", "STSTEP", "STHOLD", "STCATCH",
                   "PLAYLIST", "PLONE", "PLALL", "PLLOOP", "PLLOOPONE", "START"]
    # the pictures: the chooser's lines and page names, and PICTURE
    if pics is not None:
        made = {"OPTTILE": render_placed([("<TILE>", 12), ("BIG", 36)], "option"),
                "OPTBIG": render_placed([("TILE", 12), ("<BIG>", 36)], "option")}
        pic_base = len(const_order)
        for name, text in pics["lines"]:
            if name in made:
                consts[name] = add_text(made[name], name.lower())
            else:
                consts[name] = add_plain(text, name.lower())
            const_order.append(name)

    for i, r in enumerate(compiled):
        s = r["song"]
        tl = s["title_lines"] or [s["title"]]
        if len(tl) > 3:
            fail(f"{s['title']}: a title has at most 3 lines")
        r["title_keys"] = [add_plain(t, f"{s['title']}: title") for t in tl]
        r["title_keys"] += [blank_key] * (3 - len(tl))
        r["num_key"] = add_plain(f"SONG {i + 1} OF {len(compiled)}", f"song {i + 1} number")
        for v in r["verses"]:
            v["line_keys"] = [add_text(l["rows"], f"{s['title']}: {l['text']}") for l in v["lines"]]

    # ------------------------------------------------------- blobs to place
    blobs = []            # (name, bytes, is_text)
    text_list = list(texts.values())
    for t in text_list:
        blobs.append({"name": ("text", tuple(t["bytes"])), "bytes": t["bytes"], "text": True})
    for i, r in enumerate(compiled):
        for vi, v in enumerate(r["verses"]):
            stream = []
            for k, n in enumerate(v["notes"]):
                b = n["x"]
                if n["hold"]:
                    b |= 0x40
                if k and not n["hold"] and n["line"] != v["notes"][k - 1]["line"]:
                    b |= 0x80
                stream.append(b)
            stream.append(0xFF)
            v["stream"] = stream
            blobs.append({"name": ("lyr", i, vi), "bytes": stream, "text": False})
            # the line list is filled in after the text is placed
            blobs.append({"name": ("lin", i, vi), "bytes": [0] * (2 * len(v["line_keys"]) + 1),
                          "text": False})
        packed = []
        for k in range(0, len(r["lanes"]), 4):
            b = 0
            for j, lane in enumerate(r["lanes"][k:k + 4]):
                b |= lane << (2 * j)
            packed.append(b)
        blobs.append({"name": ("lane", i), "bytes": packed, "text": False})

    def zeros(seq):
        n = 0
        for v in seq:
            if v:
                break
            n += 1
        return n

    def place(ranges):
        """Lines of text, never across a page. A line's blank columns on the
        left can be the blank columns on the right of the line before it, so
        each line goes after the one before as far back as their blank bytes
        allow, and the next line chosen is the one that overlaps most. When
        a page has no room left for a line, put one of the other pieces of
        data there (a verse's syllable stream, its line list, a song's
        lanes), choosing the one that leaves the least space unused before
        the next line. What is left over goes into the gaps, then after the
        last line."""
        banks = [{"cursor": st, "end": en, "gaps": [], "items": [], "tail": 0}
                 for st, en in ranges]
        where = {}
        pool = [x for x in blobs if not x["text"]]
        todo = [x for x in blobs if x["text"]]
        for x in todo:
            x["lead"] = min(zeros(x["bytes"]), LINE_BYTES - 1)
            x["trail"] = min(zeros(reversed(x["bytes"])), LINE_BYTES - 1)
        b = 0
        while todo:
            tail = banks[b]["tail"] if b < len(banks) else 0
            blob = max(todo, key=lambda x: (min(tail, x["lead"]), -x["trail"]))
            todo.remove(blob)
            while True:
                if b >= len(banks):
                    return None
                bank = banks[b]
                ov = min(bank["tail"], blob["lead"])
                c = bank["cursor"] - ov
                if (c & 0xFF) + LINE_BYTES > 256 or c + LINE_BYTES > bank["end"]:
                    bank["tail"] = 0
                    c = bank["cursor"]
                    fits = [x for x in pool if c + len(x["bytes"]) <= bank["end"]]
                    if fits and c + LINE_BYTES <= bank["end"]:
                        def waste(x):
                            e = c + len(x["bytes"])
                            return ((256 - (e & 0xFF)) % LINE_BYTES, -len(x["bytes"]))
                        x = min(fits, key=waste)
                        pool.remove(x)
                        where[x["name"]] = (b, c)
                        bank["items"].append((c, x["bytes"]))
                        bank["cursor"] = c + len(x["bytes"])
                        continue
                    if c + LINE_BYTES > bank["end"]:
                        bank["gaps"].append([c, bank["end"]])
                        bank["cursor"] = bank["end"]
                        b += 1
                        continue
                    bank["gaps"].append([c, (c | 0xFF) + 1])
                    bank["cursor"] = c = (c | 0xFF) + 1
                    continue
                where[blob["name"]] = (b, c)
                if ov:              # the line before ends with these bytes
                    a, d = bank["items"][-1]
                    bank["items"][-1] = (a, d + blob["bytes"][ov:])
                else:
                    bank["items"].append((c, blob["bytes"]))
                bank["cursor"] = c + LINE_BYTES
                bank["tail"] = blob["trail"]
                break
        for blob in sorted(pool, key=lambda x: -len(x["bytes"])):
            n = len(blob["bytes"])
            done = False
            for bi, bank in enumerate(banks):
                for g in bank["gaps"]:
                    if g[1] - g[0] >= n:
                        where[blob["name"]] = (bi, g[0])
                        bank["items"].append((g[0], blob["bytes"]))
                        g[0] += n
                        done = True
                        break
                if done:
                    break
                if bank["cursor"] + n <= bank["end"]:
                    where[blob["name"]] = (bi, bank["cursor"])
                    bank["items"].append((bank["cursor"], blob["bytes"]))
                    bank["cursor"] += n
                    done = True
                    break
            if not done:
                return None
        return banks, where

    # ------------------------------------------------------- the music
    # Every tune's two streams, (frames, tone) pairs ending in 0, one after
    # another in one block. Each verse's tables give its streams' bank and
    # addresses, so the block can sit in any bank; the music engine reads it
    # through FetchMusic (common.inc). For now it goes at the start of the
    # free space in the bank before the logic bank.
    music, stream_at, streams = [], {}, []
    for i, r in enumerate(compiled):
        for ti, t in enumerate(r["tunes"]):
            for kind, ev in (("Mel", t["mel_ev"]), ("Bass", t["bass_ev"])):
                data = []
                for fr, tone in ev:
                    data += [fr, tone_ids[tone] if tone else 0]
                data.append(0)
                key = tuple(data)
                if key not in stream_at:
                    stream_at[key] = len(music)
                    streams.append((len(music), r["song"]["title"], ti, kind, len(data)))
                    music += data
                t[kind] = stream_at[key]

    need = sum(len(b["bytes"]) for b in blobs) + len(music)
    if layout is None:
        # A dry run: every address is a stand-in. It gives the program's
        # size, so the build knows how much room is left for the words.
        nbanks = 8
        where = {blob["name"]: (0, DRY_ADDR) for blob in blobs}
        banks = [{"cursor": 0, "end": 0, "gaps": [], "items": []} for _ in range(nbanks)]
        shared_org = DRY_SHARED
        music_addr = DRY_MUSIC
    else:
        shared_org = layout["shared_org"]
        choice = None
        schemes = [layout["scheme"]] if layout.get("scheme") else list(SCHEMES)
        for scheme in schemes:
            ranges = list(layout[scheme])
            mb = len(ranges) - 2
            st, en = ranges[mb]
            if st + len(music) > en:
                continue
            ranges[mb] = (st + len(music), en)
            got = place(ranges)
            if got:
                choice = (len(ranges), got, st)
                break
        if not choice:
            room = sum(en - st for st, en in layout[schemes[-1]])
            fail(f"the music, words and text need about {need} bytes, but a "
                 f"{4 * len(layout[schemes[-1]])}K cartridge has about {room} free; drop a verse")
        nbanks, (banks, where), music_addr = choice
        banks[nbanks - 2]["items"].append((music_addr, music))
    music_bank = nbanks - 2
    scheme_name = SCHEME_OF[nbanks]

    def desc(key):
        b, addr = where[("text", key)]
        return (b, addr & 0xFF, addr >> 8)

    # fill in the line lists now the text has addresses
    for i, r in enumerate(compiled):
        for vi, v in enumerate(r["verses"]):
            bi, addr = where[("lin", i, vi)]
            data = []
            for key in v["line_keys"]:
                b, lo, hi = desc(key)
                data += [b << 4 | (hi & 0x0F), lo]
            data.append(0xFF)
            for item_i, (a, bytes_) in enumerate(banks[bi]["items"]):
                if a == addr:
                    banks[bi]["items"][item_i] = (a, data)
                    break
            v["lin_addr"] = (bi, addr)
            v["lyr_addr"] = where[("lyr", i, vi)]
        r["lane_addr"] = where[("lane", i)]

    # ------------------------------------------------------- write files
    os.makedirs(outdir, exist_ok=True)
    total_cart = 4096 * nbanks
    hotbase = {2: 0x1FF8, 4: 0x1FF6, 8: 0x1FF4}[nbanks]
    col = vol["colours"]

    wide_addr = shared_org
    wide_lo = [(wide_addr + 5 * k) & 0xFF for k in range(len(WIDE_ORDER))]

    cfg = ["; config.inc: generated by tools/songc.py. Do not edit.", "",
           f"NBANKS     = {nbanks}",
           f"HOTBASE    = ${hotbase:04X}      ; reading here + n selects bank n",
           f"LOGIC_HOT  = ${hotbase + nbanks - 1:04X}      ; selects the logic bank, the last",
           f"CART_BYTES = {total_cart}", "",
           f"WIDEHI     = ${wide_addr >> 8:02X}"]
    for name, key in (("SKYCOL", "sky"), ("BALLCOL", "ball"), ("WORDCOL", "words"),
                      ("NEXTCOL", "next"), ("DIMCOL", "dim"), ("TITLECOL", "title"),
                      ("NUMCOL", "number"), ("MODECOL", "mode"), ("HINTCOL", "hint"),
                      ("SERIESCOL", "series"), ("VOLUMECOL", "volume"), ("SCORECOL", "score"),
                      ("NOTECOL", "notes"), ("HITCOL", "hitline"), ("CATCHCOL", "catch"),
                      ("FLASHCOL", "flash")):
        cfg.append(f"{name:<10} = ${col[key]:02X}")
    cfg.append("")
    for i, name in enumerate(const_order):
        cfg.append(f"CL_{name:<10} = {i}")
    bb, bl, bh = desc(blank_key)
    cfg += ["", f"BLANK_B    = {bb}", f"BLANK_L    = ${bl:02X}", f"BLANK_H    = ${bh:02X}",
            f"INTRO_FRAMES = {compiled[0]['intro']}"]
    if pics is not None:
        cfg += pics["cfg"]
        pics["finish"](pic_base)
    open(os.path.join(outdir, "config.inc"), "w").write("\n".join(cfg) + "\n")

    # shared.inc: in every display bank
    sh = ["; shared.inc: generated by tools/songc.py. Bank 0, after the kernels.", "",
          f"    org ${shared_org:04X}", "", "; big digits for the score, 5 bytes each, bottom row first",
          "WideFont"]
    for ch in WIDE_ORDER:
        sh.append("    .byte " + ", ".join(f"${b:02X}" for b in wide_bytes(ch)) + f"   ; '{ch}'")
    sh += ["", "; the fixed lines of text: bank, low byte, high byte"]
    for tbl, k in (("ConstB", 0), ("ConstL", 1), ("ConstH", 2)):
        sh.append(tbl)
        sh.append("    .byte " + ", ".join(f"${desc(consts[n])[k]:02X}" for n in const_order))
    sh += ["SHARED_END"]
    open(os.path.join(outdir, "shared.inc"), "w").write("\n".join(sh) + "\n")

    for bi, bank in enumerate(banks):
        L = [f"; bank{bi}.inc: generated by tools/songc.py. Words and text for display bank {bi}."]
        for addr, data in sorted(bank["items"]):
            L.append(f"    org ${addr:04X}")
            for k in range(0, len(data), 16):
                L.append("    .byte " + ", ".join(f"${v:02X}" for v in data[k:k + 16]))
        open(os.path.join(outdir, f"bank{bi}.inc"), "w").write("\n".join(L) + "\n")

    # music.inc: the logic bank
    M = [f"; music.inc: generated by tools/songc.py from the {vol['name']} volume.",
         "; Do not edit by hand; edit the song file and rebuild.", "",
         f"NUMSONGS = {len(compiled)}", ""]

    def table(name, vals, fmt="{}"):
        M.append(name)
        for k in range(0, len(vals), 12):
            M.append("    .byte " + ", ".join(fmt.format(v) for v in vals[k:k + 12]))

    vstart, verses_flat = [], []
    for r in compiled:
        vstart.append(len(verses_flat))
        verses_flat += r["verses"]
    # each verse's tune: the bank holding it, its melody and its bass
    for v in verses_flat:
        v["mus_bank"] = music_bank
        v["mel_addr"] = music_addr + v["tune"]["Mel"]
        v["bass_addr"] = music_addr + v["tune"]["Bass"]
    table("VMusB", [v["mus_bank"] for v in verses_flat])
    table("VMelL", [f"${v['mel_addr'] & 0xFF:02X}" for v in verses_flat])
    table("VMelH", [f"${v['mel_addr'] >> 8:02X}" for v in verses_flat])
    table("VBasL", [f"${v['bass_addr'] & 0xFF:02X}" for v in verses_flat])
    table("VBasH", [f"${v['bass_addr'] >> 8:02X}" for v in verses_flat])
    table("SVerses", [len(r["verses"]) for r in compiled])
    table("SV0", vstart)
    table("STotal", [len(r["starts"]) for r in compiled])
    table("SPrevL", [r["preview"] & 0xFF for r in compiled])
    table("SPrevH", [r["preview"] >> 8 for r in compiled])
    table("VLyrB", [v["lyr_addr"][0] for v in verses_flat])
    table("VLyrL", [f"${v['lyr_addr'][1] & 0xFF:02X}" for v in verses_flat])
    table("VLyrH", [f"${v['lyr_addr'][1] >> 8:02X}" for v in verses_flat])
    table("VLinB", [v["lin_addr"][0] for v in verses_flat])
    table("VLinL", [f"${v['lin_addr'][1] & 0xFF:02X}" for v in verses_flat])
    table("VLinH", [f"${v['lin_addr'][1] >> 8:02X}" for v in verses_flat])
    table("SLanB", [r["lane_addr"][0] for r in compiled])
    table("SLanL", [f"${r['lane_addr'][1] & 0xFF:02X}" for r in compiled])
    table("SLanH", [f"${r['lane_addr'][1] >> 8:02X}" for r in compiled])
    for tbl, keyf in (("SNum", lambda r: r["num_key"]), ("ST1", lambda r: r["title_keys"][0]),
                      ("ST2", lambda r: r["title_keys"][1]), ("ST3", lambda r: r["title_keys"][2])):
        ds = [desc(keyf(r)) for r in compiled]
        table(tbl + "B", [d[0] for d in ds])
        table(tbl + "L", [f"${d[1]:02X}" for d in ds])
        table(tbl + "H", [f"${d[2]:02X}" for d in ds])
    table("WideLoTab", [f"${v:02X}" for v in wide_lo])
    M += ["", "; Tone table: index 0 is a rest. AUDC = waveform, AUDF = divider.", "ToneC"]
    for k in range(0, len(ordered) + 1, 16):
        M.append("    .byte " + ", ".join(f"{v:2d}" for v in ([0] + [t[0] for t in ordered])[k:k + 16]))
    M.append("ToneF")
    for k in range(0, len(ordered) + 1, 16):
        M.append("    .byte " + ", ".join(f"{v:2d}" for v in ([0] + [t[1] for t in ordered])[k:k + 16]))
    M.append("")
    M.append(f"; The music ({len(music)} bytes) is in bank {music_bank} at ${music_addr:04X}:")
    for off, title, ti, kind, n in streams:
        M.append(f";   ${music_addr + off:04X}  {title}{', tune ' + str(ti + 1) if ti else ''}: "
                 f"{'melody' if kind == 'Mel' else 'bass'}, {n} bytes")
    music_bytes = len(music)
    open(os.path.join(outdir, "music.inc"), "w").write("\n".join(M) + "\n")

    # meta.json for the tests
    meta = {"volume": vol["name"], "nbanks": nbanks, "cart_bytes": total_cart,
            "scheme": scheme_name,
            "data_bytes": sum(len(d) for bk in banks for _, d in bk["items"]) if layout else need,
            "music_bank": music_bank,
            "music_addr": music_addr, "music_bytes": len(music),
            "hotbase": hotbase, "consts": {n: list(desc(consts[n])) for n in const_order},
            "const_rows": {n: texts[consts[n]]["rows"] for n in const_order},
            "pictures": pics["meta"] if pics is not None else None, "songs": []}
    for i, r in enumerate(compiled):
        s = r["song"]
        meta["songs"].append({
            "title": s["title"], "title_lines": s["title_lines"] or [s["title"]],
            "notes": len(r["starts"]), "starts": r["starts"], "length": r["length"],
            "lanes": r["lanes"], "preview": r["preview"], "intro": r["intro"],
            "title_rows": [texts[k]["rows"] for k in r["title_keys"]],
            "title_desc": [list(desc(k)) for k in r["title_keys"]],
            "num_desc": list(desc(r["num_key"])),
            "verses": [{"lines": [l["text"] for l in v["lines"]],
                        "line_desc": [list(desc(k)) for k in v["line_keys"]],
                        "x": [n["x"] for n in v["notes"]],
                        "hold": [n["hold"] for n in v["notes"]],
                        "line": [n["line"] for n in v["notes"]],
                        "starts": v["tune"]["starts"], "length": v["tune"]["length"],
                        "tune": v["tune"]["Mel"]} for v in r["verses"]],
        })
    json.dump(meta, open(os.path.join(outdir, "meta.json"), "w"), indent=1)

    # report
    rep = [f"# {vol['name']}: build report", "",
           f"Cartridge: {total_cart // 1024}K ({scheme_name}), {nbanks} banks of 4K. "
           f"Bank {nbanks - 1} holds the program, bank {music_bank} the music "
           f"({len(music)} bytes) and words, bank 0 the screens.", "",
           "| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length | Notes | Verses | Tunes | Lines |",
           "|---|------|-----|--------|------------------------|----------------------|--------|-------|--------|-------|-------|"]
    for i, r in enumerate(compiled):
        nlines = sum(len(v["lines"]) for v in r["verses"])
        total = sum(v["tune"]["length"] for v in r["verses"]) + 45 * (len(r["verses"]) - 1)
        rep.append(f"| {i + 1} | {r['song']['title']} | shifted {r['transpose']:+d} st "
                   f"| {r['detune']:+d} cents | {r['mel_avg']:.0f} / {r['mel_max']:.0f} cents "
                   f"| {r['bass_avg']:.0f} / {r['bass_max']:.0f} cents | {total // 60 // 60}:{total // 60 % 60:02d} "
                   f"| {len(r['starts'])} | {len(r['verses'])} | {len({t['Mel'] for t in r['tunes']})} | {nlines} |")
    rep += ["", "Length is the whole song in SING, every verse. Notes are the first verse's (PLAY).",
            "Tunes: a verse can have a tune of its own, the same notes split or joined to fit its words.",
            "", f"Distinct TIA tones: {len(ordered)}. Music data: {music_bytes} bytes.",
            f"Distinct text lines: {len(text_list)} ({len(text_list) * LINE_BYTES} bytes).", ""]
    if layout is not None:
        ranges = layout[scheme_name]
        for bi, (bank, (st, en)) in enumerate(zip(banks, ranges)):
            used = sum(len(d) for _, d in bank["items"])
            rep.append(f"Bank {bi}: {used} of the {en - st} bytes left after the code used; "
                       f"{en - st - used} free.")
    rep += ["", "Error is measured after the detune, so it is how far each note sits from",
            "the song's own (slightly shifted) tuning: what your ear actually judges.",
            "Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note."]
    text = "\n".join(rep) + "\n"
    open(os.path.join(outdir, "report.md"), "w").write(text)
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("songs")
    ap.add_argument("-o", "--out", required=True, help="output folder")
    args = ap.parse_args()
    vol = parse_file(args.songs)
    import picc
    volume = os.path.splitext(os.path.basename(args.songs))[0]
    print(compile_volume(vol, args.out, None, picc.compile_pictures(volume, args.out, None)))


if __name__ == "__main__":
    main()
