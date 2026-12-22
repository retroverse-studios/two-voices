#!/usr/bin/env python3
"""songbook: build the Two Voices songbooks from the song files.

The words come from songs/<volume>.txt, read with the song compiler's own
parser, so the songbooks always match what the cartridges sing. The
syllable marks are taken out (- _ + | /), the lines are broken where the
tune breathes (a rest, a long note, the end of a sentence), and a chorus
that ends every verse is printed once and named after the others.

Where each song comes from is read from SOURCES.md: the volume's table,
and the rows of "Songs left out, and why" that name the song. The short
credit under each title is read from the song lists on site/index.html.

Outputs, in site/songbooks/:
  <volume>.pdf         A5 pages in reading order, for the screen
  <volume>-print.pdf   the same pages as a booklet: A4 landscape, two pages
                       a side, printed on both sides (flip on the short
                       edge), folded and stapled
  all-songs.pdf        every volume in one book (and all-songs-print.pdf
                       if it stays short enough to staple)

Usage:
  python3 tools/songbook.py               every volume and all-songs
  python3 tools/songbook.py christmas     one volume
  python3 tools/songbook.py --text hymns  print the words as text, to check
Needs Google Chrome (headless) for the PDFs and pypdf to impose them.
"""
import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import songc  # noqa: E402  (the cartridge's own song parser)

VOLUMES = ["christmas", "sea-shanties", "birthday-party", "nursery-rhymes", "marching",
           "music-hall", "around-the-world", "campfire", "hymns", "originals",
           "lullabies", "bush-songs", "classics"]

# The volume's name in the songbook, the heading of its section in
# SOURCES.md, and the name its rows of "Songs left out" begin with.
VOLUME_INFO = {
    "christmas": ("Christmas", "Christmas"),
    "sea-shanties": ("Sea Shanties", "Sea Shanties"),
    "birthday-party": ("Party Songs", "Birthday and Party"),
    "nursery-rhymes": ("Nursery", "Nursery Rhymes"),
    "marching": ("Marching", "Marching"),
    "music-hall": ("Music Hall", "Music Hall"),
    "around-the-world": ("Around the World", "Around the World"),
    "campfire": ("Campfire", "Campfire and Folk"),
    "hymns": ("Hymns and Spirituals", "Hymns and Spirituals"),
    "originals": ("Originals", "Originals"),
    "lullabies": ("Lullabies", "Lullabies"),
    "bush-songs": ("Australian Bush Songs", "Australian Bush Songs"),
    "classics": ("Popular Classics", "Popular Classics"),
}

NUMBERS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
REPO = "https://github.com/retroverse-studios/two-voices"
SITE = "https://two-voices.retroverse.studio"
ISSUES = REPO + "/issues"

# The cartridge's font has A to Z and no accents, so the song files write
# foreign words without them. The songbook gives them back, song by song:
# a whole word as the song file spells it (case kept), and as the language
# writes it.
ACCENTS = {
    "Frere Jacques": {"Frere": "Frère", "frere": "frère"},
    "Sur le Pont d'Avignon": {"ca": "ça", "abbes": "abbés"},
    "Funiculi, Funicula": {
        "Nannine": "Nanninè", "addo": "addò", "Addo": "Addò", "cchiu": "cchiù",
        "po": "pò", "sta": "stà", "guarda": "guardà", "ja": "jà",
        "funiculi": "funiculì", "funicula": "funiculà",
        "Ne": "Nè", "nc'e": "nc'è", "gue": "guè", "Gue": "Guè", "sa": "sà",
    },
    "Alouette": {"tete": "tête", "A": "À", "a": "à"},
    "Muss i denn": {"Staedtele": "Städtele", "Maedele": "Mädele", "waer": "wär"},
    "Santa Lucia": {"e": "è", "cosi": "così"},
    "La Cucaracha": {"corazon": "corazón", "carbon": "carbón", "jabon": "jabón",
                     "poblacion": "población"},
    "Fais dodo": {"frere": "frère", "gateau": "gâteau", "gateaux": "gâteaux", "soeur": "sœur"},
}
# The same, for a few words written across two words or two lines.
PHRASES = {
    "Santa Lucia": [("com' è", "com'è")],
    "In the Good Old Summer Time": [("tootsey wootsey", "tootsey-wootsey")],
}
# Words whose syllables the song file splits with "-" but which are
# written with a hyphen: the word with its syllables run together, and as
# it is printed.
HYPHENS = {
    "dormezvous": "dormez-vous", "eieio": "E-I-E-I-O", "heav'nborn": "heav'n-born",
    "newborn": "new-born", "fortyfive": "forty-five", "fullrigger": "full-rigger",
    "sou'west": "sou'west", "pintstoup": "pint-stoup", "gudewillie": "gude-willie",
    "tiddelyompompom": "tiddely-om-pom-pom", "faltheriddles": "fal-the-riddles", "fortyniner": "forty-niner",
    "judgmentseat": "judgment-seat", "purpleheaded": "purple-headed",
    "watchfires": "watch-fires", "mountaintops": "mountain-tops",
    "agiving": "a-giving", "rumtumming": "rum-tumming", "lahaut": "là-haut",
}
# Words the song file writes as two, with a held note between ("com-_ |
# / pare"), so the cartridge shows them apart: these join the word after.
JOIN_NEXT = {
    "The British Grenadiers": {"Hercu", "com", "re", "Grena"},
    "Sakura Sakura": {"izu", "yu"},
}
# How a few songs' lines are broken, where the tune's bars give poor
# lines: "dp" breaks at the strongest places for lines near the target
# length; a number sets the bars to a line.
BREAKS = {
    "Amazing Grace": ("dp", 30),
    "Abide with Me": ("dp", 34),
    "Down in the Valley": ("dp", 30),
    "Michael, Row the Boat Ashore": ("dp", 30),
    "Funiculi, Funicula": ("dp", 30),
    "On Top of Old Smoky": ("dp", 20),
    "The Battle Hymn of the Republic": (2, None),
}
# Where a chorus starts, when every verse ends with more than the chorus.
CHORUS_STARTS = {"Down by the Riverside": "Ain't"}
# Stand-ins on the screen, as the songbook prints them.
STAND_INS = {"<NAME>": "(name)"}


