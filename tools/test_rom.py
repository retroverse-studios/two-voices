#!/usr/bin/env python3
"""Test a Two Voices cartridge in two emulators and render previews.

  python3 tools/test_rom.py christmas

Reads build/two-voices-<volume>.bin and what the build wrote beside it
(build/<volume>/meta.json and symbols.json). Two emulators run it:

  vcsemu       this project's emulation (tools/vcsemu.py), which can read
               the cartridge's RAM, render frames and record the sound;
  6502.ts      the emulator inside the studio's 2600 checker, independent of
               vcsemu: the checker itself (check.mjs) for timing and
               screenshots of each screen, and tools/check6502.mjs where the
               console's switches or RAM are needed.

Writes build/<volume>/screens/*.png and build/<volume>/audio/*.wav.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import vcsemu  # noqa: E402
import songc  # noqa: E402

CHECKER = os.path.expanduser("~/.claude/skills/atari-2600/scripts/check.mjs")
HARNESS = os.path.join(HERE, "check6502.mjs")

# joystick (SWCHA), fire (INPT4), console switches (SWCHB)
CENTRE, RIGHT, LEFT, DOWN, UP = 0xFF, 0x7F, 0xBF, 0xDF, 0xEF
DIFF_A, DIFF_B = 0x4B, 0x0B          # left difficulty A (pro) or B (amateur)


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg, flush=True)
    if not cond:
        check.failed = True
    return cond


check.failed = False


def riot_timer_check():
    """The 6532 timer drops its first count on the cycle after the write.
    Version 1's emulation dropped it one interval late, so it measured 262
    lines a frame where the hardware (and the studio's checker) gave 260."""
    v = vcsemu.VCS(bytes(4096))
    v.timer = (1000, 10, 64)
    reads = {}
    for t in (1, 64, 65, 1 + 64 * 9, 64 * 10, 1 + 64 * 10, 2 + 64 * 10):
        v.cyc = 1000 + t
        reads[t] = v.intim()
    want = {1: 9, 64: 9, 65: 8, 1 + 64 * 9: 0, 64 * 10: 0, 1 + 64 * 10: 0xFF, 2 + 64 * 10: 0xFE}
    check(reads == want, "vcsemu: the RIOT timer counts as the hardware does")


class Cart:
    """One run of the cartridge in vcsemu, with inputs set frame by frame."""
    made = []                  # every emulation run, for the stack check

    def __init__(self, ctx, swchb=DIFF_A, bank=0):
        self.ctx = ctx
        self.vcs = vcsemu.VCS(ctx.rom, bank)
        Cart.made.append(self.vcs)
        self.script = {}
        self.swchb = swchb
        self.vcs.inputs = lambda f: self.script.get(f, (CENTRE, 0x80, self.swchb))
        self.screens = []          # screen at the end of each frame
        self.bad = []              # (frame, lines, visible) that were not 262 / 192
        self.hooks = []

    def ram(self, name, off=0):
        return self.vcs.ram[self.ctx.sym[name] + off - 0x80]

    def frame(self):
        return len(self.vcs.frames)

    def press(self, at, swcha=CENTRE, fire=False, swchb=None, n=2):
        for f in range(at, at + n):
            self.script[f] = (swcha, 0x00 if fire else 0x80, self.swchb if swchb is None else swchb)

    def _on_frame(self, v, i):
        fr = v.frames[i]
        self.screens.append(self.ram("SCREEN"))
        if i == 0:
            v.low_sp = 0xFF            # the start-up clears RAM through the stack
        if i >= 2:
            n = vcsemu.frame_lines(fr)
            spans = vcsemu.visible_range(fr)
            vis = spans[0][1] - spans[0][0] if len(spans) == 1 else None
            if n != 262 or vis != 192:
                self.bad.append((i, n, vis, self.screens[-1]))
        for h in self.hooks:
            h(self, i)

    def run(self, n):
        self.vcs.run_frames(n, self._on_frame)

    def run_until(self, cond, limit):
        for _ in range(limit):
            self.run(1)
            if cond(self):
                return True
        return False

    def tap(self, swcha=CENTRE, fire=False, swchb=None, wait=8):
        """Press for 2 frames from the next frame, then run `wait` frames."""
        self.press(self.frame() + 1, swcha, fire, swchb)
        self.run(2 + wait)


class Ctx:
    def __init__(self, volume):
        self.volume = volume
        self.rom_path = os.path.join(ROOT, "build", f"two-voices-{volume}.bin")
        self.rom = open(self.rom_path, "rb").read()
        work = os.path.join(ROOT, "build", volume)
        self.work = work
        self.meta = json.load(open(os.path.join(work, "meta.json")))
        syms = json.load(open(os.path.join(work, "symbols.json")))
        self.sym = syms["logic"]
        self.banks = syms.get("banks", [])
        self.layout = syms["layout"]
        self.screens_dir = os.path.join(work, "screens")
        self.audio_dir = os.path.join(work, "audio")
        os.makedirs(self.screens_dir, exist_ok=True)
        os.makedirs(self.audio_dir, exist_ok=True)
        self.nsongs = len(self.meta["songs"])
        so = self.layout["shared_org"]
        self.digit_of = {(so + 5 * k) & 0xFF: ch for k, ch in enumerate(songc.WIDE_ORDER)}
        self.timing = {}            # screen name -> [vcsemu frames, 6502.ts frames, bad]
        # verses in the song file, counted apart from the compiler
        self.verses_in_file = []
        for line in open(os.path.join(ROOT, "songs", f"{volume}.txt"), encoding="utf-8"):
            if line.startswith("song:"):
                self.verses_in_file.append(0)
            elif self.verses_in_file and re.match(r"(words|verse):", line):
                self.verses_in_file[-1] += 1

    def c(self, name):
        return self.sym[name]


SCREEN_NAMES = ["title", "menu", "sing", "play", "result", "pick"]


def tally(ctx, cart, label):
    """Record vcsemu's line counts by screen."""
    for i, s in enumerate(cart.screens[2:], 2):
        name = SCREEN_NAMES[s] if s < len(SCREEN_NAMES) else str(s)
        t = ctx.timing.setdefault(name, [0, 0, 0, 0])
        t[0] += 1
    for i, n, vis, s in cart.bad:
        t = ctx.timing.setdefault(SCREEN_NAMES[s], [0, 0, 0, 0])
        t[2] += 1
    check(not cart.bad, f"vcsemu, {label}: every frame 262 lines with 192 visible "
          f"({len(cart.screens)} frames; wrong: {cart.bad[:3]})")


def to_menu(ctx, swchb=DIFF_A):
    cart = Cart(ctx, swchb)
    cart.run(40)
    cart.tap(fire=True, wait=6)
    return cart


def choose(cart, song, mode):
    """From the menu: move down to the song, set the mode."""
    for _ in range(song):
        cart.tap(DOWN, wait=4)
    cart.tap(RIGHT if mode else LEFT, wait=4)


# ---------------------------------------------------------------------- menu

def test_menu(ctx):
    n = ctx.nsongs
    cart = Cart(ctx)
    cart.run(30)
    check(cart.ram("SCREEN") == ctx.c("SC_TITLE"), "title screen at power-on")
    audible = sum(1 for fr in cart.vcs.frames[2:] for w in fr["writes"] if w[1] == 0x19 and w[2])
    check(audible > 0, "the title plays a tune")
    cart.tap(fire=True)
    check(cart.ram("SCREEN") == ctx.c("SC_MENU") and cart.ram("SONG") == 0 and cart.ram("MODE") == 0,
          "fire on the title goes to the menu: song 1, SING")
    steps = []
    for swcha, want_song, want_mode, label in (
            (DOWN, 1, 0, "down: next song"), (DOWN, 2 % n, 0, "down again"),
            (UP, 1, 0, "up: previous song"), (UP, 0, 0, "up again"), (UP, n - 1, 0, "up from song 1 wraps to the last"),
            (DOWN, 0, 0, "down from the last wraps to song 1"),
            (RIGHT, 0, 1, "right: PLAY"), (RIGHT, 0, 2, "right again: PICTURE"),
            (RIGHT, 0, 2, "right on PICTURE stays"), (LEFT, 0, 1, "left: PLAY"),
            (LEFT, 0, 0, "left: SING"), (LEFT, 0, 0, "left on SING stays")):
        cart.tap(swcha)
        steps.append(check(cart.ram("SONG") == want_song and cart.ram("MODE") == want_mode,
                           f"menu, {label} (song {cart.ram('SONG') + 1}, mode {cart.ram('MODE')})"))
    cart.tap(swchb=DIFF_A & ~2)       # Select
    check(cart.ram("SONG") == 1 % n and cart.ram("SCREEN") == ctx.c("SC_MENU"),
          "Game Select moves to the next song")
    # menu shows the song's number and title
    ok = all(cart.ram("SLOTB", k) == ctx.meta["songs"][1 % n]["title_desc"][k - 1][0] and
             cart.ram("SLOTL", k) == ctx.meta["songs"][1 % n]["title_desc"][k - 1][1] for k in (1, 2, 3))
    check(ok, "the menu shows the chosen song's title")
    cart.tap(UP)
    cart.tap(fire=True)
    check(cart.ram("SCREEN") == ctx.c("SC_SING"), "fire on the menu starts SING")
    v0 = ctx.meta["songs"][0]["verses"][0]
    ok = all(cart.ram("SLOTB", k) == v0["line_desc"][k][0] and cart.ram("SLOTL", k) == v0["line_desc"][k][1]
             and cart.ram("SLOTH", k) == v0["line_desc"][k][2] for k in (0, 1))
    check(ok, "SING starts with the first two lines of words")
    cart.run(200)
    cart.tap(swchb=DIFF_A & ~1)       # Reset
    check(cart.ram("SCREEN") == ctx.c("SC_MENU") and cart.ram("SONG") == 0,
          "Game Reset in SING returns to the menu, same song")
    cart.tap(RIGHT)
    cart.tap(fire=True)
    check(cart.ram("SCREEN") == ctx.c("SC_PLAY"), "fire with PLAY chosen starts PLAY")
    cart.run(150)
    cart.tap(swchb=DIFF_A & ~1)
    check(cart.ram("SCREEN") == ctx.c("SC_MENU"), "Game Reset in PLAY returns to the menu")
    tally(ctx, cart, "title, menu, SING and PLAY with the controls")


# ---------------------------------------------------------------------- sing

def text_at(rows, y, x0, bitmap, bg):
    """Does the 48x5 bitmap (rows doubled) sit at (x0, y) of the frame?"""
    for r in range(5):
        for dy in (0, 1):
            line = rows[y + 2 * r + dy]
            for x in range(48):
                if (line[x0 + x] != bg) != bool(bitmap[r][x]):
                    return False
    return True


def find_all_text(rows, bitmap, bg, xs=range(50, 67)):
    return [(x0, y) for y in range(len(rows) - 10) for x0 in xs if text_at(rows, y, x0, bitmap, bg)]


def find_text(rows, bitmap, bg, xs=range(50, 67)):
    for y in range(len(rows) - 10):
        for x0 in xs:
            if text_at(rows, y, x0, bitmap, bg):
                return x0, y
    return None


def find_ball(rows, colour, y0, y1):
    pts = [(x, y) for y in range(y0, y1) for x, c in enumerate(rows[y]) if c == colour]
    if not pts:
        return None
    xs = sorted({p[0] for p in pts})
    ys = sorted({p[1] for p in pts})
    return xs[0], xs[-1] - xs[0] + 1, ys[0], ys[-1] - ys[0] + 1


def sing_song(ctx, k, pixel_checks=3):
    """SING song k all the way through. Checks the ball at every note."""
    meta = ctx.meta["songs"][k]
    cart = to_menu(ctx)
    choose(cart, k, 0)
    start = cart.frame() + 1
    cart.press(start, fire=True)
    state = {"verse": None, "base": None, "prev": None, "notes": 0, "bad": [], "shots": [],
             "counts": [], "times": []}
    rest = ctx.c("BANDH") - ctx.c("BALLH")

    def hook(c, i):
        if c.ram("SCREEN") != ctx.c("SC_SING"):
            return
        ptr = c.ram("LYRL") | c.ram("LYRH") << 8
        vi = c.ram("VERSE")
        if vi != state["verse"]:
            state["verse"] = vi
            state["base"] = ptr
            state["counts"].append(0)
            state["times"].append([])
        n = ptr - state["base"]
        if n != state["prev"] and n > 0:
            note = n - 1
            v = meta["verses"][vi]
            if note < len(v["x"]):
                state["notes"] += 1
                state["counts"][-1] += 1
                state["times"][-1].append(i)
                line = v["line"][note]
                want = (ctx.c("BALLX0") + v["x"][note], rest, line & 1)
                got = (c.ram("BALLPOS"), c.ram("BALLLINE"), c.ram("BALLSLOT"))
                s = line & 1
                shown = [c.ram("SLOTB", s), c.ram("SLOTL", s), c.ram("SLOTH", s)]
                if got != want or shown != v["line_desc"][line]:
                    state["bad"].append((vi, note, want, got, shown, v["line_desc"][line]))
                if len(state["shots"]) < pixel_checks and (note in (2, 3) or v["hold"][note]):
                    if not state["shots"] or state["shots"][-1][0] < i - 30:
                        state["shots"].append((i, vi, note))
        state["prev"] = n

    cart.hooks.append(hook)
    cart.run(3)
    ok = cart.run_until(lambda c: c.ram("SCREEN") == ctx.c("SC_MENU"), 60 * 60 * 6)
    end = cart.frame()
    nv = len(meta["verses"])
    check(len(state["counts"]) == nv == ctx.verses_in_file[k],
          f"SING {meta['title']}: every verse is sung ({len(state['counts'])} of the "
          f"{ctx.verses_in_file[k]} in the song file)")
    check(ok and state["counts"] == [len(v["x"]) for v in meta["verses"]],
          f"SING {meta['title']}: {nv} verse{'s' if nv > 1 else ''}, every note reached "
          f"({state['counts']}), then back to the menu")
    # each verse plays its own tune: the notes start when that tune says
    late = [vi + 1 for vi, (t, v) in enumerate(zip(state["times"], meta["verses"]))
            if [f - t[0] for f in t] != [f - v["starts"][0] for f in v["starts"]]]
    tunes = len({v["tune"] for v in meta["verses"]})
    check(not late, f"SING {meta['title']}: every verse's notes start on its tune's beats "
          f"({tunes} tune{'s' if tunes > 1 else ''}; wrong in verses {late})")
    check(cart.ram("SONG") == (k + 1) % ctx.nsongs, f"SING {meta['title']}: the menu has the next song chosen")
    check(not state["bad"], f"SING {meta['title']}: the ball lands on each syllable's centre as its note "
          f"starts, over the right line ({state['notes']} notes; wrong: {state['bad'][:2]})")
    # pixels: the words and the ball where they should be, in vcsemu's picture
    bg = None
    for i, vi, note in state["shots"]:
        rows, _ = vcsemu.render_rows(cart.vcs.frames, i)
        bg = rows[-1][0]
        v = meta["verses"][vi]
        line = v["line"][note]
        bitmap, _ = songc.render_line(v["lines"][line], "")
        found = find_all_text(rows, bitmap, bg)
        if not check(bool(found), f"SING {meta['title']}, verse {vi + 1} note {note + 1}: "
                     f"'{v['lines'][line]}' is drawn"):
            continue
        x0, y = found[line & 1] if len(found) > 1 else found[0]
        ball = find_ball(rows, ctx.c("BALLCOL"), y - 17, y)
        want = x0 + v["x"][note]
        check(ball is not None and ball[1] == 4 and ball[0] + 2 == want,
              f"SING {meta['title']}, verse {vi + 1} note {note + 1}: the ball's centre is over "
              f"the syllable's centre (ball {ball}, syllable centre x {want})")
    if k == 0 and state["shots"]:
        vcsemu.render(cart.vcs.frames, state["shots"][0][0],
                      os.path.join(ctx.screens_dir, "vcsemu-sing.png"))
    # audio: the song as the cartridge plays it in SING
    name = f"{k + 1:02d}-{slug(meta['title'])}.wav"
    secs = vcsemu.synth(cart.vcs.frames[start:end], os.path.join(ctx.audio_dir, name))
    print(f"     audio: {name}, {secs:.0f} s")
    tally(ctx, cart, f"SING {meta['title']}")


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


# ---------------------------------------------------------------------- play

def play_song(ctx, k, swchb, how, offset=0, only=None):
    """PLAY song k. how: 'perfect' (fire on every note, joystick on its lane),
    'centre' (fire on every note, joystick centred), 'none'."""
    meta = ctx.meta["songs"][k]
    cart = to_menu(ctx, swchb)
    choose(cart, k, 1)
    cart.tap(fire=True, wait=0)
    p = None
    for _ in range(5):
        if cart.ram("SCREEN") == ctx.c("SC_PLAY"):
            break
        cart.run(1)
    # The first PLAY frame is the one after GoPlay; the music's frame 0 is
    # LEAD frames later.
    first = cart.frame() - 1
    while cart.vcs.frames and cart.screens[first - 1] == ctx.c("SC_PLAY"):
        first -= 1
    t0 = first + 1 + ctx.c("LEAD")
    if how != "none":
        for j, (s, lane) in enumerate(zip(meta["starts"], meta["lanes"])):
            if only is not None and j not in only:
                continue
            f = t0 + s + offset
            stick = (LEFT, CENTRE, RIGHT)[lane] if how == "perfect" else CENTRE
            cart.script[f] = (stick, 0x00, swchb)
            cart.script[f - 1] = (stick, 0x80, swchb)
    audv = {0: [], 1: []}

    def hook(c, i):
        if c.ram("SCREEN") == ctx.c("SC_PLAY") and c.ram("COUNTIN") == 0:
            for _, reg, v in c.vcs.frames[i]["writes"]:
                if reg in (0x19, 0x1A):
                    audv[reg - 0x19].append(v)
    cart.hooks.append(hook)
    ok = cart.run_until(lambda c: c.ram("SCREEN") == ctx.c("SC_RESULT"), 60 * 60 * 3)
    hits, best = cart.ram("HITS"), cart.ram("BEST")
    buf = [ctx.digit_of.get(cart.ram("WIDEBUF", j), "?") for j in range(24)]
    shown = ["".join(buf[r * 6:r * 6 + 6]).strip() for r in range(4)]
    return cart, ok, hits, best, shown, audv


def test_play(ctx, k):
    meta = ctx.meta["songs"][k]
    total = meta["notes"]
    title = meta["title"]
    mids = sum(1 for lane in meta["lanes"] if lane == 1)
    cart, ok, hits, best, shown, audv = play_song(ctx, k, DIFF_A, "perfect")
    check(ok and hits == total and best == total and shown == [str(total), str(total), "100%", str(total)],
          f"PLAY {title}, difficulty A: fire on every note in its lane scores {hits} of {total}, "
          f"the result screen shows {shown}")
    check(any(audv[0]), f"PLAY {title}: hit notes are heard")
    cart.run(60)
    check(cart.ram("SCREEN") == ctx.c("SC_RESULT"), f"PLAY {title}: the result stays until fire")
    tally(ctx, cart, f"PLAY {title} (perfect) and the result")
    shot = cart.frame() - 1
    vcsemu.render(cart.vcs.frames, shot, os.path.join(ctx.screens_dir, "vcsemu-result.png"))

    for off in (-4, 5):
        cart, ok, hits, *_ = play_song(ctx, k, DIFF_A, "perfect", off)
        check(hits == total, f"PLAY {title}: fire {abs(off)} frames {'early' if off < 0 else 'late'} "
              f"still hits every note ({hits} of {total})")
    alone = [j for j, s in enumerate(meta["starts"])
             if all(not 0 < t - s <= 24 for t in meta["starts"])]
    cart, ok, hits, *_ = play_song(ctx, k, DIFF_A, "perfect", 12, only=alone)
    check(hits == 0, f"PLAY {title}: fire 12 frames late misses the note ({hits} hits from "
          f"{len(alone)} presses, each late for a note with no other note just after it)")

    cart, ok, hits, best, shown, audv = play_song(ctx, k, DIFF_A, "centre")
    check(hits == mids, f"PLAY {title}, difficulty A: joystick centred hits only the middle "
          f"lane's {mids} notes ({hits})")

    cart, ok, hits, best, shown, audv = play_song(ctx, k, DIFF_B, "centre")
    check(ok and hits == total and shown[2] == "100%",
          f"PLAY {title}, difficulty B (one lane): fire alone on every note scores {shown[2]}")

    cart, ok, hits, best, shown, audv = play_song(ctx, k, DIFF_A, "none")
    check(ok and hits == 0 and shown[2] == "0%" and best == 0,
          f"PLAY {title}: no input scores {shown[2]}, best streak {best}")
    check(not any(audv[0]) and any(audv[1]),
          f"PLAY {title}: with every note missed the melody is silent and the bass plays")
    tally(ctx, cart, f"PLAY {title} (no input)")


# ------------------------------------------------------------ pictures

def poke(cart, name, value, off=0):
    cart.vcs.ram[cart.ctx.sym[name] + off - 0x80] = value


def rom_byte(ctx, bank, label, idx=0):
    addr = ctx.banks[bank][label] + idx
    return ctx.rom[4096 * bank + addr - 0xF000]


def name_shown(cart):
    return [cart.ram("NAMEBUF", k) for k in range(30)]


def name_wanted(text):
    if "&" in text:
        return None             # the words' font has no &; the chooser's has
    return songc.line_bytes(songc.render_line(text, "")[0])


def open_chooser(ctx):
    cart = to_menu(ctx)
    cart.tap(RIGHT, wait=4)
    cart.tap(RIGHT, wait=4)
    cart.tap(fire=True, wait=10)
    return cart


def test_pictures(ctx):
    pm = ctx.meta["pictures"]
    items, pages = pm["items"], pm["pages"]
    n = len(items)
    cart = open_chooser(ctx)
    want = name_wanted("AUTO")
    check(cart.ram("SCREEN") == ctx.c("SC_PICK") and cart.ram("PKCUR") == 0 and name_shown(cart) == want,
          "fire on PICTURE opens the chooser at AUTO, with its name drawn")
    vcsemu.render(cart.vcs.frames, cart.frame() - 1, os.path.join(ctx.screens_dir, "vcsemu-pick-0.png"))

    # RIGHT through every item, page by page, and round to AUTO again
    bad, shot_pages = [], {0}
    for k in range(1, n + 1):
        cart.tap(RIGHT, wait=8)
        w = k % n
        pg = max(p for p in range(len(pages)) if pages[p]["first"] <= w)
        nm = name_wanted(items[w]["name"])
        got = (cart.ram("PKCUR"), cart.ram("PKPAGE"), cart.ram("PKCELL"))
        if got != (w, pg, w - pages[pg]["first"]) or (nm is not None and name_shown(cart) != nm):
            bad.append((w, items[w]["name"], got))
        if pg not in shot_pages:
            shot_pages.add(pg)
            vcsemu.render(cart.vcs.frames, cart.frame() - 1,
                          os.path.join(ctx.screens_dir, f"vcsemu-pick-{pg}.png"))
    check(not bad, f"chooser: RIGHT steps through all {n} pictures on {len(pages)} pages and back "
          f"to AUTO, each with its page, place and name ({bad[:3]})")
    cart.tap(LEFT, wait=8)
    check(cart.ram("PKCUR") == n - 1, "chooser: LEFT from AUTO goes to the last picture")
    cart.tap(RIGHT, wait=4)

    # a scene: RIGHT once, fire
    cart.tap(RIGHT, wait=4)
    cart.tap(fire=True, wait=4)
    check(cart.ram("SCREEN") == ctx.c("SC_MENU") and cart.ram("PICSEL") == 1 and
          cart.ram("PICBANK") == ctx.c("SCNBANK") and cart.ram("PICKERN") == ctx.c("K_SCENE"),
          f"chooser: fire on {items[1]['name']} chooses it and goes back to the menu, which shows it")

    # a sprite, BIG: to the first sprite, down to the TILE / BIG line, right, fire
    first = pm["first_spr"]
    cart.tap(RIGHT, wait=4)
    cart.tap(RIGHT, wait=4)
    cart.tap(fire=True, wait=10)
    check(cart.ram("PKCUR") == 1 and cart.ram("PKROW") == 0,
          "chooser: opens again at the picture chosen")
    for _ in range(first - 1):
        cart.tap(RIGHT, wait=4)
    for _ in range(4):                  # down the rows, then to the TILE / BIG line
        if cart.ram("PKROW"):
            break
        cart.tap(DOWN, wait=4)
    cur = cart.ram("PKCUR")
    at_opt = cart.ram("PKROW") == 1 and cart.ram("PKOPTL") == ctx.c("CL_OPTTILE") and cur >= first
    cart.tap(RIGHT, wait=4)
    big = cart.ram("PKOPTL") == ctx.c("CL_OPTBIG") and cart.ram("PKOPT") == 1
    cart.tap(UP, wait=4)
    back = cart.ram("PKROW") == 0 and cart.ram("PKCUR") == cur
    cart.tap(DOWN, wait=4)
    big = big and cart.ram("PKROW") == 1 and cart.ram("PKOPTL") == ctx.c("CL_OPTBIG")
    cart.tap(fire=True, wait=4)
    check(at_opt and big and back and cart.ram("PICSEL") == cur | 0x80 and
          cart.ram("SCREEN") == ctx.c("SC_MENU") and
          cart.ram("PICBANK") == ctx.c("SPRBANK") and cart.ram("PICKERN") == ctx.c("K_PAIR"),
          f"chooser: DOWN to the TILE / BIG line, RIGHT for BIG, UP and back, fire: "
          f"{items[cur]['name']} shown BIG (picSel ${cart.ram('PICSEL'):02X})")
    tally(ctx, cart, "the chooser, every picture by RIGHT, a scene and a BIG sprite chosen")

    # every picture on the title, the menu and in SING: lines a frame
    plain = [k for k in range(n)]
    sel = plain + [k | 0x80 for k in range(first, n)]
    shots = {"vcsemu-band-auto": 0}
    for k in range(1, first):
        shots[f"vcsemu-band-{items[k]['name'].lower().replace(' ', '-')}"] = k
    shots["vcsemu-band-tile"] = first
    shots["vcsemu-band-big"] = first | 0x80
    for where in ("title", "menu", "sing"):
        cart = Cart(ctx)
        cart.run(30)
        if where != "title":
            cart.tap(fire=True, wait=6)
        if where == "sing":
            cart.tap(fire=True, wait=6)
        for v in sel:
            poke(cart, "PICSEL", v)
            cart.run(3)
            if where == "sing":
                for name, sv in shots.items():
                    if sv == v:
                        vcsemu.render(cart.vcs.frames, cart.frame() - 1,
                                      os.path.join(ctx.screens_dir, f"{name}.png"))
        tally(ctx, cart, f"every picture ({len(sel)}, sprites as tiles and BIG) on the {where} screen")

    # the title's parades take turns; each sets up its own sprites
    cart = Cart(ctx)
    cart.run(20)
    ok = []
    for p, par in enumerate(pm["parades"]):
        poke(cart, "FRAMEHI", 2 * p)
        cart.run(2)
        a = pm["sprites"].index(par["a"])
        nus = {1: 0, 2: 1, 3: 3}[par["na"]]
        ok.append(cart.ram("PARADE", 4) == rom_byte(ctx, 1, "SPRCL", a) and
                  cart.ram("PARADE", 5) == rom_byte(ctx, 1, "SPRCH", a) and
                  cart.ram("PARN0") & 7 == nus)
        x0 = cart.ram("PARX0")
        cart.run(16)
        ok[-1] = ok[-1] and cart.ram("PARX0") != x0
        vcsemu.render(cart.vcs.frames, cart.frame() - 1,
                      os.path.join(ctx.screens_dir, f"vcsemu-parade-{p + 1}.png"))
    check(all(ok), f"title: each of the {len(ok)} parades shows its own sprites and moves ({ok})")
    tally(ctx, cart, "the title's parades")


# ------------------------------------------------------------ the checker

def run_checker(ctx, args, name, frames):
    """The studio's checker, unchanged: timing, and a screenshot at the end."""
    if not (shutil.which("node") and os.path.exists(CHECKER)):
        print(f"SKIP independent checker ({name}): node or the checker is not installed")
        return
    with tempfile.TemporaryDirectory() as tmp:
        rom = os.path.join(tmp, "rom.bin")
        shutil.copy(ctx.rom_path, rom)
        out = subprocess.run(["node", CHECKER, rom, "--frames", str(frames)] + args,
                             capture_output=True, text=True).stdout
        png = os.path.join(tmp, "rom.png")
        if os.path.exists(png):
            shutil.copy(png, os.path.join(ctx.screens_dir, f"{name}.png"))
    m = re.search(r"TIMING.*", out)
    ok = bool(re.search(r"TIMING OK: every frame was exactly 262 lines", out))
    t = ctx.timing.setdefault(name, [0, 0, 0, 0])
    t[1] += frames - 20
    check(ok, f"checker, {name} screen ({frames} frames): {m.group(0) if m else out.strip()[:200]}")


def run_harness(ctx, args, frames, peek=()):
    if not (shutil.which("node") and os.path.exists(CHECKER)):
        return None
    out = subprocess.run(["node", HARNESS, ctx.rom_path, "--frames", str(frames),
                          "--peek", ",".join(str(p) for p in peek) or "128", "--out", ctx.screens_dir] + args,
                         capture_output=True, text=True)
    if out.returncode:
        print(out.stderr)
        return None
    return json.loads(out.stdout)


def taps_to(ctx, song, mode):
    """Checker taps: title -> menu -> song -> mode -> start. Returns (taps, frame started)."""
    taps, f = ["fire@40-42"], 70
    for _ in range(song):
        taps.append(f"down@{f}-{f + 2}")
        f += 12
    if mode:
        taps.append(f"right@{f}-{f + 2}")
        f += 12
    taps.append(f"fire@{f}-{f + 2}")
    return taps, f


def independent(ctx, k_play):
    """The studio's checker on every screen, and the harness for the switches."""
    run_checker(ctx, [], "title", 200)
    taps, f = taps_to(ctx, 2 % ctx.nsongs, 0)
    run_checker(ctx, [a for t in taps[:-1] for a in ("--tap", t)], "menu", f + 30)
    sing = ctx.meta["songs"][0]
    taps, f = taps_to(ctx, 0, 0)
    run_checker(ctx, [a for t in taps for a in ("--tap", t)], "sing", f + 60 + sing["starts"][6])
    taps, f = taps_to(ctx, 0, 1)
    run_checker(ctx, [a for t in taps for a in ("--tap", t)], "play", f + 3 + ctx.c("LEAD") + 200)
    song = ctx.meta["songs"][k_play]
    taps, f = taps_to(ctx, k_play, 1)
    run_checker(ctx, [a for t in taps for a in ("--tap", t)], "result",
                f + 3 + ctx.c("LEAD") + song["length"] + 45 + 60)

    # the pictures in 6502.ts: the chooser, then a choice of each kind in SING
    pm = ctx.meta["pictures"]
    base = ["fire@40-42", "right@70-72", "right@82-84", "fire@94-96"]
    run_checker(ctx, [a for t in base for a in ("--tap", t)], "pick", 200)
    picks = [("scene", 1, False), ("pattern-rainbow", pm["first_pat"], False),
             ("pattern-maze", pm["first_pat"] + 5, False), ("pattern-flash", pm["first_pat"] + 4, False),
             ("sprite-tile", pm["first_spr"], False), ("sprite-big", pm["first_spr"], True)]
    for label, item, big in picks:
        taps, f = list(base), 130
        for _ in range(item):
            taps.append(f"right@{f}-{f + 2}")
            f += 10
        if big:
            for _ in range(3):
                taps.append(f"down@{f}-{f + 2}")
                f += 10
            taps.append(f"right@{f}-{f + 2}")
            f += 10
        taps.append(f"fire@{f}-{f + 2}")     # chosen: back to the menu (mode PICTURE)
        f += 12
        taps.append(f"left@{f}-{f + 2}")
        f += 12
        taps.append(f"left@{f}-{f + 2}")
        f += 12
        taps.append(f"fire@{f}-{f + 2}")     # SING
        run_checker(ctx, [a for t in taps for a in ("--tap", t)], f"sing-{label}", f + 150)

    # the harness: every screen, the console switches, the ball's landing
    peek = [ctx.c(n) for n in ("SCREEN", "SONG", "MODE", "ONELANE", "LYRL", "BALLPOS", "HITS")]
    taps, f = taps_to(ctx, 0, 0)
    tap_args = [a for t in taps for a in ("--tap", t)]
    d = run_harness(ctx, tap_args + ["--tap", f"select@{f + 120}-{f + 122}", "--diff", "A"],
                    f + 200, peek)
    if d is None:
        print("SKIP harness: node or 6502.ts not found")
        return
    want = {"F8": "F8", "F6": "F6", "F4": "F4"}[ctx.meta["scheme"]]
    check(want in d["type"], f"6502.ts reads the cartridge as {want} ({d['type']})")
    if shutil.which("stella"):
        info = subprocess.run(["stella", "-rominfo", ctx.rom_path], capture_output=True, text=True).stdout
        m = re.search(r"Bankswitch Type:\s*(\S+)", info)
        check(m and m.group(1).rstrip("*") == want, f"Stella reads the cartridge as {want} "
              f"({m.group(1) if m else info.strip()[:80]})")
    lines = d["lines"][2:]
    check(set(lines) == {262}, f"6502.ts (harness), title to SING to Select: every frame 262 lines "
          f"({len(lines)} frames)")
    scr = [r[0] for r in d["ram"]]
    check(ctx.c("SC_SING") in scr and scr[-1] == ctx.c("SC_MENU") and d["ram"][-1][1] == 1,
          "6502.ts (harness): Game Select in SING goes to the menu with song 2 chosen")
    # ball landing in 6502.ts: find a note start, then screenshot that frame
    lyr = [r[4] for r in d["ram"]]
    sing_frames = [j for j in range(1, len(scr)) if scr[j] == ctx.c("SC_SING")]
    starts = [j for j in sing_frames if lyr[j] != lyr[j - 1]]
    if len(starts) > 4:
        j = starts[4]
        note = 3        # the 4th change after the first fetch
        d2 = run_harness(ctx, tap_args + ["--shot", f"harness-sing@{j + 1}"], j + 3, peek)
        x = sing["verses"][0]["x"]
        n = None
        for cand in range(len(x)):
            if ctx.c("BALLX0") + x[cand] == d2["ram"][j][5]:
                n = cand
                break
        check(d2["ram"][j][5] in [ctx.c("BALLX0") + v for v in x],
              f"6502.ts (harness): at a note start the ball is at a syllable's centre "
              f"(ballPos {d2['ram'][j][5]})")
        shot = os.path.join(ctx.screens_dir, "harness-sing.png")
        if os.path.exists(shot):
            check_shot_ball(ctx, shot, sing, d2["ram"][j][5])
    for diff, want in (("A", 0), ("B", 1)):
        taps, f = taps_to(ctx, 0, 1)
        d = run_harness(ctx, [a for t in taps for a in ("--tap", t)] +
                        ["--diff", diff, "--shot", f"play-difficulty-{diff}@{f + 3 + ctx.c('LEAD') + 200}"],
                        f + ctx.c("LEAD") + 210, peek)
        check(set(d["lines"][2:]) == {262} and d["ram"][-1][3] == want,
              f"6502.ts (harness), PLAY with the left difficulty at {diff}: "
              f"{'one lane' if want else 'three lanes'}, every frame 262 lines")


def check_shot_ball(ctx, path, sing, ballpos):
    """In 6502.ts's picture, is the ball's centre over the syllable's centre?
    The ball is the only thing drawn as a single 4-pixel run on its lines."""
    from PIL import Image
    im = Image.open(path).convert("RGB")
    w, h = im.size
    sx, sy = w // 160, 2
    px = [[im.getpixel((x * sx + 1, y * sy)) for x in range(160)] for y in range(h // sy)]
    bg = px[len(px) // 2][0]
    mask = [[0 if p == bg else 1 for p in r] for r in px]
    at = None
    for text in sing["verses"][0]["lines"][:6]:
        bitmap, _ = songc.render_line(text, "")
        at = find_text(mask, bitmap, 0)
        if at:
            break
    if not check(at is not None, "6502.ts screenshot: the words are drawn as the song file says"):
        return
    x0 = at[0]
    ball = []
    for y, r in enumerate(mask):
        runs = []
        for x, v in enumerate(r):
            if v and (x == 0 or not r[x - 1]):
                runs.append([x, 1])
            elif v:
                runs[-1][1] += 1
        if len(runs) == 1 and runs[0][1] == 4:
            ball.append((y, runs[0][0]))
    xs = {x for _, x in ball}
    check(len(xs) == 1 and len(ball) == 4 and xs.pop() + 2 - x0 == ballpos - ctx.c("BALLX0"),
          f"6502.ts screenshot: the ball's centre is over the syllable's centre "
          f"(ball rows {ball[:1]}, words from x {x0})")


# ---------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("volume")
    ap.add_argument("--quick", action="store_true", help="SING only the first song")
    args = ap.parse_args()
    ctx = Ctx(args.volume)
    print(f"Testing {ctx.rom_path} ({len(ctx.rom)} bytes, {ctx.meta['scheme']}, {ctx.nsongs} songs)")
    riot_timer_check()
    test_menu(ctx)
    test_pictures(ctx)
    songs = range(1) if args.quick else range(ctx.nsongs)
    for k in songs:
        sing_song(ctx, k)
    shortest = min(range(ctx.nsongs), key=lambda k: ctx.meta["songs"][k]["length"])
    test_play(ctx, shortest)
    independent(ctx, shortest)
    low = min(getattr(c, "low_sp", 0xFF) for c in Cart.made)
    check(low >= ctx.c("U") + 55, f"vcsemu: the stack stays above the variables "
          f"(deepest byte ${low:02X}, variables end at ${ctx.c('U') + 55:02X})")
    print("\nLines a frame by screen:")
    for name in SCREEN_NAMES:
        t = ctx.timing.get(name, [0, 0, 0, 0])
        print(f"  {name:7s} vcsemu {t[0]} frames, {t[2]} not 262; checker {t[1]} frames")
    json.dump(ctx.timing, open(os.path.join(ctx.work, "timing.json"), "w"))
    sys.exit(1 if check.failed else 0)


if __name__ == "__main__":
    main()