# --------------------------------------------------------------- the words

def norm(text):
    """Lower case, no accents, letters and digits only: for matching titles."""
    t = unicodedata.normalize("NFKD", text)
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def melody_notes(song, verse):
    """The verse's notes, with start times, in sixteenths."""
    s = dict(song)
    if verse.get("melody"):
        s["melody"] = verse["melody"]
    notes, bar_lens = songc.parse_melody(s)
    t = 0
    for n in notes:
        n["start"] = t
        t += n["units"]
    return notes, t, bar_lens


def verse_words(song, verse):
    """The words of one verse block, each with the notes it is sung on."""
    notes, total, bar_lens = melody_notes(song, verse)
    sung = [n for n in notes if n["midi"] is not None]
    toks = verse["text"].replace("/", " / ").split()
    words = []
    k = 0                   # the next note to sing
    joining = False         # the word before ended in "+": share a note
    carry = False           # the word before ended in "-": carry on
    for tok in toks:
        if tok == "/":
            if words and not carry:
                words[-1]["slash"] = True   # a screen line ends here
            continue
        core = tok.replace("|", "")
        if not core:
            continue
        if core == "_":
            words[-1]["notes"].append(k)    # holds the syllable before
            k += 1
            continue
        join_next = core.endswith("+") and len(core) > 1
        if join_next:
            core = core[:-1]
        split = core.endswith("-") and len(core) > 1
        if split:
            core = core[:-1]
        text, used, syl = "", [], None
        for i, part in enumerate(core.split("-")):
            if part == "_":
                used.append(k)
                k += 1
                continue
            text += part
            if i == 0 and joining:
                syl = k - 1
                continue    # sung on the note of the word before
            syl = k
            used.append(k)
            k += 1
        if carry:
            words[-1]["text"] += text
            words[-1]["notes"] += used
            if syl is not None:
                words[-1]["syl"] = syl
        else:
            words.append({"text": text, "notes": used or [k - 1],
                          "syl": syl if syl is not None else k - 1})
        carry, joining = split, join_next
    joins = JOIN_NEXT.get(song["title"], set())
    i = 0
    while i < len(words) - 1:
        if words[i]["text"] in joins:
            nxt = words.pop(i + 1)
            words[i]["text"] += nxt["text"]
            words[i]["notes"] += nxt["notes"]
            words[i]["syl"] = nxt["syl"]
            words[i]["slash"] = nxt.get("slash")
        i += 1
    for w in words:
        for a, b in STAND_INS.items():
            w["text"] = w["text"].replace(a, b)
        m = re.match(r"^([^\w']*)([\w']+)([^\w']*)$", w["text"])
        if m and m.group(2).lower() in HYPHENS:
            fixed = HYPHENS[m.group(2).lower()]
            if m.group(2)[0].isupper():
                fixed = fixed[0].upper() + fixed[1:]
            w["text"] = m.group(1) + fixed + m.group(3)
    if k != len(sung):
        sys.exit(f"songbook: {song['title']}: {k} syllables for {len(sung)} notes; "
                 "the words were read differently from the compiler")
    # how long the tune waits after each word before the next one starts
    for i, w in enumerate(words):
        w["start"] = sung[w["notes"][0]]["start"]
        last = sung[w["notes"][-1]]
        nxt = sung[words[i + 1]["notes"][0]]["start"] if i + 1 < len(words) else total
        # from the last syllable (holds included) to the next word
        w["gap"] = nxt - sung[w["syl"]]["start"]
        end = last["start"] + last["units"]
        w["rest"] = any(n["midi"] is None and n["start"] >= end - 0 and n["start"] < nxt
                        for n in notes)
    lens = sorted(n["units"] for n in sung)
    bar, beat = songc.bar_units(song["time"])
    num, den = (int(x) for x in song["time"].split("/"))
    if den == 8 and num % 3 == 0:
        beat *= 3           # 6/8, 9/8, 12/8: a beat is three eighths
    # the bar lines' grid: from the end of a short first bar (a pickup)
    origin = bar_lens[0] if bar_lens[0] < bar else 0
    return words, (lens[len(lens) // 2], bar, origin, beat)


NOT_A_START = {"I", "I'm", "I'll", "I'd", "I've"}


def strength(w, timing, nxt=None):
    """How good a place the end of this word is to end a printed line:
    a rest or a long note after it, punctuation, a capital next."""
    median, bar = timing[:2]
    s = 0
    if w["rest"]:
        s += 3
    if w["gap"] >= bar:
        s += 4
    elif w["gap"] >= bar / 2 and w["gap"] >= 2 * median:
        s += 2
    elif w["gap"] >= 2 * median:
        s += 1
    t = w["text"]
    if re.search(r"[.!?;:]['\")]*$", t):
        s += 3
    elif re.search(r"[,]['\")]*$", t):
        s += 2
    if nxt is not None:
        word = nxt["text"].lstrip("'\"(")
        if word[:1].isupper() and nxt["text"].strip(",.!?;:") not in NOT_A_START:
            s += 2
    return s


def break_lines(words, timing, target=28, longest=50):
    """Split a list of words into printed lines: the cheapest set of
    breaks, where a line costs more the further it is from the target
    length and the weaker the place it ends."""
    n = len(words)
    if not n:
        return []
    st = [strength(w, timing, words[i + 1] if i + 1 < n else None)
          for i, w in enumerate(words)]
    INF = float("inf")
    best = [INF] * (n + 1)
    back = [0] * (n + 1)
    best[0] = 0
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            length = sum(len(w["text"]) for w in words[i:j]) + (j - i - 1)
            if length > longest and j - i > 1:
                break
            cost = ((length - target) / 6.0) ** 2
            if length < 10 and n > j - i:
                cost += 4
            if j < n:
                cost += (12 - min(st[j - 1], 12)) * 1.5
            c = best[i] + cost
            if c < best[j]:
                best[j], back[j] = c, i
    lines, j = [], n
    while j > 0:
        i = back[j]
        lines.append(words[i:j])
        j = i
    return lines[::-1]


def fix_line(text):
    """A printed line: a capital at the start."""
    for i, c in enumerate(text):
        if c.isalpha():
            return text[:i] + c.upper() + text[i + 1:]
    return text


def end_part(lines):
    """End a verse or chorus with a full stop if it has no ending."""
    if not lines:
        return lines
    last = lines[-1]
    m = re.search(r"([,;:]?)(['\")]*)$", last)
    if not re.search(r"[.!?]['\")]*$", last):
        core = last[:m.start()] if m.group(1) else last[:len(last) - len(m.group(2))]
        lines[-1] = core + "." + m.group(2)
    return lines


def accent(words, table):
    if not table:
        return
    for w in words:
        m = re.match(r"^([^\w']*)([\w']+?)([^\w']*)$", w["text"])
        if m and m.group(2) in table:
            w["text"] = m.group(1) + table[m.group(2)] + m.group(3)


def song_parts(vol, song):
    how = BREAKS.get(song["title"])

    def lines_of(words, timing):
        lines = lines_of_how(words, timing, how)
        for old, new in PHRASES.get(song["title"], []):
            lines = [x.replace(old, new) for x in lines]
        return lines

    """The song as printed: a list of blocks, each a list of (kind, lines).
    kind is "verse", "chorus" (printed in full) or "chorus-ref"."""
    blocks = []
    for v in song["verses"]:
        if v["text"].strip().lower() == "none":
            return None
        words, timing = verse_words(song, v)
        accent(words, ACCENTS.get(song["title"]))
        blocks.append((words, timing))
    # a chorus: the words every block ends with
    chorus_n = 0
    if len(blocks) > 1:
        seqs = [[norm(w["text"]) for w in b[0]] for b in blocks]
        k = 0
        while all(len(s) > k for s in seqs) and len({s[-1 - k] for s in seqs}) == 1:
            k += 1
        # end the chorus at the start of a line: after a strong break
        if k >= 8:
            first = blocks[0][0]
            start = len(first) - k
            while start < len(first) and start > 0 and \
                    not re.search(r"[.!?;]['\")]*$", first[start - 1]["text"]) and \
                    strength(first[start - 1], blocks[0][1], first[start]) < 5:
                start += 1
            k = len(first) - start
            cs = CHORUS_STARTS.get(song["title"])
            if cs:
                k = len(first) - next(i for i in range(start, len(first))
                                      if first[i]["text"] == cs)
            if k >= 8 and len(first) > k:
                chorus_n = k
    keys = [tuple(norm(w["text"]) for w in b[0]) for b in blocks]
    if len(blocks) > 1 and len(set(keys)) == 1:
        words, timing = blocks[0]
        return [[("verse", lines_of(words, timing))], [("times", len(blocks))]]
    out = []
    seen = {}               # a whole block sung before: a chorus on its own
    for bi, (words, timing) in enumerate(blocks):
        key = tuple(norm(w["text"]) for w in words)
        if not chorus_n and len(blocks) > 2:
            if key in seen:
                out[seen[key]] = [("chorus", kind_lines) for _, kind_lines in out[seen[key]]]
                out.append([("chorus-ref", [])])
                continue
            seen[key] = bi
        parts = []
        body = words[:len(words) - chorus_n] if chorus_n else words
        chorus = words[len(words) - chorus_n:] if chorus_n else []
        # a block that starts with the chorus (a refrain sung first)
        short = chorus_n and len(lines_of(chorus, timing)) <= 2
        if chorus_n and len(body) > chorus_n and \
                [norm(w["text"]) for w in body[:chorus_n]] == [norm(w["text"]) for w in chorus]:
            parts.append(("chorus" if bi == 0 or short else "chorus-ref",
                          lines_of(body[:chorus_n], timing)))
            body = body[chorus_n:]
        if body:
            parts.append(("verse", lines_of(body, timing)))
        if chorus_n:
            if bi == 0 or short:
                parts.append(("chorus", lines_of(chorus, timing)))
            else:
                parts.append(("chorus-ref", []))
        out.append(parts)
    return out


def phrase_breaks(words, timing, per):
    """Break after these words: one break near every per-th bar line, at
    the word boundary there where the tune waits longest."""
    median, bar, origin, beat = timing
    n = len(words)
    breaks = []
    if n < 2:
        return breaks
    k = 1
    first = words[0]["start"]
    # the first grid line after the part starts
    t = origin + per * bar
    while t <= first + 0.6 * bar:
        t += per * bar
    last = words[-1]["start"]
    while t <= last + 0.3 * bar:
        best, where = None, None
        lo = breaks[-1] + 1 if breaks else 0
        for i in range(lo, n - 1):
            nxt = words[i + 1]["start"]
            if nxt < t - 0.6 * bar:
                continue
            if nxt > t + 0.3 * bar:
                break
            w = words[i]
            late = nxt > t
            # a pickup (the notes just before the bar line) starts the
            # next line, so an early break costs little
            early = max(0.0, t - nxt - beat)
            score = 8.0 * w["gap"] / bar - (4.0 * (nxt - t) if late else 8.0 * early) / bar
            if w.get("slash"):
                score += 0.5
            word = words[i + 1]["text"].lstrip("'\"(")
            if word[:1].isupper() and words[i + 1]["text"].strip(",.!?;:") not in NOT_A_START:
                score += 1.5
            if w["rest"]:
                score += 3
            if re.search(r"[.!?;:]['\")]*$", w["text"]):
                score += 3
            elif w["text"].endswith(","):
                score += 2
            if best is None or score >= best:
                best, where = score, i
        if where is not None:
            breaks.append(where)
        t += per * bar
    return breaks


def split_at(words, breaks):
    out, i = [], 0
    for b in breaks:
        out.append(words[i:b + 1])
        i = b + 1
    out.append(words[i:])
    return [x for x in out if x]


def width(line):
    return sum(len(w["text"]) for w in line) + len(line) - 1


def break_lines_by_bars(words, timing, longest=48, how=None):
    """Printed lines follow the tune's phrases: a line every 1, 2, 4 or 8
    bars, whichever gives lines of a comfortable length that end at
    strong places (a long note, a rest, punctuation)."""
    if how and how[0] == "dp":
        return tidy_lines(break_lines(words, timing, target=how[1]), timing, 56)
    if how:
        return tidy_lines(split_at(words, phrase_breaks(words, timing, how[0])), timing, 70)
    best = None
    for per in (1, 2, 4, 8):
        lines = split_at(words, phrase_breaks(words, timing, per))
        widths = [width(x) for x in lines]
        mean = sum(widths) / len(widths)
        cost = abs(mean - 32) + 12 * sum(1 for x in widths if x > longest)
        if best is None or cost < best[0]:
            best = (cost, lines)
    return tidy_lines(best[1], timing, longest)


def tidy_lines(lines, timing, longest):
    """Split a line that is too long at its best place; join a very short
    line to its neighbour, across the weaker of the two breaks around it."""
    out = []
    for line in lines:
        if width(line) > longest:
            out.extend(break_lines(line, timing))
        else:
            out.append(line)

    def ends(a, b):
        return strength(a[-1], timing, b[0])
    i = 0
    while i < len(out):
        if width(out[i]) <= 14 and len(out) > 1:
            prev_ok = i > 0 and width(out[i - 1]) + width(out[i]) < 56
            next_ok = i + 1 < len(out) and width(out[i]) + width(out[i + 1]) < 56
            sp = ends(out[i - 1], out[i]) if prev_ok else 99
            sn = ends(out[i], out[i + 1]) if next_ok else 99
            if min(sp, sn) < 8:
                if sn <= sp:
                    out[i:i + 2] = [out[i] + out[i + 1]]
                else:
                    out[i - 1:i + 1] = [out[i - 1] + out[i]]
                continue
        i += 1
    return out


def lines_of_how(words, timing, how=None):
    lines = [" ".join(w["text"] for w in ln) for ln in break_lines_by_bars(words, timing, how=how)]
    return end_part([fix_line(x) for x in lines])




# ------------------------------------------------------- where songs come from

def md_inline(text):
    """A table cell or line of SOURCES.md as HTML: italics kept, links
    reduced to their words (a printed page cannot be clicked)."""
    t = html.escape(text, quote=False)
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", t)
    t = re.sub(r"`([^`]+)`", r"\1", t)
    return t


def table_rows(lines):
    """The rows of the first markdown table in these lines: (header, rows)."""
    rows = []
    for ln in lines:
        if ln.startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split(" | ")]
            rows.append(cells)
        elif rows:
            break
    if len(rows) < 2:
        return None, []
    return rows[0], [r for r in rows[2:]]


def read_sources():
    """SOURCES.md: each volume's table, and the rows of the left-out and
    still-being-checked tables."""
    text = open(os.path.join(ROOT, "SOURCES.md"), encoding="utf-8").read().split("\n")
    sections, cur = {}, None
    for ln in text:
        m = re.match(r"^(#{2,3}) (.*)$", ln)
        if m:
            cur = m.group(2).strip()
            sections[cur] = []
        elif cur:
            sections[cur].append(ln)
    vols = {}
    for slug, (_, heading) in VOLUME_INFO.items():
        header, rows = table_rows(sections.get(heading, []))
        vols[slug] = (header, rows)
    _, left = table_rows(sections["Songs left out, and why"])
    _, checking = table_rows(sections["Still being checked"])
    return vols, left, checking


VOL_PREFIXES = [h for _, h in VOLUME_INFO.values()]


def notes_for(title, vol, rows):
    """The rows of a SOURCES.md table about this song: (detail, why)."""
    out = []
    t = norm(title)
    for row in rows:
        if len(row) < 2:
            continue
        cell, why = row[0], row[1]
        prefix = next((v for v in VOL_PREFIXES if why.startswith(v + ".")), None)
        if prefix and prefix != VOLUME_INFO[vol][1]:
            continue
        if prefix:
            why = why[len(prefix) + 1:].strip()
        for seg in cell.split(";"):
            head, sep, rest = seg.partition(":")
            if t and t in norm(head):
                if sep:
                    detail = rest.strip()
                else:
                    # "Home on the Range, verses 6 and 7"
                    m = re.match(r"^\s*(.*?),\s*(verses?.*)$", seg)
                    detail = m.group(2) if m and t in norm(m.group(1)) else ""
                out.append((detail, why))
                break
    return out


def where_from(song_title, vol, sources):
    """The "Where it comes from" lines for a song, as HTML."""
    vols, left, checking = sources
    header, rows = vols[vol]
    out = []
    t = norm(song_title)
    row = next((r for r in rows if norm(re.sub(r"\*", "", r[0])) == t), None)
    if row is None:
        row = next((r for r in rows if t.startswith(norm(r[0])) or norm(r[0]).startswith(t)), None)
    if row is None:
        sys.exit(f"songbook: no row for {song_title} in SOURCES.md's {VOLUME_INFO[vol][1]} table")
    for name, cell in zip(header[1:], row[1:]):
        out.append(f"<p><b>{md_inline(name)}:</b> {md_inline(cell)}</p>")
    for detail, why in notes_for(song_title, vol, left):
        lead = (detail[0].upper() + detail[1:] + ". ") if detail else ""
        why = why if re.search(r"[.!?)]$", why) else why + "."
        label = "Changed" if "spelling" in detail else \
            "Not used" if re.search(r"\btune\b", detail) and "verse" not in detail else "Left out"
        out.append(f"<p><b>{label}:</b> {md_inline(lead + why)}</p>")
    for detail, why in notes_for(song_title, vol, checking):
        out.append(f"<p><b>Still being checked:</b> {md_inline(why)}</p>")
    return "\n".join(out)


def read_credits():
    """The short credit under each song on the site's song lists, one list
    in each cartridge's tab: {volume: [(title, credit)]}."""
    page = open(os.path.join(ROOT, "site", "index.html"), encoding="utf-8").read()
    out = {}
    for chunk in page.split('role="tabpanel"')[1:]:
        m = re.search(r'data-vol="([^"]+)"', chunk)
        songs = re.search(r'<div class="songs">(.*?)</div>', chunk, re.S)
        if not m or not songs:
            continue
        items = re.findall(r"<summary>.*?<b>(.*?)</b></summary><p>(.*?)</p>", songs.group(1), re.S)
        out[m.group(1)] = [(re.sub(r"<[^>]+>", "", a), re.sub(r"<[^>]+>", "", b)) for a, b in items]
    return out


def credit_for(title, vol, credits):
    """The site's title (with its accents) and credit, without the verse count."""
    name = VOLUME_INFO[vol][0]
    t = norm(title)
    for shown, credit in credits.get(vol, []):
        n = norm(html.unescape(shown))
        if n == t or n.startswith(t):
            credit = html.unescape(credit).split(" · ")[0].strip()
            return html.unescape(shown), credit
    sys.exit(f"songbook: no credit for {title} in the site's song list for {name}")


# ---------------------------------------------------------------- the books

INTROS = {
    "christmas": "Seven Christmas songs: six carols and <i>Deck the Den</i>, new words to the tune "
                 "of Deck the Halls, written for the studio's Third Voice albums. The picture is a "
                 "Christmas tree whose lights follow the tune; the cartridge also has a log fire, "
                 "a snowman, a house in the snow and Santa.",
    "sea-shanties": "Five sea songs, the work songs and sailing songs that sailors sang and handed "
                    "on. The picture is a ship on the waves; the cartridge also has a lighthouse "
                    "whose lamp follows the tune.",
    "birthday-party": "Six songs for birthdays, parties and New Year. On the screen, Happy Birthday "
                      "shows NAME where you sing the name; this book prints (name). The picture is "
                      "a birthday cake whose candles flicker with the tune; the cartridge also has "
                      "a party table and fireworks.",
    "nursery-rhymes": "Nine nursery rhymes. Row, Row, Row Your Boat and Frère Jacques are sung as "
                      "rounds: the second voice sings the tune two bars behind the first. The "
                      "pictures are a starry night, a farm, a river and a clock tower.",
    "marching": "Six marching songs, and three marches with no words to play along with: Pack Up "
                "Your Troubles, The Stars and Stripes Forever and Colonel Bogey. In SING the "
                "cartridge shows a row of note signs for them, one for each note. The pictures are "
                "a parade, a hill, a bandstand and flags.",
    "music-hall": "Four songs from the music halls and variety stages of about 1900. The pictures "
                  "are a stage with curtains and footlights, a pier and a bicycle made for two.",
    "around-the-world": "Nine songs, each in its own language. The cartridge's font has the "
                        "letters A to Z and no accents, so the screen writes these words in plain "
                        "capitals: TETE for tête, and German ä as AE. This book gives them back their "
                        "accents. Sakura is written in Hepburn romanisation. The pictures are the "
                        "bridge at Avignon, Vesuvius, a cherry tree, a globe and a Dublin street.",
    "campfire": "Eight folk songs to sing round a fire. The pictures are a campfire under the "
                "stars, the prairie at night, a canal with a low bridge and a mountain with a train.",
    "hymns": "Four hymns and four spirituals. The religious songs have a cartridge of their own, "
             "so that no other cartridge carries them and people choose whether to have it.<br><br>"
             "The four spirituals, Michael, Row the Boat Ashore, Swing Low, Sweet Chariot, Go Tell "
             "It on the Mountain and Down by the Riverside, were made by enslaved African "
             "Americans, whose names were, with few exceptions, not written down. The cartridge "
             "takes each from the collection that first printed it with its tune, or the oldest "
             "one found. Those books write the words in a spelling meant to show how the singers "
             "spoke. The spelling is the editors', not the singers'. The cartridge, and this book, "
             "sing every word as printed, in standard spelling.<br><br>"
             "The pictures are a stained-glass window, a sunrise, a riverside and a chariot in "
             "the evening sky.",
    "originals": "Six new songs, words and tunes, written for Two Voices: a nursery rhyme, a "
                 "round, a party song, a campfire song, a lullaby and a march. They are under the "
                 "Creative Commons Attribution licence (CC BY 4.0): anyone may use them for "
                 "anything, with credit to \u201cRetroVerse Studios\u201d. The pictures are a "
                 "house with a washing line, the house in the rain and the house at bedtime.",
    "lullabies": "Nine lullabies to sing quietly at bedtime. Fais dodo is sung in French: the "
                 "cartridge writes its words in plain capitals, and this book gives them back "
                 "their accents. The pictures stay dim and slow, for a darkened room: a night "
                 "sky with a crescent moon, a cradle in a tree top, a nursery window, a moonlit "
                 "sea and a teddy on the bed.",
    "bush-songs": "Four songs of the Australian bush. Click Go the Shears is sung to its first "
                  "known words, printed in a country newspaper in Victoria in 1891, which are "
                  "not quite the words sung today. The pictures are a billabong under gum "
                  "trees, a shearing shed, a billy on the fire under the Southern Cross and the "
                  "red outback.",
    "classics": "Nine well-known classical tunes with no words, to listen to and play along "
                "with. In SING the cartridge shows a row of note signs, one for each note, and "
                "the ball hops along them. Each tune was read from a print published before "
                "1930. The pictures are a concert hall, a grand piano in a spotlight, a ballroom "
                "and an opera house.",
}

FITTING = """
<h2>Fitting songs into a 2600</h2>
<p>The Atari 2600 came out in 1977. Its sound chip has two voices: it can play two notes at
once, and no more. On these cartridges one voice sings the tune and the other plays a bass
line under it. That is where the name Two Voices comes from.</p>
<p><b>Notes it can only come near.</b> Each voice can play only 32 pitches for each kind of
sound it makes, and they are not the notes of a piano. Most real notes fall between two of
them. A program written for these cartridges, the song compiler, tries every key for each
song, nudges the whole song a little sharp or flat, and keeps the version that sounds most in
tune. It also mixes two sounds that sound alike, which gives about three times as many
pitches for the tune. A few notes still land a little off. That is part of how 2600 music
sounds.</p>
<p><b>Words, note by note.</b> Each syllable is matched to one note of the tune. Where a
syllable is held over two notes, or two words share one note, the song file says so. When a
later verse has more syllables than the tune has notes, a long note is split in two to make
room, as printed songbooks do; when it has fewer, two notes are joined.</p>
<p><b>Twelve letters at a time.</b> The words appear on the screen two lines at a time, about
twelve letters to a line, in a narrow font of capitals with no accents. The cartridge does
not draw letters itself: every line is a small picture, made before the cartridge is built.
This book prints the same words in ordinary type.</p>
<p><b>Room.</b> A cartridge holds 32K, 32,768 bytes, for the program, the tunes, the words and
the pictures. On some cartridges a few verses were left out to make room. Verses that do not
suit a family singalong were left out too. Under each song, <i>Where it comes from</i> says
which, and why.</p>
<p><b>Written music.</b> Each tune was taken from written music, not from a recording: old
books and sheet music for most songs, and published scores and transcriptions for some of the
best-known ones. Under each song, <i>Where it comes from</i> names the source. The songs are in
the public domain, apart from the studio's own.</p>
"""

READING = """
<p class="small">Verses are numbered. The chorus is printed in full the first time, in
<i>italics</i>; after that, <i>Chorus</i> means sing it again. The words are taken from the
same song files the cartridges are built from, so they are the words the ball bounces along.</p>
"""


def back_page(single_vol=None):
    own = ""
    if single_vol == "originals":
        own = ("<p>The six songs in this book, words and tunes, are the studio's own, under "
               "the Creative Commons Attribution licence (CC BY 4.0): anyone may use them for "
               "anything, with credit to \u201cRetroVerse Studios\u201d.</p>")
    elif single_vol == "christmas":
        own = ("<p>Deck the Den's words are the studio's own, under the Creative Commons "
               "Attribution licence (CC BY 4.0): anyone may use them for anything, with credit "
               "to \u201cRetroVerse Studios\u201d. The other songs are in the public domain.</p>")
    elif single_vol is None:
        own = ("<p>The songs are in the public domain, apart from the studio's own: Deck the "
               "Den's words and the six songs on Originals. Those are under the Creative Commons "
               "Attribution licence (CC BY 4.0): anyone may use them for anything, with credit "
               "to \u201cRetroVerse Studios\u201d.</p>")
    else:
        own = "<p>The songs in this book are in the public domain.</p>"
    return f"""
<section class="back">
  <h2>About this songbook</h2>
  {own}
  <p>The cartridges' code, the ROMs and the song files are under the MIT licence. The documents,
  this songbook among them, are under CC BY-NC-SA 4.0. The studio's own words and tunes are under
  CC BY 4.0.</p>
  <p>Two Voices and this songbook are made with the help of generative AI models, under the
  direction of Michael Borck. A program builds the songbook from the song files the cartridges are
  built from. Which parts the models made, what they did not make, and how the work is checked:
  <a href="{SITE}/ai-use.html">two-voices.retroverse.studio/ai-use.html</a>.</p>
  <p>Mistakes may remain. If you find one, please open an issue or send a pull request:
  <a href="{ISSUES}">github.com/retroverse-studios/two-voices/issues</a>.</p>
  <p>Play the cartridges in your browser, listen to every song and download the ROMs at
  <a href="{SITE}/">two-voices.retroverse.studio</a>. More of the studio's 2600 work is at
  <a href="https://2600.retroverse.studio/">2600.retroverse.studio</a>.</p>
  <p class="small">Atari and Atari 2600 are trademarks of their owner. This is a fan project, not
  made or endorsed by them.</p>
  <div class="mark"><span class="voices"><i></i><i></i></span> RetroVerse Studios · 2026</div>
</section>
"""


def song_html(vol, song, sid, sources, credits):
    title, credit = credit_for(song["title"], vol, credits)
    parts = song_parts(vol, song)
    out = [f'<section class="song" id="{sid}">',
           f'<h2>{html.escape(title)}</h2>',
           f'<p class="credit">{html.escape(credit)}</p>']
    if parts is None:
        out.append('<p class="none">The cartridge plays this piece with no words: play along with '
                   'it in PLAY, or hear it in LISTEN. In SING the ball hops along a row of note '
                   'signs, one for each note.</p>')
    else:
        verse_no = 0
        numbered = sum(1 for b in parts for k, _ in b if k == "verse") > 1
        for block in parts:
            out.append('<div class="block">')
            for kind, lines in block:
                if kind == "times":
                    out.append(f'<p class="times">Sung {["", "once", "twice", "three times", "four times"][lines] if lines < 5 else f"{lines} times"}'
                               + (", as a round." if song.get("round") else ".") + '</p>')
                    continue
                if kind == "chorus-ref":
                    out.append('<p class="ref">Chorus</p>')
                    continue
                body = "".join(f'<span class="l">{html.escape(x)}</span>' for x in lines)
                if kind == "chorus":
                    out.append(f'<p class="chorus">{body}</p>')
                else:
                    verse_no += 1
                    num = f'<span class="n">{verse_no}</span>' if numbered else ""
                    out.append(f'<p class="verse">{num}{body}</p>')
            out.append('</div>')
        if song.get("round") and not any(k == "times" for b in parts for k, _ in b):
            out.append('<p class="times">Sung as a round: the second voice sings the tune '
                       f'{song["round"]} bars behind the first.</p>')
    if parts is not None and (vol == "around-the-world" and song["title"] not in ("Molly Malone", "Loch Lomond")
                              or song["title"] == "Fais dodo"):
        out.append('<p class="small">On the cartridge these words are written in plain capitals, '
                   'without accents.</p>')
    out.append(f'<aside class="where"><h3>Where it comes from</h3>{where_from(song["title"], vol, sources)}</aside>')
    out.append('</section>')
    return "\n".join(out), title


def shot(vol):
    return "file://" + os.path.join(ROOT, "preview", vol, "title.png")


def book_html(vols, pages=None, pad=0):
    """The whole book as one HTML document. pages: {song id: page number}
    from an earlier pass, for the contents; pad: Notes pages to add before
    the back page."""
    sources = read_sources()
    credits = read_credits()
    single = len(vols) == 1
    name = VOLUME_INFO[vols[0]][0] if single else "Every song"
    body, contents = [], []
    for vi, vol in enumerate(vols):
        data = songc.parse_file(os.path.join(ROOT, "songs", vol + ".txt"))
        vname = VOLUME_INFO[vol][0]
        songs_html, entries = [], []
        for si, song in enumerate(data["songs"]):
            sid = f"s-{vol}-{si + 1}"
            h, title = song_html(vol, song, sid, sources, credits)
            songs_html.append(h)
            entries.append((sid, title))
        if single:
            body.extend(songs_html)
        else:
            vid = f"v-{vol}"
            body.append(f'<section class="volume" id="{vid}"><h2>{html.escape(vname)}</h2>'
                        f'<img class="shot" src="{shot(vol)}" alt="">'
                        f'<p>{INTROS[vol]}</p></section>')
            body.extend(songs_html)
        contents.append((vol, vname, entries))

    def num(sid):
        return str(pages.get(sid, "")) if pages else ""

    if single:
        vol = vols[0]
        toc = "".join(f'<li><a href="#{sid}">{html.escape(t)}</a><span>{num(sid)}</span></li>'
                      for sid, t in contents[0][2])
        front = f"""
<section class="inside">
  <h2>{html.escape(name)}</h2>
  <p>{INTROS[vol]}</p>
  <ol class="toc">{toc}</ol>
  {READING}
</section>"""
    else:
        toc = "".join(f'<li><a href="#v-{vol}"><b>{html.escape(vname)}</b></a><span>{num("v-" + vol)}</span></li>'
                      for vol, vname, _ in contents)
        front = f"""
<section class="inside">
  <h2>Every song</h2>
  <p>All {NUMBERS[len(vols)]} Two Voices cartridges in one book: every song, every verse, as the cartridges
  sing them.</p>
  <ol class="toc">{toc}</ol>
  {READING}
</section>"""
    cover_shot = shot(vols[0]) if single else shot("christmas")
    songs_list = ""
    if single:
        songs_list = " · ".join(html.escape(t) for _, t in contents[0][2])
    cover = f"""
<section class="cover">
  <div class="top"><span class="voices"><i></i><i></i></span><span class="brand">TWO VOICES</span></div>
  <p class="kind">Songbook</p>
  <h1>{html.escape(name)}</h1>
  <img class="shot" src="{cover_shot}" alt="">
  <p class="list">{songs_list}</p>
  <p class="foot">Singalong cartridges for the Atari 2600<br>two-voices.retroverse.studio</p>
</section>"""
    notes = "".join('<section class="notes"><h2>Notes</h2></section>' for _ in range(pad))
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Two Voices songbook: {html.escape(name)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400&family=Bungee&display=swap">
<style>{CSS}</style></head>
<body>
{cover}
{front}
<section class="fitting">{FITTING}</section>
{"".join(body)}
{notes}
{back_page(vols[0] if single else None)}
</body></html>"""


CSS = """
@page { size: 148mm 210mm; margin: 13mm 13mm 15mm;
  @bottom-center { content: counter(page); font: 8.5pt "Atkinson Hyperlegible", sans-serif; color: #667; } }
@page cover { margin: 0; @bottom-center { content: none; } }
@page plain { @bottom-center { content: none; } }
:root { --night: #070b2e; --sky: #0c1460; --star: #c9a800; --melody: #e05050; --bass: #44a8bb; --ink: #15182b; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; color: var(--ink); font: 10.5pt/1.42 "Atkinson Hyperlegible", system-ui, sans-serif; }
h1, h2, h3 { font-family: "Bungee", "Arial Black", sans-serif; font-weight: 400; line-height: 1.1; margin: 0; }
a { color: inherit; text-decoration: none; }
.small { font-size: 9pt; color: #556; }
.voices { display: inline-flex; flex-direction: column; gap: 3px; vertical-align: middle; }
.voices i { display: block; height: 5px; border-radius: 1px; }
.voices i:first-child { width: 34px; background: var(--melody); }
.voices i:last-child { width: 24px; background: var(--bass); }

.cover { page: cover; height: 210mm; background: var(--night); color: #eef2f7; padding: 16mm 14mm 12mm;
  display: flex; flex-direction: column; break-after: page; position: relative; overflow: hidden; }
.cover .top { display: flex; align-items: center; gap: 10px; }
.cover .brand { font: 15pt/1 "Bungee", sans-serif; letter-spacing: .05em; }
.cover .kind { font: 10pt/1 "Bungee", sans-serif; color: #e8d84a; letter-spacing: .16em; margin: 16mm 0 3mm; }
.cover h1 { font-size: 27pt; line-height: 1.05; }
.cover .shot { width: 100%; margin: 9mm 0 6mm; image-rendering: pixelated; border: 2px solid #2a3480; }
.cover .list { font-size: 9.5pt; color: #c9d1ec; margin: 0; }
.cover .foot { margin-top: auto; font-size: 9pt; color: #aab4d6; }

.inside, .fitting, .notes, .back { break-before: page; }
.inside h2, .fitting h2, .back h2, .notes h2, .volume h2 { font-size: 15pt; margin-bottom: 4mm; color: var(--night); }
.inside p, .fitting p, .back p { margin: 0 0 2.6mm; }
.fitting p { font-size: 10pt; line-height: 1.4; }
.toc { list-style: none; margin: 4mm 0 5mm; padding: 0; }
.toc li { display: flex; gap: 6px; padding: 1.2mm 0; border-bottom: 1px dotted #b8bdd4; }
.toc li a { flex: 1; }
.toc li span { font-variant-numeric: tabular-nums; }

.volume { break-before: page; }
.volume .shot { width: 100%; image-rendering: pixelated; margin: 2mm 0 5mm; }
.volume p { margin: 0; }
.volume + .song { break-before: page; }

.song { margin: 0 0 7mm; }
.song h2 { font-size: 13pt; color: var(--night); break-after: avoid; padding-top: 1mm; }
.song .credit { margin: 1.2mm 0 3.5mm; color: #556; font-size: 9pt; break-after: avoid; }
.block { }
.verse, .chorus { margin: 0 0 3.2mm; padding-left: 7mm; position: relative; break-inside: avoid; }
.verse .n { position: absolute; left: 0; top: 0; font: 8.5pt/1.6 "Bungee", sans-serif; color: var(--melody); }
.chorus { font-style: italic; border-left: 2px solid var(--bass); padding-left: 5mm; margin-left: 2mm; }
.l { display: block; padding-left: 1.2em; text-indent: -1.2em; }
.ref { margin: -1mm 0 3.2mm 7mm; font-style: italic; color: #445; }
.times, .none { margin: 0 0 3.2mm; font-style: italic; color: #445; }
.where { break-inside: avoid; margin-top: 3mm; padding: 2.6mm 3.2mm; background: #eef1f8; border-radius: 2px;
  font-size: 8.6pt; line-height: 1.38; }
.where h3 { font-size: 8.5pt; letter-spacing: .06em; color: var(--sky); margin-bottom: 1.4mm; }
.where p { margin: 0 0 1.2mm; }
.where p:last-child { margin-bottom: 0; }

.notes { page: plain; }
.notes h2 { color: #99a; }
.notes::after { content: ""; display: block; height: 160mm;
  background: repeating-linear-gradient(to bottom, transparent 0, transparent 9mm, #cfd3e3 9mm, #cfd3e3 9.3mm); }
.back { page: plain; break-before: page; font-size: 9.5pt; }
.back a { text-decoration: underline; }
.back .mark { margin-top: 8mm; display: flex; align-items: center; gap: 10px; font: 9pt "Bungee", sans-serif; color: var(--night); }
"""


# ------------------------------------------------------------------- the PDFs

def chrome():
    for p in [os.environ.get("CHROME", ""),
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium",
              "/usr/bin/google-chrome", "/usr/bin/chromium"]:
        if p and os.path.exists(p):
            return p
    sys.exit("songbook: the PDFs need Google Chrome; set CHROME to its path")


def print_pdf(html_text, pdf_path):
    tmp = tempfile.mkdtemp(prefix="songbook-")
    try:
        src = os.path.join(tmp, "book.html")
        with open(src, "w", encoding="utf-8") as f:
            f.write(html_text)
        subprocess.run([chrome(), "--headless", "--disable-gpu", "--no-first-run",
                        f"--user-data-dir={os.path.join(tmp, 'profile')}",
                        "--no-pdf-header-footer", "--virtual-time-budget=15000",
                        "--allow-file-access-from-files",
                        f"--print-to-pdf={pdf_path}", "file://" + src],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if not os.path.exists(pdf_path):
        sys.exit(f"songbook: Chrome made no PDF for {pdf_path}")


def link_pages(pdf_path):
    """{target id: page number} from the contents' links, which Chrome
    keeps as links to the page each id is on."""
    from pypdf import PdfReader
    r = PdfReader(pdf_path)
    out = {}
    dests = r.named_destinations
    for name, d in dests.items():
        try:
            out[str(name).lstrip("/")] = r.get_destination_page_number(d) + 1
        except Exception:
            pass
    return out, len(r.pages)


def build_book(vols, out_pdf):
    """Two passes: the first finds the page of each song for the contents
    and how many Notes pages make the count a multiple of 4."""
    pages, pad = None, 0
    for _ in range(4):
        print_pdf(book_html(vols, pages, pad), out_pdf)
        found, n = link_pages(out_pdf)
        if n % 4 == 0 and found == pages:
            return n
        if found != pages:
            pages = found
        if n % 4:
            pad += (-n) % 4
    found, n = link_pages(out_pdf)
    if n % 4:
        sys.exit(f"songbook: {out_pdf} has {n} pages, not a multiple of 4")
    return n


def impose(src, dst):
    """A booklet: A4 landscape sheets, two A5 pages a side, in the order
    that comes right when the sheets are printed on both sides (flipped on
    the short edge), folded in half and stapled."""
    from pypdf import PdfReader, PdfWriter, PageObject, Transformation
    r = PdfReader(src)
    n = len(r.pages)
    assert n % 4 == 0
    W, H = 841.89, 595.28
    w = PdfWriter()
    for s in range(n // 4):
        for left, right in ((n - 1 - 2 * s, 2 * s), (2 * s + 1, n - 2 - 2 * s)):
            sheet = PageObject.create_blank_page(width=W, height=H)
            for idx, x0 in ((left, 0.0), (right, W / 2)):
                pg = r.pages[idx]
                pw, ph = float(pg.mediabox.width), float(pg.mediabox.height)
                sheet.merge_transformed_page(pg, Transformation().translate(
                    x0 + (W / 2 - pw) / 2 - float(pg.mediabox.left),
                    (H - ph) / 2 - float(pg.mediabox.bottom)))
            w.add_page(sheet)
    with open(dst, "wb") as f:
        w.write(f)
    return n // 2


# ------------------------------------------------------------------ the dump

def dump(vol):
    data = songc.parse_file(os.path.join(ROOT, "songs", vol + ".txt"))
    for song in data["songs"]:
        print("=" * 60)
        print(song["title"])
        parts = song_parts(vol, song)
        if parts is None:
            print("  (no words: played along with)")
            continue
        for bi, block in enumerate(parts):
            print(f"  [{bi + 1}]")
            for kind, lines in block:
                if kind == "chorus-ref":
                    print("    (Chorus)")
                    continue
                if kind == "times":
                    print(f"    (Sung {lines} times)")
                    continue
                for ln in lines:
                    print(("    > " if kind == "chorus" else "    ") + ln)
                print()


PRINT_LIMIT = 60      # pages: a longer book is too thick to fold and staple


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("volumes", nargs="*", help="volumes (default: all, and all-songs)")
    ap.add_argument("--text", action="store_true", help="print the words as text")
    ap.add_argument("--html", metavar="FILE", help="write the HTML of the book instead")
    ap.add_argument("-o", "--out", default=os.path.join(ROOT, "site", "songbooks"))
    args = ap.parse_args()
    vols = args.volumes or VOLUMES
    for v in vols:
        if v not in VOLUMES and v != "all-songs":
            sys.exit(f"songbook: no volume '{v}'")
    if args.text:
        for v in vols:
            if v != "all-songs":
                dump(v)
        return
    if args.html:
        books = [VOLUMES if v == "all-songs" else [v] for v in vols]
        with open(args.html, "w", encoding="utf-8") as f:
            f.write(book_html(books[0]))
        return
    os.makedirs(args.out, exist_ok=True)
    todo = [v for v in vols if v != "all-songs"]
    if not args.volumes or "all-songs" in vols:
        todo.append("all-songs")
    for v in todo:
        book = VOLUMES if v == "all-songs" else [v]
        pdf = os.path.join(args.out, v + ".pdf")
        n = build_book(book, pdf)
        line = f"{v}.pdf: {n} pages"
        printed = os.path.join(args.out, v + "-print.pdf")
        if n <= PRINT_LIMIT:
            sheets = impose(pdf, printed)
            line += f"; {v}-print.pdf: {sheets} sides, {sheets // 2} sheets of A4"
        elif os.path.exists(printed):
            os.remove(printed)
        print(line)


if __name__ == "__main__":
    main()
