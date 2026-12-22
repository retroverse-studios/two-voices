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
        if not os.path.exists(self.rom_path):       # a mix keeps its ROM in its folder
            self.rom_path = os.path.join(ROOT, "build", volume, f"two-voices-{volume}.bin")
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
        songs = os.path.join(ROOT, "songs", f"{volume}.txt")
        if not os.path.exists(songs):
            songs = os.path.join(work, "songs.txt")      # a mix (tools/mix.py)
        for line in open(songs, encoding="utf-8"):
            if line.startswith("song:"):
                self.verses_in_file.append(0)
            elif self.verses_in_file and re.match(r"(words|verse):", line):
                self.verses_in_file[-1] += 1

    def c(self, name):
        return self.sym[name]


SCREEN_NAMES = ["title", "sing", "listen", "play", "result", "pick", "start"]
MODES = ["SING", "PLAY", "LISTEN"]
MODE_LINES = ["MSING", "MPLAY", "MLISTEN"]
HEAD_LINES = ["HSING", "HPLAY", "HLISTEN"]
LEVELS = ["EASY", "NORMAL", "HARD"]
LEVEL_LINES = ["LVEASY", "LVNORM", "LVHARD"]
PLAYLISTS = ["ONE", "ALL", "LOOP ALL", "LOOP ONE"]
PLAYLIST_LINES = ["PLONE", "PLALL", "PLLOOP", "PLLOOPONE"]
STICKS = ["STEP", "HOLD", "CATCH"]
STICK_LINES = ["STSTEP", "STHOLD", "STCATCH"]
# each mode's start screen, its rows from the top (src/rows.inc)
ROWS = [["SONG", "PICTURE", "START"],
        ["SONG", "LEVEL", "STICK", "START"],
        ["SONG", "PLAYLIST", "PICTURE", "START"]]
SELECT = DIFF_A & ~2
RESET = DIFF_A & ~1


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


def to_title(ctx, swchb=DIFF_A):
    cart = Cart(ctx, swchb)
    cart.run(40)
    return cart


def to_start(ctx, mode=0, swchb=DIFF_A, cart=None):
    """From power-on (or the title): right to the mode, fire: its start screen."""
    if cart is None:
        cart = to_title(ctx, swchb)
    while cart.ram("MODE") != mode:
        cart.tap(RIGHT, wait=4)
    cart.tap(fire=True, wait=6)
    return cart


def level(cart):
    return cart.ram("OPTS") & 3


def playlist(cart):
    return cart.ram("OPTS") >> 2 & 3


def stick(cart):
    """STICK: 0 STEP, 1 HOLD, 2 CATCH."""
    return cart.ram("OPTS") >> 4 & 3


FIELDS = {"LEVEL": level, "STICK": stick, "PLAYLIST": playlist}


def row_kind(cart):
    return ROWS[cart.ram("MODE")][cart.ram("STROW")]


def go_row(cart, kind):
    """On a start screen: up or down to the row of this kind."""
    want = ROWS[cart.ram("MODE")].index(kind)
    for _ in range(6):
        if cart.ram("STROW") == want:
            return
        cart.tap(DOWN if cart.ram("STROW") < want else UP, wait=3)


def set_field(cart, kind, value):
    go_row(cart, kind)
    for _ in range(5):
        if FIELDS[kind](cart) == value:
            return
        cart.tap(RIGHT, wait=3)


def set_song(cart, k):
    go_row(cart, "SONG")
    for _ in range(cart.ctx.nsongs + 1):
        if cart.ram("SONG") == k:
            return
        cart.tap(RIGHT, wait=4)


def begin(cart, wait=4):
    """On a start screen: down to START, fire (it acts when fire is let go)."""
    go_row(cart, "START")
    cart.tap(fire=True, wait=wait)


def start_mode(ctx, mode, song=0, lv=1, st=0, pl=None, pic=None, swchb=DIFF_A, wait=4):
    cart = to_start(ctx, mode, swchb)
    set_song(cart, song)
    if mode == 1:
        set_field(cart, "LEVEL", lv)
        set_field(cart, "STICK", st)
    if mode == 2 and pl is not None:
        set_field(cart, "PLAYLIST", pl)
    if pic is not None:
        poke(cart, "PICSEL", pic)
    begin(cart, wait)
    return cart


def lane(cart):
    """PLAY: the catcher's lane bit (1 low, 2 middle, 4 high)."""
    return cart.ram("ONELANE") & 7


def easy_lane(cart):
    return cart.ram("ONELANE") >> 7


def last_rows(cart):
    return vcsemu.render_rows(cart.vcs.frames, cart.frame() - 1)[0]


def line_at(ctx, rows, name, y0=0, y1=999):
    """Where fixed line `name` (CL_...) is drawn in the frame, as (x, y), or None."""
    bitmap = ctx.meta["const_rows"][name]
    for x0, y in find_all_text(rows, bitmap, ctx.c("SKYCOL")):
        if y0 <= y < y1:
            return x0, y
    return None


def write_lines(cart, regs):
    """The lines of the last frame's picture (0 = the first visible line)
    on which the program wrote to any of the TIA registers regs."""
    fr = cart.vcs.frames[-1]
    vis = vcsemu.visible_range(fr)[0][0]
    return sorted({(t - fr["start"]) // 76 - vis for t, reg, v in fr["writes"] if reg in regs})


PF_REGS = (0x0D, 0x0E, 0x0F)            # PF0, PF1, PF2


def hold(cart, swcha=CENTRE, fire=False, n=20):
    """Hold the stick (and fire) for n frames from the next frame, then let go."""
    cart.press(cart.frame() + 1, swcha, fire, n=n)
    cart.run(n)
    cart.run(2)


def held_until(cart, cond, limit=300):
    """Hold fire from the next frame until cond (or limit frames); the frames it took."""
    cart.press(cart.frame() + 1, fire=True, n=limit)
    cart.run(1)
    t0 = cart.frame()
    cart.run_until(cond, limit)
    return cart.frame() - t0


# ---------------------------------------------------------------------- title

def test_title(ctx):
    n = ctx.nsongs
    sc = lambda c: c.ram("SCREEN")
    cart = Cart(ctx)
    cart.run(30)
    check(sc(cart) == ctx.c("SC_TITLE") and cart.ram("MODE") == 0, "title screen at power-on, mode SING")
    audible = sum(1 for fr in cart.vcs.frames[2:] for w in fr["writes"] if w[1] == 0x19 and w[2])
    check(audible > 0, "the title plays a tune")
    rows = last_rows(cart)
    at = line_at(ctx, rows, "MSING")
    check(at is not None and at[1] > 150, f"title: the mode row '< SING >' is drawn at the bottom ({at})")
    for swcha, want, label in ((RIGHT, 1, "right: PLAY"), (RIGHT, 2, "right: LISTEN"),
                               (RIGHT, 0, "right on LISTEN: round to SING"),
                               (LEFT, 2, "left on SING: round to LISTEN"), (LEFT, 1, "left: PLAY"),
                               (LEFT, 0, "left: SING"), (UP, 0, "up changes nothing"),
                               (DOWN, 0, "down changes nothing")):
        cart.tap(swcha, wait=4)
        rows = last_rows(cart)
        others = [line_at(ctx, rows, MODE_LINES[m]) for m in range(3) if m != want]
        check(sc(cart) == ctx.c("SC_TITLE") and cart.ram("MODE") == want
              and line_at(ctx, rows, MODE_LINES[want]) is not None and not any(others),
              f"title, {label} (mode {MODES[cart.ram('MODE')]}, its row drawn, no other)")
    vcsemu.render(cart.vcs.frames, cart.frame() - 1, os.path.join(ctx.screens_dir, "vcsemu-title.png"))
    cart.tap(swchb=SELECT, wait=4)
    check(sc(cart) == ctx.c("SC_TITLE") and cart.ram("MODE") == 1, "title: Game Select steps the mode (PLAY)")
    cart.tap(swchb=SELECT, wait=4)
    cart.tap(swchb=SELECT, wait=4)
    check(cart.ram("MODE") == 0, "title: Game Select rounds from LISTEN to SING")
    for mode in (0, 1, 2):
        while cart.ram("MODE") != mode:
            cart.tap(RIGHT, wait=4)
        cart.tap(fire=True, wait=6)
        rows = last_rows(cart)
        head = line_at(ctx, rows, HEAD_LINES[mode])
        num = songc.render_line(f"SONG {cart.ram('SONG') + 1} OF {ctx.nsongs}", "")[0]
        sy = text_y(ctx, rows, num)
        check(sc(cart) == ctx.c("SC_START") and cart.ram("MODE") == mode and cart.ram("STROW") == 0
              and head is not None and sy is not None and head[1] < sy,
              f"title, fire with {MODES[mode]}: its start screen, the heading {MODES[mode]} above the rows, "
              f"on the SONG row (heading {head}, song line y {sy})")
        cart.tap(swchb=RESET, wait=6)
        check(sc(cart) == ctx.c("SC_TITLE") and cart.ram("MODE") == mode,
              f"{MODES[mode]} start screen: Game Reset goes to the title, the mode kept")
    tally(ctx, cart, "the title: the mode row, Select, fire and Reset")
    # the title keeps the song chosen, and plays song 1's start
    cart = to_start(ctx, 0)
    set_song(cart, 2 % n)
    cart.tap(swchb=RESET, wait=6)
    check(sc(cart) == ctx.c("SC_TITLE") and cart.ram("SONG") == 2 % n and cart.ram("QUIET") == 0,
          f"Reset to the title keeps song {2 % n + 1} chosen, and the tune plays at full volume")
    cart.tap(fire=True, wait=6)
    check(sc(cart) == ctx.c("SC_START") and cart.ram("SONG") == 2 % n,
          "back to the start screen: the same song")


# ---------------------------------------------------------------------- start screens

def marker_on(ctx, rows, xy):
    """Is the start screen's marker (the ball) beside the line drawn at xy?"""
    if xy is None:
        return False
    y = xy[1]
    x = ctx.c("OPTX")
    return all(sum(1 for c in rows[y + dy][x - 4:x + 8] if c == ctx.c("MODECOL")) >= 3 for dy in range(10))


def row_lines(ctx, cart, mode):
    """The fixed line drawn for each row of the mode's start screen (the
    first line of a two-line row), from the settings now."""
    out = []
    for kind in ROWS[mode]:
        if kind == "SONG":
            out.append(None)
        elif kind == "PICTURE":
            out.append("PICTURE")
        elif kind == "PLAYLIST":
            out.append("PLAYLIST")
        elif kind == "LEVEL":
            out.append(LEVEL_LINES[level(cart)])
        elif kind == "STICK":
            out.append(STICK_LINES[stick(cart)])
        else:
            out.append("START")
    return out


def song_row_ok(ctx, cart, rows, k):
    """The SONG row: number and title in the slots, the number line drawn."""
    meta = ctx.meta["songs"][k]
    slots = all(cart.ram("SLOTB", j) == meta["title_desc"][j - 1][0] and
                cart.ram("SLOTL", j) == meta["title_desc"][j - 1][1] for j in (1, 2, 3))
    num = songc.render_line(f"SONG {k + 1} OF {ctx.nsongs}", "")[0]
    return slots and text_y(ctx, rows, num) is not None


def screen_ok(ctx, cart, mode):
    """Every row of the start screen drawn in order, the marker on the chosen
    row only, and FIRE TO PICK under them only on PICTURE with a sprite."""
    rows = last_rows(cart)
    lines = row_lines(ctx, cart, mode)
    at = [line_at(ctx, rows, nm) if nm else None for nm in lines]
    num = songc.render_line(f"SONG {cart.ram('SONG') + 1} OF {ctx.nsongs}", "")[0]
    sy = text_y(ctx, rows, num)
    at[0] = (0, sy) if sy is not None else None
    ys = [a[1] for a in at if a]
    chosen = cart.ram("STROW")
    marks = [r for r in range(len(at)) if at[r] and marker_on(ctx, rows, at[r])]
    pic = cart.ram("PICSEL") & 0x7F
    hint_want = ROWS[mode][chosen] == "PICTURE" and pic >= ctx.meta["pictures"]["first_spr"]
    hint = line_at(ctx, rows, "FIRECHOOSE") is not None
    ok = all(at) and ys == sorted(ys) and marks == [chosen] and hint == hint_want
    ok = ok and song_row_ok(ctx, cart, rows, cart.ram("SONG"))
    if "PLAYLIST" in ROWS[mode]:
        ok = ok and line_at(ctx, rows, PLAYLIST_LINES[playlist(cart)]) is not None
    return ok, at, marks, hint


def test_start(ctx):
    n = ctx.nsongs
    pm = ctx.meta["pictures"]
    items, first = pm["items"], pm["first_spr"]
    sc = lambda c: c.ram("SCREEN")
    cart = to_title(ctx)
    check(level(cart) == 1 and playlist(cart) == 2 and stick(cart) == 0 and cart.ram("PICSEL") == 0,
          "power-on: LEVEL NORMAL, PLAYLIST LOOP ALL, STICK STEP, PICTURE AUTO")
    for mode in (0, 1, 2):
        cart = to_start(ctx, mode)
        ok, at, marks, hint = screen_ok(ctx, cart, mode)
        check(sc(cart) == ctx.c("SC_START") and ok,
              f"{MODES[mode]} start screen: {', '.join(ROWS[mode])} drawn in order, the marker on SONG "
              f"({at}, marker on {marks})")
        vcsemu.render(cart.vcs.frames, cart.frame() - 1,
                      os.path.join(ctx.screens_dir, f"vcsemu-start-{MODES[mode].lower()}.png"))
        q = cart.ram("QUIET")
        audible = sum(1 for fr in cart.vcs.frames[-20:] for w in fr["writes"] if w[1] == 0x19 and w[2])
        check(q == 1 and audible > 0, f"{MODES[mode]} start screen: the song's first bars play quietly")
        # up and down stop at the ends
        nr = len(ROWS[mode])
        seq = [(UP, 0, "up on SONG stays")] + [(DOWN, r, f"down: {ROWS[mode][r]}") for r in range(1, nr)] + \
              [(DOWN, nr - 1, "down on START stays")] + \
              [(UP, r, f"up: {ROWS[mode][r]}") for r in range(nr - 2, -1, -1)]
        bad = []
        for swcha, want, label in seq:
            cart.tap(swcha, wait=3)
            ok, at, marks, hint = screen_ok(ctx, cart, mode)
            if not (cart.ram("STROW") == want and ok):
                bad.append((label, cart.ram("STROW"), at, marks, hint))
        check(not bad, f"{MODES[mode]} start screen: up and down move the marker row by row, "
              f"stopping at the ends, every row drawn each time ({bad[:2]})")
        # SONG: right and left, round both ways; Select the next song
        steps = [(RIGHT, 1 % n, "right: song 2"), (LEFT, 0, "left: song 1"),
                 (LEFT, n - 1, "left on song 1: the last"), (RIGHT, 0, "right on the last: song 1")]
        bad = []
        for swcha, want, label in steps:
            cart.tap(swcha, wait=4)
            ok, *_ = screen_ok(ctx, cart, mode)
            if not (cart.ram("SONG") == want and ok and cart.ram("QUIET") == 1 and cart.ram("MUSICON")):
                bad.append((label, cart.ram("SONG")))
        cart.tap(swchb=SELECT, wait=4)
        ok, *_ = screen_ok(ctx, cart, mode)
        check(not bad and cart.ram("SONG") == 1 % n and sc(cart) == ctx.c("SC_START") and ok,
              f"{MODES[mode]} start screen, SONG: right and left change the song, round both ways, its "
              f"number and title shown and its first bars played; Game Select picks the next song ({bad})")
        # the settings: every value by right, round, and by left, round
        for kind in ROWS[mode]:
            if kind not in FIELDS:
                continue
            nv = 4 if kind == "PLAYLIST" else 3
            go_row(cart, kind)
            v0 = FIELDS[kind](cart)
            got_r, got_l, bad = [], [], []
            for _ in range(nv):
                cart.tap(RIGHT, wait=3)
                got_r.append(FIELDS[kind](cart))
                ok, *_ = screen_ok(ctx, cart, mode)
                if not ok:
                    bad.append(("right", got_r[-1]))
            for _ in range(nv):
                cart.tap(LEFT, wait=3)
                got_l.append(FIELDS[kind](cart))
                ok, *_ = screen_ok(ctx, cart, mode)
                if not ok:
                    bad.append(("left", got_l[-1]))
            want_r = [(v0 + j) % nv for j in range(1, nv + 1)]
            want_l = [(v0 - j) % nv for j in range(1, nv + 1)]
            names = {"LEVEL": LEVELS, "STICK": STICKS, "PLAYLIST": PLAYLISTS}[kind]
            check(got_r == want_r and got_l == want_l and not bad,
                  f"{MODES[mode]} start screen, {kind}: right steps {' > '.join(names[v] for v in got_r)}, "
                  f"left back round, each value's line drawn ({bad[:2]})")
            if kind == "PLAYLIST":
                for v in range(4):
                    set_field(cart, "PLAYLIST", v)
                    vcsemu.render(cart.vcs.frames, cart.frame() - 1, os.path.join(
                        ctx.screens_dir, f"vcsemu-start-playlist-{PLAYLISTS[v].lower().replace(' ', '-')}.png"))
                set_field(cart, "PLAYLIST", 2)
        tally(ctx, cart, f"the {MODES[mode]} start screen, every row and value")

    # PICTURE (SING and LISTEN): AUTO, CYCLE, the scenes, the patterns, the sprites
    values = list(range(first)) + [first]
    for mode in (0, 2):
        cart = to_start(ctx, mode)
        go_row(cart, "PICTURE")
        bad = []
        for j in range(1, len(values) + 1):
            cart.tap(RIGHT, wait=10)
            want = values[j % len(values)]
            nm = name_wanted(items[want]["name"])
            ok, *_ = screen_ok(ctx, cart, mode)
            if cart.ram("PICSEL") != want or (nm is not None and name_shown(cart) != nm) or not ok:
                bad.append((j, items[want]["name"], cart.ram("PICSEL")))
            if mode == 0 and want == first:
                vcsemu.render(cart.vcs.frames, cart.frame() - 1,
                              os.path.join(ctx.screens_dir, "vcsemu-start-sprites.png"))
        check(not bad, f"{MODES[mode]} start screen, PICTURE: right steps through AUTO, CYCLE, the "
              f"{pm['nscenes']} scenes, the patterns and then the sprites (the first sprite, its name), "
              f"round to AUTO, each name drawn ({bad[:3]})")
        cart.tap(LEFT, wait=10)
        a = cart.ram("PICSEL")
        cart.tap(LEFT, wait=10)
        b = cart.ram("PICSEL")
        check(a == first and b == first - 1 and name_shown(cart) == name_wanted(items[first - 1]["name"]),
              f"{MODES[mode]}, PICTURE: left from AUTO goes to the sprites, then the last pattern")
        tally(ctx, cart, f"PICTURE on the {MODES[mode]} start screen")
    # shared between SING and LISTEN
    cart = to_start(ctx, 0)
    go_row(cart, "PICTURE")
    cart.tap(RIGHT, wait=4)
    cart.tap(RIGHT, wait=4)
    cart.tap(swchb=RESET, wait=4)
    cart = to_start(ctx, 2, cart=cart)
    go_row(cart, "PICTURE")
    cart.run(10)
    check(cart.ram("PICSEL") == 2 and name_shown(cart) == name_wanted(items[2]["name"]),
          f"PICTURE chosen on SING's start screen ({items[2]['name']}) shows on LISTEN's too")

    # fire: acts when let go; on START and on any other row it starts the mode
    want_scr = [ctx.c("SC_SING"), ctx.c("SC_PLAY"), ctx.c("SC_LISTEN")]
    for mode in (0, 1, 2):
        for r, kind in enumerate(ROWS[mode]):
            cart = to_start(ctx, mode)
            go_row(cart, kind)
            cart.press(cart.frame() + 1, fire=True, n=20)
            cart.run(18)
            still = sc(cart) == ctx.c("SC_START")
            cart.run(6)
            check(still and sc(cart) == want_scr[mode] and cart.ram("SONG") == 0,
                  f"{MODES[mode]} start screen, fire on {kind}: nothing while held, {MODES[mode]} "
                  f"starts when it is let go")
    # fire on PICTURE holding a sprite opens the chooser
    for mode in (0, 2):
        cart = to_start(ctx, mode)
        go_row(cart, "PICTURE")
        cart.tap(LEFT, wait=10)
        cart.tap(fire=True, wait=10)
        check(sc(cart) == ctx.c("SC_PICK") and cart.ram("PKCUR") == first,
              f"{MODES[mode]} start screen: fire on PICTURE with the sprites opens the chooser at the "
              f"first sprite")
        cart.tap(swchb=SELECT, wait=6)
        check(sc(cart) == ctx.c("SC_START") and cart.ram("SONG") == 1 % n and cart.ram("STROW") == 0,
              "the chooser: Game Select goes back to the start screen with the next song")
        tally(ctx, cart, "fire on PICTURE with a sprite, Select in the chooser")

    # fire held about 2 seconds: the title; let go after that, nothing starts
    for mode in (0, 1, 2):
        cart = to_start(ctx, mode)
        go_row(cart, "START")
        took = held_until(cart, lambda c: c.ram("SCREEN") != ctx.c("SC_START"))
        cart.run(200)
        check(sc(cart) == ctx.c("SC_TITLE") and 105 <= took <= 135 and cart.ram("MODE") == mode,
              f"{MODES[mode]} start screen: fire held from a fresh press goes to the title after {took} "
              f"frames (about 2 seconds); let go there, nothing starts")
        tally(ctx, cart, f"the {MODES[mode]} start screen, fire held to the title")
    cart = to_start(ctx, 0)
    hold(cart, fire=True, n=100)
    check(sc(cart) == ctx.c("SC_SING"), "a start screen: fire held 1.7 seconds and let go still starts")
    # fire held over from the title does not count
    cart = to_title(ctx)
    cart.press(cart.frame() + 1, fire=True, n=260)
    cart.run(250)
    check(sc(cart) == ctx.c("SC_START"), "fire held over from the title, 4 seconds: the start screen stays")
    cart.run(20)
    check(sc(cart) == ctx.c("SC_START"), "and let go: nothing starts (the press began on the title)")
    tally(ctx, cart, "fire held over from the title")


def test_switch(ctx):
    """The left difficulty switch acts when it is moved; PLAY's start screen
    sets LEVEL too; the last change counts."""
    for start, name in ((DIFF_B, "B"), (DIFF_A, "A")):
        cart = Cart(ctx, start)
        cart.run(30)
        check(level(cart) == 1, f"power on with the left difficulty at {name}: LEVEL is NORMAL")
    cart = to_start(ctx, 1, DIFF_B)
    set_field(cart, "LEVEL", 2)
    check(level(cart) == 2, "PLAY's start screen sets LEVEL to HARD, the switch still at B")
    cart.swchb = DIFF_A
    cart.run(4)
    rows = last_rows(cart)
    check(level(cart) == 1 and line_at(ctx, rows, "LVNORM") is not None,
          "moving the switch to A sets NORMAL, and the start screen shows it")
    cart.swchb = DIFF_B
    cart.run(4)
    a = level(cart)
    cart.run(60)
    check(a == 0 and level(cart) == 0, "moving it to B sets EASY, and it stays EASY")
    set_field(cart, "LEVEL", 2)
    cart.run(60)
    check(level(cart) == 2, "the start screen sets HARD after it; the switch, not moved, leaves it HARD")
    cart.swchb = DIFF_A
    cart.run(4)
    check(level(cart) == 1, "moving the switch again sets NORMAL")
    begin(cart)
    check(cart.ram("SCREEN") == ctx.c("SC_PLAY") and easy_lane(cart) == 0, "PLAY at NORMAL: three lanes")
    cart.swchb = DIFF_B
    cart.run(4)
    cart.tap(swchb=DIFF_B & ~2, wait=4)
    check(cart.ram("SCREEN") == ctx.c("SC_PLAY") and easy_lane(cart) == 1 and cart.ram("SONG") == 1 % ctx.nsongs,
          "the switch moved to B during PLAY; Game Select: the next song plays at EASY, one lane")
    tally(ctx, cart, "the left difficulty switch and LEVEL")


# ---------------------------------------------------------------------- controls

def test_controls(ctx):
    """PLAY's STICK (STEP and HOLD), fire held in PLAY, the result, and the
    joystick and switches in SING and LISTEN."""
    n = ctx.nsongs
    sc = lambda c: c.ram("SCREEN")

    # STEP (the default): one lane a push, kept when let go, round both ways
    keep = lambda c, i: poke(c, "MISSRUN", 0)      # notes missed here must not stop the song
    cart = start_mode(ctx, 1, lv=1)
    cart.hooks.append(keep)
    check(sc(cart) == ctx.c("SC_PLAY") and stick(cart) == 0 and lane(cart) == 2 and easy_lane(cart) == 0,
          "PLAY, STICK STEP (the default): the catcher starts in the middle lane")
    for push, want, label in ((RIGHT, 4, "right: high"), (RIGHT, 1, "right on high: round to low"),
                              (RIGHT, 2, "right: middle"), (LEFT, 1, "left: low"),
                              (LEFT, 4, "left on low: round to high"), (LEFT, 2, "left: middle")):
        cart.press(cart.frame() + 1, push, n=30)
        cart.run(30)
        held = lane(cart)
        cart.run(20)
        check(sc(cart) == ctx.c("SC_PLAY") and held == want and lane(cart) == want,
              f"PLAY, STEP, {label}: held for 30 frames it moves one lane and does not repeat; "
              f"let go, it stays (lane {held}, then {lane(cart)})")
    cart.tap(swchb=RESET)
    check(sc(cart) == ctx.c("SC_TITLE"), "PLAY: Game Reset goes to the title")
    tally(ctx, cart, "PLAY with STICK STEP, pushes held and let go")

    # HOLD: the catcher follows the stick
    cart = start_mode(ctx, 1, lv=1, st=1)
    cart.hooks.append(keep)
    ok = sc(cart) == ctx.c("SC_PLAY") and stick(cart) == 1 and lane(cart) == 2
    seen = []
    for swcha, want in ((RIGHT, 4), (CENTRE, 2), (LEFT, 1), (CENTRE, 2), (RIGHT, 4)):
        cart.press(cart.frame() + 1, swcha, n=12)
        cart.run(10)
        seen.append(lane(cart))
        ok = ok and lane(cart) == want
    cart.run(10)
    ok = ok and lane(cart) == 2
    check(ok, f"PLAY, STICK HOLD: right high, centre middle, left low, back to middle when let go ({seen})")
    tally(ctx, cart, "PLAY with STICK HOLD")

    # EASY: one lane, the stick does not move the catcher
    cart = start_mode(ctx, 1, lv=0)
    cart.tap(RIGHT, wait=10)
    cart.tap(LEFT, wait=10)
    check(easy_lane(cart) == 1 and lane(cart) == 2, "PLAY, EASY: the catcher stays in the one lane")

    # PLAY: fire held about 2 seconds goes to PLAY's start screen; short
    # presses and a press held a little long do not; the hold counts from a
    # fresh press
    cart = start_mode(ctx, 1, lv=0)
    for _ in range(12):
        cart.tap(fire=True, wait=6)
    hold(cart, fire=True, n=60)
    a = sc(cart)
    hold(cart, fire=True, n=100)
    b = sc(cart)
    check(a == ctx.c("SC_PLAY") and b == ctx.c("SC_PLAY"),
          "PLAY: short presses and fire held 1 or 1.7 seconds keep playing")
    took = held_until(cart, lambda c: c.ram("SCREEN") != ctx.c("SC_PLAY"), 200)
    check(sc(cart) == ctx.c("SC_START") and cart.ram("MODE") == 1 and 105 <= took <= 135,
          f"PLAY: fire held from a fresh press goes to PLAY's start screen after {took} frames (about 2 seconds)")
    cart.run(80)
    check(sc(cart) == ctx.c("SC_START"), "the start screen: fire still held from PLAY, then let go, starts nothing")
    tally(ctx, cart, "PLAY, fire held to go to its start screen")
    # PLAY: Select plays the next song from its start
    cart = start_mode(ctx, 1, lv=0)
    cart.run(100)
    cart.tap(swchb=SELECT, wait=4)
    check(sc(cart) == ctx.c("SC_PLAY") and cart.ram("SONG") == 1 % n and cart.ram("HITS") == 0,
          "PLAY: Game Select plays the next song from its start")
    # the result: fire goes to PLAY's start screen; Select too, with the next song
    k = min(range(n), key=lambda j: ctx.meta["songs"][j]["length"])
    for how in ("fire", "select"):
        cart = start_mode(ctx, 1, song=k, lv=0)
        cart.run_until(lambda c: c.ram("SCREEN") == ctx.c("SC_RESULT"), 60 * 60 * 3)
        cart.run(30)
        if how == "fire":
            cart.tap(fire=True, wait=6)
            check(sc(cart) == ctx.c("SC_START") and cart.ram("MODE") == 1 and cart.ram("SONG") == k,
                  "the result: fire goes to PLAY's start screen, the same song")
            cart.run(30)
            check(sc(cart) == ctx.c("SC_START"), "and that press, let go, starts nothing")
        else:
            cart.tap(swchb=SELECT, wait=6)
            check(sc(cart) == ctx.c("SC_START") and cart.ram("MODE") == 1 and cart.ram("SONG") == (k + 1) % n,
                  "the result: Game Select goes to PLAY's start screen with the next song")
        tally(ctx, cart, f"the result, then {how}")

    # SING and LISTEN: fire to the start screen; right and left change the song
    for mode, name in ((0, "SING"), (2, "LISTEN")):
        want = ctx.c("SC_SING") if mode == 0 else ctx.c("SC_LISTEN")
        cart = start_mode(ctx, mode, wait=60)
        cart.tap(fire=True)
        check(sc(cart) == ctx.c("SC_START") and cart.ram("MODE") == mode and cart.ram("SONG") == 0,
              f"{name}: fire goes back to its start screen, the same song")
        cart.run(20)
        check(sc(cart) == ctx.c("SC_START"), f"{name}: one press acts once (still on the start screen)")
        cart = start_mode(ctx, mode, wait=60)
        took = held_until(cart, lambda c: c.ram("SCREEN") != want, 200)
        cart.run(200)
        check(sc(cart) == ctx.c("SC_START") and took <= 2,
              f"{name}: fire held goes back to the start screen at once, and stays there")
        cart = start_mode(ctx, mode, wait=60)
        for push, song, label in ((RIGHT, 1 % n, "right: the next song"),
                                  (LEFT, 0, "left: the previous song"),
                                  (LEFT, n - 1, "left on song 1: the last song")):
            cart.press(cart.frame() + 1, push, n=40)
            cart.run(42)
            ok = sc(cart) == want and cart.ram("SONG") == song and cart.ram("VERSE") == 0
            check(ok, f"{name}, {label}, held 40 frames: it starts, once (song {cart.ram('SONG') + 1})")
        cart.run(30)
        cart.tap(RIGHT, wait=30)
        check(sc(cart) == want and cart.ram("SONG") == 0, f"{name}, right on the last song: song 1")
        cart.tap(UP, wait=10)
        cart.tap(DOWN, wait=10)
        check(sc(cart) == want and cart.ram("SONG") == 0, f"{name}: up and down change nothing")
        cart.tap(swchb=SELECT)
        check(sc(cart) == want and cart.ram("SONG") == 1 % n and cart.ram("VERSE") == 0,
              f"{name}: Game Select plays the next song")
        cart.tap(swchb=RESET)
        check(sc(cart) == ctx.c("SC_TITLE") and cart.ram("SONG") == 1 % n and cart.ram("MODE") == mode,
              f"{name}: Game Reset goes to the title, the song and mode kept")
        tally(ctx, cart, f"{name} with the joystick's and the switches' controls")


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
    cart = to_start(ctx, 0)
    set_song(cart, k)
    go_row(cart, "START")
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
    ok = cart.run_until(lambda c: c.ram("SCREEN") == ctx.c("SC_START"), 60 * 60 * 6)
    end = cart.frame()
    nv = len(meta["verses"])
    check(len(state["counts"]) == nv == ctx.verses_in_file[k],
          f"SING {meta['title']}: every verse is sung ({len(state['counts'])} of the "
          f"{ctx.verses_in_file[k]} in the song file)")
    check(ok and state["counts"] == [len(v["x"]) for v in meta["verses"]],
          f"SING {meta['title']}: {nv} verse{'s' if nv > 1 else ''}, every note reached "
          f"({state['counts']}), then back to the start screen")
    # each verse plays its own tune: the notes start when that tune says
    late = [vi + 1 for vi, (t, v) in enumerate(zip(state["times"], meta["verses"]))
            if [f - t[0] for f in t] != [f - v["starts"][0] for f in v["starts"]]]
    tunes = len({v["tune"] for v in meta["verses"]})
    check(not late, f"SING {meta['title']}: every verse's notes start on its tune's beats "
          f"({tunes} tune{'s' if tunes > 1 else ''}; wrong in verses {late})")
    check(cart.ram("SONG") == (k + 1) % ctx.nsongs and cart.ram("MODE") == 0,
          f"SING {meta['title']}: SING's start screen has the next song chosen")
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

def play_song(ctx, k, lv, how, offset=0, only=None, skip=(), rest=False, st=0, spam=0):
    """PLAY song k at LEVEL lv (0 EASY, 1 NORMAL, 2 HARD) and STICK st
    (0 STEP, 1 HOLD, 2 CATCH). how: 'perfect' (fire on every note with the
    catcher on its lane: at STEP, one push left or right a few frames before,
    when the lane changes; at HOLD, the stick held to the lane; at CATCH, a
    push as the note starts and no fire), 'centre' (fire on every note,
    joystick centred), 'none'. spam: fire pressed for one frame every spam
    frames as well, the whole song. With only, those notes are played
    offset frames off, and the rest not at all, or (rest) on time. Notes in
    skip are not played. Returns
    the cart, whether the result came, hits, best streak, the result's
    numbers, the sound and, for each PLAY frame, (fieldCol, streak, missRun)."""
    meta = ctx.meta["songs"][k]
    cart = to_start(ctx, 1)
    set_song(cart, k)
    set_field(cart, "LEVEL", lv)
    set_field(cart, "STICK", st)
    go_row(cart, "START")
    cart.tap(fire=True, wait=0)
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
    if spam:
        for f in range(first + 1, t0 + meta["length"], spam):
            cart.script[f] = (CENTRE, 0x00, cart.swchb)
    if how == "perfect" and st == 2:
        at = 1
        for j, (s, ln) in enumerate(zip(meta["starts"], meta["lanes"])):
            if j in skip or ln == at:
                continue
            f = t0 + s
            push = RIGHT if ln == (at + 1) % 3 else LEFT
            fire = cart.script.get(f, (0, 0x80))[1]
            cart.script[f] = (push, fire, cart.swchb)
            cart.script[f + 1] = (push, cart.script.get(f + 1, (0, 0x80))[1], cart.swchb)
            at = ln
    elif how != "none":
        at = 1                  # STEP: the catcher starts in the middle lane
        for j, (s, ln) in enumerate(zip(meta["starts"], meta["lanes"])):
            if (only is not None and j not in only and not rest) or j in skip:
                continue
            f = t0 + s + (offset if only is None or j in only else 0)
            stick = CENTRE
            if how == "perfect" and st == 1:
                stick = (LEFT, CENTRE, RIGHT)[ln]
            elif how == "perfect" and ln != at:
                push = RIGHT if ln == (at + 1) % 3 else LEFT
                cart.script[f - 3] = (push, 0x80, cart.swchb)
                cart.script[f - 2] = (push, 0x80, cart.swchb)
                at = ln
            cart.script[f] = (stick, 0x00, cart.swchb)
            cart.script[f - 1] = (stick, 0x80, cart.swchb)
    audv = {0: [], 1: []}
    trace = []

    def hook(c, i):
        if c.ram("SCREEN") == ctx.c("SC_PLAY"):
            trace.append((i, field_colour(c.vcs.frames[i]), c.ram("STREAK"), c.ram("MISSRUN")))
            if c.ram("COUNTIN") == 0:
                for _, reg, v in c.vcs.frames[i]["writes"]:
                    if reg in (0x19, 0x1A):
                        audv[reg - 0x19].append(v)
    cart.hooks.append(hook)
    ok = cart.run_until(lambda c: c.ram("SCREEN") == ctx.c("SC_RESULT"), 60 * 60 * 3)
    hits, best = cart.ram("HITS"), cart.ram("BEST")
    buf = [ctx.digit_of.get(cart.ram("WIDEBUF", j), "?") for j in range(24)]
    shown = ["".join(buf[r * 6:r * 6 + 6]).strip() for r in range(4)]
    cart.t0 = t0
    cart.trace = trace
    return cart, ok, hits, best, shown, audv


def field_colour(fr):
    """The falling notes' colour in a PLAY frame: the field sets CTRLPF to 0,
    then COLUPF (the variable that held it is scratch by the frame's end)."""
    w = fr["writes"]
    for a, b in zip(w, w[1:]):
        if a[1] == 0x0A and a[2] == 0 and b[1] == 0x08:
            return b[2]
    return None


def window_notes(ctx):
    """The song with the most notes that have no other note within 20
    frames, and up to 8 of those notes."""
    def alone(k):
        st = ctx.meta["songs"][k]["starts"]
        # PLAY sorts notes into 4-frame slots, so the window is measured on
        # notes that start at the start of a slot
        return [j for j, s in enumerate(st) if s % 4 == 0 and all(not 0 < abs(t - s) < 20 for t in st)]
    def spaced(js):
        # no two next to each other, so that missing them all never makes
        # a run of misses that stops the song at HARD
        out = []
        for j in js:
            if not out or j > out[-1] + 1:
                out.append(j)
        return out
    kw = max(range(ctx.nsongs), key=lambda k: (min(8, len(spaced(alone(k)))), -ctx.meta["songs"][k]["length"]))
    return kw, spaced(alone(kw))[:8]


def result_line(ctx, cart):
    return {ctx.c("CL_FINISHED"): "FINISHED", ctx.c("CL_STOPPED"): "STOPPED"}.get(cart.ram("RESLINE"), "?")


def streak_colour(ctx, streak):
    return rom_byte(ctx, len(ctx.banks) - 1, "STREAKCOL", min(4, streak // 10))


def test_play(ctx, k):
    meta = ctx.meta["songs"][k]
    total = meta["notes"]
    title = meta["title"]
    mids = sum(1 for lane in meta["lanes"] if lane == 1)
    cart, ok, hits, best, shown, audv = play_song(ctx, k, 1, "perfect")
    check(ok and hits == total and best == total and shown == [str(total), str(total), "100%", str(total)]
          and result_line(ctx, cart) == "FINISHED",
          f"PLAY {title}, NORMAL, STICK STEP: fire on every note in its lane scores {hits} of {total}, "
          f"the result screen shows {shown} and {result_line(ctx, cart)}")
    check(any(audv[0]), f"PLAY {title}: hit notes are heard")
    c2, ok2, hits2, *_ = play_song(ctx, k, 1, "perfect", st=1)
    check(ok2 and hits2 == total and result_line(ctx, c2) == "FINISHED",
          f"PLAY {title}, NORMAL, STICK HOLD: fire on every note with the stick held to its lane "
          f"scores {hits2} of {total}")
    tally(ctx, c2, f"PLAY {title} (STICK HOLD)")
    cart.run(60)
    check(cart.ram("SCREEN") == ctx.c("SC_RESULT"), f"PLAY {title}: the result stays until fire")
    tally(ctx, cart, f"PLAY {title} (perfect) and the result")
    shot = cart.frame() - 1
    vcsemu.render(cart.vcs.frames, shot, os.path.join(ctx.screens_dir, "vcsemu-result.png"))

    # the hit windows, on notes with no other note within 20 frames, the
    # other notes played on time (so that HARD does not stop the song)
    kw, alone = window_notes(ctx)
    tw, nw = ctx.meta["songs"][kw]["title"], ctx.meta["songs"][kw]["notes"]
    for lv, offs in ((1, ((-5, 1), (8, 1), (-8, 0), (11, 0))),
                     (2, ((-3, 1), (6, 1), (-6, 0), (9, 0)))):
        for off, hit in offs:
            cart, ok, hits, *_ = play_song(ctx, kw, lv, "perfect", off, only=alone, rest=True)
            want = nw if hit else nw - len(alone)
            check(ok and hits == want and result_line(ctx, cart) == "FINISHED",
                  f"PLAY {tw}, {LEVELS[lv]}: fire {abs(off)} frames {'early' if off < 0 else 'late'} "
                  f"{'hits' if hit else 'misses'} the note ({hits} hits of {nw}, {len(alone)} notes "
                  f"played {off:+d} frames off)")

    # the lanes: centred, only the middle lane hits; misses in a row may stop it
    run, longest = 0, 0
    for lane in meta["lanes"]:
        run = run + 1 if lane != 1 else 0
        longest = max(longest, run)
    cart, ok, hits, best, shown, audv = play_song(ctx, k, 1, "centre")
    if longest < 10:
        check(hits == mids, f"PLAY {title}, NORMAL: joystick centred hits only the middle "
              f"lane's {mids} notes ({hits})")
    else:
        check(hits <= mids and result_line(ctx, cart) == "STOPPED",
              f"PLAY {title}, NORMAL: joystick centred hits only middle-lane notes ({hits} of {mids}) and "
              f"stops after the run of {longest} notes in the other lanes")

    cart, ok, hits, best, shown, audv = play_song(ctx, k, 0, "centre")
    check(ok and hits == total and shown[2] == "100%" and easy_lane(cart) == 1,
          f"PLAY {title}, EASY (one lane): fire alone on every note scores {shown[2]}")

    # misses in a row: NORMAL stops after 10, HARD after 5, EASY never; the
    # notes flash from 3 before the limit
    warn = ctx.c("WARNCOL")
    for lv, limit in ((1, 10), (2, 5), (0, None)):
        cart, ok, hits, best, shown, audv = play_song(ctx, k, lv, "none")
        name = LEVELS[lv]
        tr = cart.trace
        if limit:
            check(ok and hits == 0 and cart.ram("MISSRUN") == limit and result_line(ctx, cart) == "STOPPED"
                  and cart.frame() < cart.t0 + meta["length"],
                  f"PLAY {title}, {name}, no input: the song stops after {cart.ram('MISSRUN')} misses in a "
                  f"row and the result says {result_line(ctx, cart)}")
            early = {c for _, c, _, m in tr if m < limit - 3}
            late = [c for _, c, _, m in tr if m >= limit - 3]
            check(warn not in early and warn in late and any(c != warn for c in late),
                  f"PLAY {title}, {name}: the notes flash from {limit - 3} misses in a row, not before "
                  f"({len(late)} frames of warning)")
            if lv == 1:
                i = next((i for i, c, _, _ in tr if c == warn), None)
                if i is not None:
                    vcsemu.render(cart.vcs.frames, i, os.path.join(ctx.screens_dir, "vcsemu-play-warning.png"))
        else:
            check(ok and hits == 0 and shown[2] == "0%" and best == 0 and result_line(ctx, cart) == "FINISHED"
                  and cart.ram("MISSRUN") == total,
                  f"PLAY {title}, EASY, no input: never stops; scores {shown[2]}, {result_line(ctx, cart)}, "
                  f"{cart.ram('MISSRUN')} misses in a row")
            check(not any(c == warn for _, c, _, _ in tr), f"PLAY {title}, EASY: the notes never flash")
            check(not any(audv[0]) and any(audv[1]),
                  f"PLAY {title}: with every note missed the melody is silent and the bass plays")
        tally(ctx, cart, f"PLAY {title} ({name}, no input)")

    # the streak's colours: a step every 10 notes; back to white on a miss
    skip = 12 if total > 14 else total - 2
    cart, ok, hits, *_ = play_song(ctx, k, 1, "perfect", skip=(skip,))
    tr = cart.trace
    bad = [(i, c, s) for (i, c, _, m), (_, _, s, _) in zip(tr[1:], tr) if m == 0 and c != streak_colour(ctx, s)]
    after_miss = [c for (_, c, s, m) in tr if m == 1]
    check(not bad and after_miss and all(c == streak_colour(ctx, 0) for c in after_miss),
          f"PLAY {title}: the notes take the streak's colour; after a miss they are white again "
          f"(wrong: {bad[:3]})")


def test_catch_song(ctx, k):
    """STICK CATCH: the stick alone plays the song, no fire."""
    meta = ctx.meta["songs"][k]
    total = meta["notes"]
    cart, ok, hits, best, shown, audv = play_song(ctx, k, 1, "perfect", st=2)
    check(ok and hits == total and best == total and shown[2] == "100%" and result_line(ctx, cart) == "FINISHED",
          f"PLAY {meta['title']}, NORMAL, STICK CATCH: the stick alone, no fire, scores {hits} of {total} "
          f"({shown[2]}, {result_line(ctx, cart)})")
    check(any(audv[0]), f"PLAY {meta['title']}, STICK CATCH: caught notes are heard")
    tally(ctx, cart, f"PLAY {meta['title']} (STICK CATCH)")


def test_catch(ctx, k):
    """STICK CATCH on one song: other lanes miss, fire does nothing, EASY is
    as before, fire held still goes to the start screen."""
    meta = ctx.meta["songs"][k]
    total, title = meta["notes"], meta["title"]
    mids = sum(1 for ln in meta["lanes"] if ln == 1)
    run, longest = 0, 0
    for ln in meta["lanes"]:
        run = run + 1 if ln != 1 else 0
        longest = max(longest, run)
    for how, label in (("none", "no input"), ("centre", "fire on every note")):
        cart, ok, hits, *_ = play_song(ctx, k, 1, how, st=2)
        if longest < 10:
            good = hits == mids and result_line(ctx, cart) == "FINISHED"
        else:
            good = hits <= mids and result_line(ctx, cart) == "STOPPED"
        check(good, f"PLAY {title}, STICK CATCH, catcher left in the middle, {label}: only the middle "
              f"lane's notes play ({hits} of {mids}), the others are missed ({result_line(ctx, cart)})")
        tally(ctx, cart, f"PLAY {title} (STICK CATCH, {label})")
    cart, ok, hits, *_ = play_song(ctx, k, 1, "perfect", st=2, spam=5)
    check(ok and hits == total and result_line(ctx, cart) == "FINISHED",
          f"PLAY {title}, STICK CATCH: fire pressed every 5 frames changes nothing ({hits} of {total})")
    lanes = [1] + meta["lanes"]
    skip = next(j for j in range(total) if lanes[j + 1] != lanes[j])
    cart, ok, hits, *_ = play_song(ctx, k, 1, "perfect", st=2, skip=(skip,))
    check(ok and hits == total - 1, f"PLAY {title}, STICK CATCH: note {skip + 1}, whose lane the catcher "
          f"is not moved to, is missed and the rest play ({hits} of {total})")
    cart, ok, hits, best, shown, _ = play_song(ctx, k, 0, "centre", st=2)
    check(ok and hits == total and easy_lane(cart) == 1,
          f"PLAY {title}, EASY with STICK CATCH: one lane and fire, as before ({shown[2]})")
    cart, ok, hits, *_ = play_song(ctx, k, 0, "none", st=2)
    check(hits == 0, f"PLAY {title}, EASY with STICK CATCH: no fire, no notes ({hits})")
    sc = lambda c: c.ram("SCREEN")
    cart = start_mode(ctx, 1, song=k, lv=1, st=2)
    check(sc(cart) == ctx.c("SC_PLAY") and stick(cart) == 2 and lane(cart) == 2,
          "PLAY, STICK CATCH: the catcher starts in the middle lane")
    got = []
    for push, want in ((RIGHT, 4), (RIGHT, 1), (LEFT, 4), (LEFT, 2)):
        cart.press(cart.frame() + 1, push, n=30)
        cart.run(50)
        got.append(lane(cart))
    check(got == [4, 1, 4, 2], f"PLAY, STICK CATCH: the catcher moves as at STEP, a lane a push, round ({got})")
    cart.press(cart.frame() + 1, fire=True, n=200)
    cart.run(1)
    t0 = cart.frame()
    cart.run_until(lambda c: sc(c) != ctx.c("SC_PLAY"), 200)
    took = cart.frame() - t0
    check(sc(cart) == ctx.c("SC_START") and 105 <= took <= 135,
          f"PLAY, STICK CATCH: fire held goes to PLAY's start screen after {took} frames (about 2 seconds)")
    tally(ctx, cart, "PLAY with STICK CATCH, moves and fire held")


def test_streak_colours(ctx):
    k = max(range(ctx.nsongs), key=lambda j: ctx.meta["songs"][j]["notes"])
    meta = ctx.meta["songs"][k]
    cart, ok, hits, *_ = play_song(ctx, k, 1, "perfect")
    tr = cart.trace
    bad = [(i, c, s) for (i, c, _, _), (_, _, s, _) in zip(tr[1:], tr) if c != streak_colour(ctx, s)]
    seen = sorted({c for _, c, _, _ in tr}, key=lambda c: [streak_colour(ctx, 10 * j) for j in range(5)].index(c)
                  if c in [streak_colour(ctx, 10 * j) for j in range(5)] else 9)
    want = [streak_colour(ctx, 10 * j) for j in range(min(5, meta["notes"] // 10 + 1))]
    check(ok and hits == meta["notes"] and not bad and seen == want,
          f"PLAY {meta['title']}: as the streak grows to {meta['notes']} the notes go "
          f"{' '.join(f'${c:02X}' for c in seen)} (white, yellow, orange, red, purple; wrong frames: {bad[:3]})")
    for step in range(5):
        i = next((i for i, c, s, _ in tr if s >= 10 * step + 3 and c == streak_colour(ctx, 10 * step)), None)
        if i is not None:
            vcsemu.render(cart.vcs.frames, i, os.path.join(ctx.screens_dir, f"vcsemu-play-streak-{10 * step}.png"))
    tally(ctx, cart, f"PLAY {meta['title']} (perfect, the streak's colours)")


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


def open_chooser(ctx, mode=0):
    """SING's start screen, down to PICTURE, left to the sprites, fire."""
    cart = to_start(ctx, mode)
    go_row(cart, "PICTURE")
    cart.tap(LEFT, wait=4)
    cart.tap(fire=True, wait=10)
    return cart


def test_pictures(ctx):
    pm = ctx.meta["pictures"]
    items, pages = pm["items"], pm["pages"]
    n = len(items)
    first = pm["first_spr"]
    cart = open_chooser(ctx)
    want = name_wanted(items[first]["name"])
    check(cart.ram("SCREEN") == ctx.c("SC_PICK") and cart.ram("PKCUR") == first and
          (want is None or name_shown(cart) == want),
          "fire on PICTURE with the sprites opens the chooser at the first sprite, with its name drawn")
    vcsemu.render(cart.vcs.frames, cart.frame() - 1, os.path.join(ctx.screens_dir, "vcsemu-pick-sprites.png"))

    # RIGHT through every item, page by page, and round
    bad, shot_pages = [], set()
    for k in range(1, n + 1):
        cart.tap(RIGHT, wait=8)
        w = (first + k) % n
        pg = max(p for p in range(len(pages)) if pages[p]["first"] <= w)
        nm = name_wanted(items[w]["name"])
        got = (cart.ram("PKCUR"), cart.ram("PKPAGE"), cart.ram("PKCELL"))
        if got != (w, pg, w - pages[pg]["first"]) or (nm is not None and name_shown(cart) != nm):
            bad.append((w, items[w]["name"], got))
        if pg not in shot_pages:
            shot_pages.add(pg)
            vcsemu.render(cart.vcs.frames, cart.frame() - 1,
                          os.path.join(ctx.screens_dir, f"vcsemu-pick-{pg}.png"))
    check(not bad, f"chooser: RIGHT steps through all {n} pictures on {len(pages)} pages and round, "
          f"each with its page, place and name ({bad[:3]})")
    for _ in range(first):
        cart.tap(LEFT, wait=4)
    a = cart.ram("PKCUR")
    cart.tap(LEFT, wait=8)
    check(a == 0 and cart.ram("PKCUR") == n - 1, "chooser: LEFT back to AUTO, and from AUTO to the last picture")
    for _ in range(3):
        cart.tap(RIGHT, wait=4)

    # a scene: fire on it
    cart.tap(fire=True, wait=10)
    check(cart.ram("SCREEN") == ctx.c("SC_START") and cart.ram("PICSEL") == 2 and
          cart.ram("STROW") == 1 and name_shown(cart) == name_wanted(items[2]["name"]),
          f"chooser: fire on {items[2]['name']} chooses it and goes back to the start screen, on "
          f"PICTURE, its name shown")
    begin(cart)
    check(cart.ram("SCREEN") == ctx.c("SC_SING") and
          cart.ram("PICBANK") == ctx.c("SCNBANK") and cart.ram("PICKERN") == ctx.c("K_SCENE"),
          f"SING shows {items[2]['name']}")

    # a sprite, BIG: to the sprites, fire, down to the TILE / BIG line, right, fire
    cart.tap(fire=True, wait=6)
    go_row(cart, "PICTURE")
    for _ in range(4):
        if cart.ram("PICSEL") == first:
            break
        cart.tap(LEFT, wait=4)
    cart.tap(fire=True, wait=10)
    check(cart.ram("SCREEN") == ctx.c("SC_PICK") and cart.ram("PKCUR") == first and cart.ram("PKROW") == 0,
          "chooser: opens again at the sprite chosen")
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
    cart.tap(fire=True, wait=10)
    shown = name_shown(cart) == name_wanted(items[cur]["name"]) or name_wanted(items[cur]["name"]) is None
    rows = last_rows(cart)
    hint = line_at(ctx, rows, "FIRECHOOSE") is not None
    begin(cart)
    check(at_opt and big and back and shown and hint and cart.ram("PICSEL") == cur | 0x80 and
          cart.ram("SCREEN") == ctx.c("SC_SING") and
          cart.ram("PICBANK") == ctx.c("SPRBANK") and cart.ram("PICKERN") == ctx.c("K_PAIR"),
          f"chooser: DOWN to the TILE / BIG line, RIGHT for BIG, UP and back, fire: back on PICTURE "
          f"with its name and FIRE TO PICK; SING shows {items[cur]['name']} BIG (picSel ${cart.ram('PICSEL'):02X})")
    tally(ctx, cart, "the chooser, every picture by RIGHT, a scene and a BIG sprite chosen")

    # every picture on the title, in SING and in LISTEN: lines a frame
    plain = [k for k in range(n)]
    sel = plain + [k | 0x80 for k in range(first, n)]
    shots = {"vcsemu-band-auto": 0}
    for k in range(2, first):
        shots[f"vcsemu-band-{items[k]['name'].lower().replace(' ', '-')}"] = k
    shots["vcsemu-band-tile"] = first
    shots["vcsemu-band-big"] = first | 0x80
    for where in ("title", "sing", "listen", "listen-full"):
        if where == "title":
            cart = to_title(ctx)
        else:
            cart = start_mode(ctx, 0 if where == "sing" else 2, wait=6)
        for v in sel:
            poke(cart, "PICSEL", v)
            if where.startswith("listen"):
                poke(cart, "LST", 0 if where == "listen-full" else 3 * ctx.c("LS_LINE"))
            cart.run(3)
            if where in ("sing", "listen-full"):
                for name, sv in shots.items():
                    if sv == v:
                        out = name if where == "sing" else name.replace("band", "listen", 1)
                        vcsemu.render(cart.vcs.frames, cart.frame() - 1,
                                      os.path.join(ctx.screens_dir, f"{out}.png"))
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


def pic_kind(pm, v):
    k = v & 0x7F
    if k < pm["first_pat"]:
        return "scene"
    if k < pm["first_spr"]:
        return "pattern"
    return "sprite-big" if v & 0x80 else "sprite-tile"


def pic_now(ctx, cart):
    """(picItem, bank, kernel) the frame just drawn was set up with."""
    return cart.ram("PICITEM"), cart.ram("PICBANK"), cart.ram("PICKERN")


def pic_ok(ctx, pm, got, want):
    item, bank, kern = got
    if pic_kind(pm, want).startswith("sprite"):
        return item == want and bank == ctx.c("SPRBANK") and kern == ctx.c("K_PAIR")
    return item == want and bank == ctx.c("SCNBANK")


def test_cycle(ctx):
    """CYCLE: beside AUTO on the chooser's first page; the picture changes
    every 4 counts of frameHi (1024 frames) through the scenes, the
    patterns and some sprites as tiles and BIG; AUTO and a fixed choice do
    not change."""
    pm = ctx.meta["pictures"]
    items, cyc = pm["items"], pm["cycle"]
    cart = open_chooser(ctx)
    for _ in range(pm["first_spr"] - 1):
        cart.tap(LEFT, wait=4)
    cart.run(8)
    check(items[1]["name"] == "CYCLE" and cart.ram("PKCUR") == 1 and cart.ram("PKPAGE") == 0 and
          cart.ram("PKCELL") == 1 and name_shown(cart) == name_wanted("CYCLE"),
          "chooser: CYCLE is the second picture of the first page, beside AUTO, with its name drawn")
    vcsemu.render(cart.vcs.frames, cart.frame() - 1, os.path.join(ctx.screens_dir, "vcsemu-pick-cycle.png"))
    cart.tap(fire=True, wait=10)
    check(cart.ram("SCREEN") == ctx.c("SC_START") and cart.ram("PICSEL") == 1 and cart.ram("STROW") == 1
          and name_shown(cart) == name_wanted("CYCLE"),
          "chooser: fire on CYCLE chooses it (picSel 1) and goes back to the start screen, CYCLE shown")
    cart.tap(UP, wait=4)
    cart.tap(RIGHT, wait=4)
    cart.tap(LEFT, wait=4)
    go_row(cart, "PICTURE")
    cart.tap(LEFT, wait=8)
    cart.tap(RIGHT, wait=8)
    check(cart.ram("PICSEL") == 1 and name_shown(cart) == name_wanted("CYCLE"),
          "CYCLE is kept; on the PICTURE row it sits between AUTO and the first scene")
    tally(ctx, cart, "CYCLE chosen in the chooser")

    want_list = list(range(2, pm["first_spr"]))
    nspr = min(6, len(pm["sprites"]))
    step = len(pm["sprites"]) // nspr
    want_list += [(pm["first_spr"] + j * step) | (0x80 if j & 1 else 0) for j in range(nspr)]
    check(cyc == want_list and ctx.c("NCYCLE") == len(cyc),
          f"CYCLE's list: the {pm['nscenes']} scenes, the 6 patterns and {nspr} sprites, every "
          f"{step}th, tiles and BIG by turns ({len(cyc)} pictures)")

    # LISTEN, the full picture: each step of frameHi / 4 shows the list's picture
    cart = to_listen(ctx, 0, pic=1)
    cart.run_until(lambda c: c.ram("LST") == 0, 600)
    cart.run(2)
    bad, kinds, shots = [], set(), {}
    firsts = {}
    for j, v in enumerate(cyc):
        firsts.setdefault(pic_kind(pm, v), j)
    for j, v in enumerate(cyc):
        for hi in (4 * j, 4 * j + 3, 4 * (j + len(cyc)) if 4 * (j + len(cyc)) < 256 else 4 * j):
            poke(cart, "FRAMEHI", hi)
            cart.run(2)
            got = pic_now(ctx, cart)
            if not pic_ok(ctx, pm, got, v):
                bad.append((j, hi, got, v))
            kinds.add(pic_kind(pm, got[0]))
        if j in firsts.values():
            vcsemu.render(cart.vcs.frames, cart.frame() - 1,
                          os.path.join(ctx.screens_dir, f"vcsemu-listen-cycle-{j + 1}.png"))
    check(not bad and cart.ram("SCREEN") == ctx.c("SC_LISTEN"),
          f"LISTEN with CYCLE: frameHi / 4 picks each of the {len(cyc)} pictures in turn, "
          f"round again after the last ({bad[:3]})")
    check({"scene", "pattern", "sprite-tile", "sprite-big"} <= kinds,
          f"LISTEN with CYCLE shows scenes, patterns, tiles and BIG sprites ({sorted(kinds)})")
    # in real time: the picture changes as frameHi steps, between two frames
    seen = []
    cart.hooks.append(lambda c, i: seen.append(c.ram("PICITEM")))
    j = pm["first_spr"] - 3                     # the last pattern; the first sprite next
    poke(cart, "FRAMEHI", 4 * j + 3)
    poke(cart, "FRAME", 250)
    cart.run(12)
    changes = [(a, b) for a, b in zip(seen, seen[1:]) if a != b]
    check(changes == [(cyc[j], cyc[j + 1])],
          f"LISTEN with CYCLE: as frameHi reaches {4 * j + 4} the picture changes once, from "
          f"{items[cyc[j] & 0x7F]['name']} to {items[cyc[j + 1] & 0x7F]['name']} ({changes})")
    seen.clear()
    poke(cart, "FRAMEHI", 255)
    poke(cart, "FRAME", 250)
    cart.run(12)
    check(seen[-1] == cyc[0], f"LISTEN with CYCLE: when frameHi wraps, round to the first picture ({seen[-1]})")
    cart.hooks.clear()
    tally(ctx, cart, "LISTEN with CYCLE, every picture of the list and two changes in real time")
    # over 1100 frames untouched: one change
    cart = to_listen(ctx, ctx.nsongs - 1, pic=1)
    poke(cart, "FRAMEHI", 0)
    poke(cart, "FRAME", 0)
    seen = []
    cart.hooks.append(lambda c, i: seen.append(c.ram("PICITEM")))
    cart.run(1100)
    check(seen[0] == cyc[0] and seen[-1] == cyc[1] and len({a for a in seen}) == 2,
          f"LISTEN with CYCLE, 1100 frames from frameHi 0: {items[cyc[0]]['name']}, then "
          f"{items[cyc[1] & 0x7F]['name']} after 1024 frames")
    tally(ctx, cart, "LISTEN with CYCLE for 1100 frames")

    # SING and the title with CYCLE: each kind, lines a frame
    for where in ("sing", "title"):
        cart = to_title(ctx) if where == "title" else start_mode(ctx, 0, wait=6)
        poke(cart, "PICSEL", 1)
        bad = []
        for kind, j in firsts.items():
            poke(cart, "FRAMEHI", 4 * j)
            cart.run(3)
            if not pic_ok(ctx, pm, pic_now(ctx, cart), cyc[j]):
                bad.append((kind, pic_now(ctx, cart)))
            if where == "sing" and kind != "scene":
                vcsemu.render(cart.vcs.frames, cart.frame() - 1,
                              os.path.join(ctx.screens_dir, f"vcsemu-sing-cycle-{kind}.png"))
        check(not bad, f"{where} with CYCLE: a scene, a pattern, tiles and BIG as frameHi steps ({bad})")
        tally(ctx, cart, f"{where} with CYCLE")

    # AUTO and a fixed choice do not change with frameHi
    k = 1 % ctx.nsongs
    for pic, want, label in ((0, 2 + k % pm["nscenes"], "AUTO: the song's scene"),
                             (3 if pm["nscenes"] > 1 else 2, 3 if pm["nscenes"] > 1 else 2, "a scene chosen"),
                             (pm["first_pat"], pm["first_pat"], "a pattern chosen"),
                             (pm["first_spr"] | 0x80, pm["first_spr"] | 0x80, "a sprite chosen BIG")):
        cart = to_listen(ctx, k, pic=pic)
        got = []
        for hi in (0, 4, 37, 200):
            poke(cart, "FRAMEHI", hi)
            cart.run(2)
            got.append(pic_now(ctx, cart))
        check(all(pic_ok(ctx, pm, g, want) for g in got),
              f"LISTEN, {label}: the same picture whatever frameHi says ({sorted(set(g[0] for g in got))})")
        tally(ctx, cart, f"LISTEN, {label}")
    cart = Cart(ctx)
    cart.run(30)
    check(cart.ram("PICITEM") == 2, "the title with AUTO: the first scene")


# ------------------------------------------------------------ SING's band, LISTEN

def text_y(ctx, rows, bitmap):
    """The line where a text bitmap is drawn on the sky, or None."""
    found = find_all_text(rows, bitmap, ctx.c("SKYCOL"))
    return found[0][1] if found else None


def test_sing_band(ctx):
    """SING: the picture over most of the screen, two lines of words under
    it, and no title line."""
    meta = ctx.meta["songs"][0]
    cart = start_mode(ctx, 0, pic=2, wait=60)   # the first scene
    rows = last_rows(cart)
    pf = write_lines(cart, PF_REGS)
    words = [text_y(ctx, rows, songc.render_line(t, "")[0]) for t in meta["verses"][0]["lines"][:4]]
    sung = {t for v in meta["verses"] for t in v["lines"]}
    title = [text_y(ctx, rows, r) for r, t in zip(title_rows(meta), meta["title_lines"]) if t not in sung]
    band = ctx.c("BAND_SING")
    # (the line being sung may have the ball touching it, so one of the
    # first four lines drawn is enough; a title line that is also a line of
    # words is not looked for)
    check(cart.ram("SCREEN") == ctx.c("SC_SING") and cart.ram("BANDT") == ctx.c("BT_SING")
          and max(l for l in pf if l < band + 10) >= band - 2 and any(words)
          and all(w > band for w in words if w is not None) and not any(title),
          f"SING: the picture is {band} lines tall, the two lines of words are under it (at {words}) "
          f"and the title is not shown ({title})")
    tally(ctx, cart, "SING with the taller picture")


def title_rows(meta):
    return meta["title_rows"][:len(meta["title_lines"])]


def song_frames(meta):
    return sum(v["length"] for v in meta["verses"])


def to_listen(ctx, k, pl=None, pic=2):
    cart = start_mode(ctx, 2, song=k, pl=pl, pic=pic, wait=0)
    cart.run_until(lambda c: c.ram("SCREEN") == ctx.c("SC_LISTEN"), 5)
    return cart


def end_verse(ctx, cart):
    """Make the verse playing the song's last, then run until it ends."""
    k = cart.ram("SONG")
    n = len(ctx.meta["songs"][k]["verses"])
    poke(cart, "VERSE", n - 1)
    limit = max(v["length"] for v in ctx.meta["songs"][k]["verses"]) + 600
    cart.run_until(lambda c: c.ram("SCREEN") != ctx.c("SC_LISTEN") or c.ram("SONG") != k, limit)
    cart.run(2)


def test_listen(ctx):
    last = ctx.nsongs - 1
    # the title under the picture, a line at a time, then the picture alone
    k = max(range(ctx.nsongs), key=lambda j: len(title_rows(ctx.meta["songs"][j])))
    meta = ctx.meta["songs"][k]
    cart = to_listen(ctx, k)
    cart.run(4)
    seen, frames = [], 0
    tr = title_rows(meta)
    canon = [tr.index(r) for r in tr]          # a line the same as one before counts as that one
    while cart.ram("LST") and frames < 400:
        rows = last_rows(cart)
        ys = [text_y(ctx, rows, r) for r in tr]
        shown = sorted({canon[j] for j, y in enumerate(ys) if y is not None and y >= ctx.c("BAND_LTIT")})
        if frames == 0:
            pf = write_lines(cart, PF_REGS)
            band_ok = (cart.ram("BANDT") == ctx.c("BT_LTITLE") and
                       max(l for l in pf if l < ctx.c("BAND_LTIT") + 4) >= ctx.c("BAND_LTIT") - 4)
            vcsemu.render(cart.vcs.frames, cart.frame() - 1, os.path.join(ctx.screens_dir, "vcsemu-listen-title.png"))
        seen.append(shown[0] if len(shown) == 1 else None)
        cart.run(10)
        frames += 10
    def runs(seq):
        out = []
        for j in seq:
            if out and out[-1][0] == j:
                out[-1][1] += 1
            else:
                out.append([j, 1])
        return out
    tl = 2 * ctx.c("LS_LINE")
    got = runs(seen)
    want = runs(canon)
    lens = [n * 10 for _, n in got]
    check(band_ok and [j for j, _ in got] == [j for j, _ in want]
          and all(abs(n * 10 - w * tl) <= 20 for (_, n), (_, w) in zip(got, want)),
          f"LISTEN {meta['title']}: the picture is {ctx.c('BAND_LTIT')} lines and the title's "
          f"{len(title_rows(meta))} lines show under it in turn, about {tl} frames each ({lens})")
    cart.run(20)
    rows = last_rows(cart)
    pf = write_lines(cart, PF_REGS)
    gone = not any(text_y(ctx, rows, r) for r in title_rows(meta))
    check(cart.ram("LST") == 0 and gone and cart.ram("BANDT") == ctx.c("BT_LFULL")
          and max(pf) >= ctx.c("BAND_LFUL") - 4,
          f"LISTEN: then the title is gone and the picture fills the screen (to line {max(pf)})")
    vcsemu.render(cart.vcs.frames, cart.frame() - 1, os.path.join(ctx.screens_dir, "vcsemu-listen.png"))
    tally(ctx, cart, "LISTEN, the title and the full picture")

    # one-line titles: gone after one line's time
    ones = [j for j in range(ctx.nsongs) if len(title_rows(ctx.meta["songs"][j])) == 1]
    if ones:
        cart = to_listen(ctx, ones[0])
        start = cart.frame()
        cart.run_until(lambda c: c.ram("LST") == 0, 400)
        n = cart.frame() - start
        check(abs(n - tl) <= 4, f"LISTEN {ctx.meta['songs'][ones[0]]['title']}: a one-line title shows "
              f"for {n} frames")

    # every verse, then ONE: the start screen, the next song chosen
    k = min(range(ctx.nsongs), key=lambda j: song_frames(ctx.meta["songs"][j]))
    meta = ctx.meta["songs"][k]
    cart = to_listen(ctx, k, pl=0)
    verses = []
    cart.hooks.append(lambda c, i: (c.ram("SCREEN") == ctx.c("SC_LISTEN") and
                                    (not verses or verses[-1] != c.ram("VERSE")) and verses.append(c.ram("VERSE"))))
    ok = cart.run_until(lambda c: c.ram("SCREEN") != ctx.c("SC_LISTEN"),
                        song_frames(meta) + 60 * len(meta["verses"]) + 600)
    check(ok and verses == list(range(len(meta["verses"]))) and cart.ram("SCREEN") == ctx.c("SC_START")
          and cart.ram("MODE") == 2 and cart.ram("SONG") == (k + 1) % ctx.nsongs,
          f"LISTEN {meta['title']}, PLAYLIST ONE: all {len(meta['verses'])} verses ({verses}), then "
          f"LISTEN's start screen with the next song chosen")
    tally(ctx, cart, f"LISTEN {meta['title']}, every verse")

    # each PLAYLIST value, from the first song and from the last
    nxt = 1 % ctx.nsongs
    for pl, k, want_scr, want_song, label in (
            (0, 0, "SC_START", nxt, "ONE, song 1: back to the start screen, song 2 chosen"),
            (0, last, "SC_START", 0, "ONE, the last song: the start screen, song 1 chosen"),
            (1, 0, "SC_LISTEN", nxt, "ALL, song 1: the next song plays"),
            (1, last, "SC_START", 0, "ALL, the last song: the start screen, song 1 chosen"),
            (2, 0, "SC_LISTEN", nxt, "LOOP ALL, song 1: the next song plays"),
            (2, last, "SC_LISTEN", 0, "LOOP ALL, the last song: round to song 1"),
            (3, 0, "SC_LISTEN", 0, "LOOP ONE, song 1: song 1 again"),
            (3, last, "SC_LISTEN", last, "LOOP ONE, the last song: the last song again")):
        cart = to_listen(ctx, k, pl=pl)
        cart.run(30)
        if pl == 3:
            # the same song again: run until its title shows again
            n_v = len(ctx.meta["songs"][k]["verses"])
            poke(cart, "VERSE", n_v - 1)
            seen = {"prev": cart.ram("LST"), "up": False}

            def rise(c, i, seen=seen):
                v = c.ram("LST")
                seen["up"] = seen["up"] or v > seen["prev"]
                seen["prev"] = v
            cart.hooks.append(rise)
            limit = max(v["length"] for v in ctx.meta["songs"][k]["verses"]) + 600
            cart.run_until(lambda c: seen["up"] or c.ram("SCREEN") != ctx.c("SC_LISTEN"), limit)
            cart.run(2)
        else:
            end_verse(ctx, cart)
        check(cart.ram("SCREEN") == ctx.c(want_scr) and cart.ram("SONG") == want_song
              and (want_scr != "SC_LISTEN" or (cart.ram("VERSE") == 0 and cart.ram("LST") > 0)),
              f"LISTEN, PLAYLIST {label} (screen {SCREEN_NAMES[cart.ram('SCREEN')]}, song {cart.ram('SONG') + 1})")
        tally(ctx, cart, f"LISTEN, PLAYLIST {PLAYLISTS[pl]}")

    # the controls: Select plays the next song, fire goes to the start screen
    cart = to_listen(ctx, 0)
    cart.run(30)
    cart.tap(swchb=SELECT)
    check(cart.ram("SCREEN") == ctx.c("SC_LISTEN") and cart.ram("SONG") == 1 % ctx.nsongs
          and cart.ram("LST") > 0, "LISTEN: Game Select plays the next song, title first")
    cart.tap(fire=True)
    check(cart.ram("SCREEN") == ctx.c("SC_START") and cart.ram("SONG") == 1 % ctx.nsongs,
          "LISTEN: fire goes back to its start screen")
    tally(ctx, cart, "LISTEN with the controls")


# ------------------------------------------------------------ snow

def enable_lines(fr, reg):
    """The visible lines of a frame at whose end object `reg` (ENAM0, ENAM1
    or ENABL) is switched on."""
    vis = vcsemu.visible_range(fr)[0]
    on, out = False, set()
    writes = sorted(w for w in fr["writes"] if w[1] == reg)
    wi = 0
    for line in range(vis[0], vis[1]):
        end = fr["start"] + (line + 1) * 76
        while wi < len(writes) and writes[wi][0] < end:
            on = bool(writes[wi][2] & 2)
            wi += 1
        if on:
            out.add(line - vis[0])
    return out


ENAM0, ENAM1, ENABL = 0x1D, 0x1E, 0x1F


def test_snow(ctx):
    """A scene with snow: the missiles and the ball fall as flakes, each at
    its own speed, round to the top; other scenes and the title have none."""
    pm = ctx.meta["pictures"]
    items = pm["items"]
    snowy = [j for j in range(pm["nscenes"]) if rom_byte(ctx, 2, "SCSNOW", j)]
    plain = [j for j in range(pm["nscenes"]) if j not in snowy]
    # no snow: every other scene in SING and LISTEN, the patterns, the title
    for mode in (0, 2):
        cart = start_mode(ctx, mode, wait=6)
        if mode == 2:
            poke(cart, "LST", 0)
        bad = []
        for v in [2 + j for j in plain] + [pm["first_pat"]]:
            poke(cart, "PICSEL", v)
            cart.run(6)
            for fr in cart.vcs.frames[-4:]:
                if any(enable_lines(fr, r) for r in (ENAM0, ENAM1)):
                    bad.append(items[v]["name"])
                    break
        check(not bad, f"{MODES[mode]}: the scenes without snow and the patterns draw no flakes ({bad})")
    if not snowy:
        check(True, "this volume has no scene with snow")
        return
    for j in snowy:
        v = 2 + j
        name = items[v]["name"]
        colour = rom_byte(ctx, 2, "SCSNOW", j)
        cart = to_title(ctx)
        poke(cart, "PICSEL", v)
        cart.run(20)
        none = not any(enable_lines(fr, r) for fr in cart.vcs.frames[-16:] for r in (ENAM0, ENAM1, ENABL))
        check(cart.ram("PICITEM") == v and none, f"the title with {name}: no snow (its band has no time for it)")
        tally(ctx, cart, f"the title with {name}")
        for mode, step, where in ((0, 3, "SING"), (2, 4, "LISTEN")):
            cart = start_mode(ctx, mode, pic=v, wait=6)
            if mode == 2:
                cart.run_until(lambda c: c.ram("LST") == 0, 600)
            cart.run(70)
            frames = cart.vcs.frames
            last = len(frames) - 1
            m0 = [enable_lines(frames[i], ENAM0) for i in range(last - 64, last + 1)]
            m1 = [enable_lines(frames[i], ENAM1) for i in range(last - 64, last + 1)]
            bl = [enable_lines(frames[i], ENABL) for i in range(last - 64, last + 1)]
            period = 8 * step
            def moves(seq, every):
                # each line on moves down a step every `every` frames, round
                # every 8 steps; compared away from the band's ends
                bad = 0
                for a, b in zip(seq, seq[every:]):
                    inner = {l for l in a if 2 * period <= l < 3 * period}
                    if not inner or {(l + step) for l in inner} - b:
                        bad += 1
                return bad
            seen0 = sorted({l % period for x in m0 for l in x})
            check(all(m0) and moves(m0, 4) == 0 and len(seen0) == period,
                  f"{where} with {name}: missile 0's flakes fall a step ({step} lines) every 4 frames, a "
                  f"flake every 8 steps, round to the top ({len(seen0)} of {period} lines reached)")
            check(all(m1) and moves(m1, 8) == 0,
                  f"{where} with {name}: missile 1's flakes fall a step every 8 frames")
            tops = [min(x) for x in bl if x]
            check(len(tops) >= 20 and len(set(tops)) >= 5,
                  f"{where} with {name}: the ball falls as a flake near the top ({len(set(tops))} places)")
            # in the picture: snow-coloured flakes at missile 0's place and its copy
            x0 = cart.ram("SNX0")
            rows, _ = vcsemu.render_rows(frames, last)
            band = ctx.c("BAND_SING") if mode == 0 else ctx.c("BAND_LFUL")
            flakes = [(x, y) for y in range(band) for x in range(160)
                      if rows[y][x] == colour and abs(x - (x0 - 1)) <= 2 and y in m0[-1]]
            check(len(flakes) >= 4, f"{where} with {name}: the flakes are drawn in the snow's colour "
                  f"(${colour:02X}) at missile 0's place ({len(flakes)} pixels)")
            vcsemu.render(frames, last, os.path.join(ctx.screens_dir, f"vcsemu-{where.lower()}-snow.png"))
            vcsemu.render(frames, last - 6, os.path.join(ctx.screens_dir, f"vcsemu-{where.lower()}-snow-b.png"))
            tally(ctx, cart, f"{where} with {name} and its snow")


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


def taps_to(ctx, song, mode, rows=(), go=True):
    """Checker taps: the title, right to the mode, fire; on its start screen
    right on SONG to the song, then for each (kind, pushes) in rows down to
    that row and right (or left, if pushes < 0) that many times; then down
    to START and fire (it acts when let go). Returns (taps, the frame the
    mode starts, or the frame after the last tap)."""
    taps, f = [], 40
    for _ in range(mode):
        taps.append(f"right@{f}-{f + 2}")
        f += 12
    taps.append(f"fire@{f}-{f + 2}")
    f += 30
    for _ in range(song):
        taps.append(f"right@{f}-{f + 2}")
        f += 12
    at = 0
    for kind, pushes in rows:
        want = ROWS[mode].index(kind)
        while at < want:
            taps.append(f"down@{f}-{f + 2}")
            f += 12
            at += 1
        for _ in range(abs(pushes)):
            taps.append(f"{'right' if pushes > 0 else 'left'}@{f}-{f + 2}")
            f += 12
    if go:
        while at < len(ROWS[mode]) - 1:
            taps.append(f"down@{f}-{f + 2}")
            f += 12
            at += 1
        taps.append(f"fire@{f}-{f + 2}")
        f += 3
    return taps, f


def tap_args(taps):
    return [a for t in taps for a in ("--tap", t)]


def independent(ctx, k_play):
    """The studio's checker on every screen, and the harness for the switches."""
    pm = ctx.meta["pictures"]
    first = pm["first_spr"]
    run_checker(ctx, [], "title", 200)
    for mode in (0, 1, 2):
        taps, f = taps_to(ctx, 2 % ctx.nsongs, mode, go=False)
        run_checker(ctx, tap_args(taps + [f"down@{f}-{f + 2}"]), f"start-{MODES[mode].lower()}", f + 60)
    sing = ctx.meta["songs"][0]
    taps, f = taps_to(ctx, 0, 0)
    run_checker(ctx, tap_args(taps), "sing", f + 60 + sing["starts"][6])
    taps, f = taps_to(ctx, 0, 1)
    run_checker(ctx, tap_args(taps), "play", f + ctx.c("LEAD") + 200)
    song = ctx.meta["songs"][k_play]
    taps, f = taps_to(ctx, k_play, 1)
    run_checker(ctx, tap_args(taps), "result", f + ctx.c("LEAD") + song["length"] + 45 + 60)

    taps, f = taps_to(ctx, 0, 1)
    pl = f + ctx.c("LEAD")
    taps += [f"right@{pl + 20}-{pl + 50}", f"left@{pl + 70}-{pl + 72}", f"left@{pl + 90}-{pl + 92}",
             f"fire@{pl + 110}-{pl + 112}", f"fire@{pl + 140}-{pl + 290}"]
    run_checker(ctx, tap_args(taps), "play-step", pl + 330)
    # PLAY with STICK CATCH: steered, fire pressed now and then
    taps, f = taps_to(ctx, 0, 1, rows=[("STICK", 2)])
    pc = f + ctx.c("LEAD")
    taps += [f"right@{pc + 20}-{pc + 22}", f"fire@{pc + 40}-{pc + 42}", f"left@{pc + 60}-{pc + 62}",
             f"left@{pc + 80}-{pc + 82}", f"fire@{pc + 100}-{pc + 102}"]
    run_checker(ctx, tap_args(taps), "play-catch", pc + 300)
    taps, f = taps_to(ctx, 0, 2)
    run_checker(ctx, tap_args(taps), "listen-title", f + 60)
    run_checker(ctx, tap_args(taps), "listen", f + 420)
    # PLAY at HARD with no input: the warning flash, then the result
    taps, f = taps_to(ctx, 0, 1, rows=[("LEVEL", 1)])
    run_checker(ctx, tap_args(taps), "play-hard", f + ctx.c("LEAD") + 900)
    # fire held on a start screen: the title
    taps, f = taps_to(ctx, 0, 0, go=False)
    run_checker(ctx, tap_args(taps + [f"fire@{f}-{f + 160}"]), "start-hold", f + 200)

    # the pictures in 6502.ts: the chooser, then a choice of each kind in SING
    # and in LISTEN
    taps, f = taps_to(ctx, 0, 0, rows=[("PICTURE", -1)], go=False)
    taps.append(f"fire@{f}-{f + 2}")
    f += 20
    for _ in range(first):          # left from the first sprite to AUTO
        taps.append(f"left@{f}-{f + 2}")
        f += 10
    run_checker(ctx, tap_args(taps), "pick", f + 40)
    picks = [("scene", 2), ("pattern-rainbow", pm["first_pat"]),
             ("pattern-maze", pm["first_pat"] + 5), ("pattern-flash", pm["first_pat"] + 4),
             ("sprite-tile", first)]
    for (label, item), mode in [(p, m) for p in picks for m in (0, 2)]:
        taps, f = taps_to(ctx, 0, mode, rows=[("PICTURE", item)])
        name = ("sing-" if mode == 0 else "listen-") + label
        run_checker(ctx, tap_args(taps), name, f + (150 if mode == 0 else 420))
    # a sprite BIG: the chooser's TILE / BIG line
    for mode in (0, 2):
        taps, f = taps_to(ctx, 0, mode, rows=[("PICTURE", -1)], go=False)
        taps.append(f"fire@{f}-{f + 2}")
        f += 20
        for _ in range(3):
            taps.append(f"down@{f}-{f + 2}")
            f += 12
        taps += [f"right@{f}-{f + 2}", f"fire@{f + 12}-{f + 14}"]
        f += 40
        for _ in range(len(ROWS[mode]) - 1 - ROWS[mode].index("PICTURE")):
            taps.append(f"down@{f}-{f + 2}")
            f += 12
        taps.append(f"fire@{f}-{f + 2}")
        name = ("sing-" if mode == 0 else "listen-") + "sprite-big"
        run_checker(ctx, tap_args(taps), name, f + (150 if mode == 0 else 420))
    # CYCLE in LISTEN past frame 1024, where the picture changes
    taps, f = taps_to(ctx, 0, 2, rows=[("PICTURE", 1)])
    run_checker(ctx, tap_args(taps), "listen-cycle", 1200)
    # the snow, where a volume has it
    snowy = [j for j in range(pm["nscenes"]) if rom_byte(ctx, 2, "SCSNOW", j)]
    for j in snowy[:1]:
        for mode in (0, 2):
            taps, f = taps_to(ctx, 0, mode, rows=[("PICTURE", 2 + j)])
            name = ("sing-" if mode == 0 else "listen-") + "snow"
            run_checker(ctx, tap_args(taps), name, f + (150 if mode == 0 else 420))

    # the harness: every screen, the console switches, the ball's landing
    peek = [ctx.c(n) for n in ("SCREEN", "SONG", "MODE", "ONELANE", "LYRL", "BALLPOS", "HITS")]
    taps, f = taps_to(ctx, 0, 0)
    targs = tap_args(taps)
    d = run_harness(ctx, targs + ["--tap", f"select@{f + 120}-{f + 122}",
                                  "--tap", f"reset@{f + 200}-{f + 202}", "--diff", "A"],
                    f + 240, peek)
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
    check(set(lines) == {262}, f"6502.ts (harness), title to SING, Select, Reset: every frame 262 lines "
          f"({len(lines)} frames)")
    scr = [r[0] for r in d["ram"]]
    at_sel = d["ram"][f + 160]
    check(ctx.c("SC_START") in scr and at_sel[0] == ctx.c("SC_SING") and at_sel[1] == 1 % ctx.nsongs
          and scr[-1] == ctx.c("SC_TITLE"),
          "6502.ts (harness): the title, SING's start screen, SING; Game Select plays song 2; "
          "Game Reset goes to the title")
    # ball landing in 6502.ts: find a note start, then screenshot that frame
    lyr = [r[4] for r in d["ram"]]
    sing_frames = [j for j in range(1, f + 110) if scr[j] == ctx.c("SC_SING")]
    starts = [j for j in sing_frames if lyr[j] != lyr[j - 1]]
    if len(starts) > 4:
        j = starts[4]
        d2 = run_harness(ctx, targs + ["--shot", f"harness-sing@{j + 1}"], j + 3, peek)
        x = sing["verses"][0]["x"]
        check(d2["ram"][j][5] in [ctx.c("BALLX0") + v for v in x],
              f"6502.ts (harness): at a note start the ball is at a syllable's centre "
              f"(ballPos {d2['ram'][j][5]})")
        shot = os.path.join(ctx.screens_dir, "harness-sing.png")
        if os.path.exists(shot):
            check_shot_ball(ctx, shot, sing, d2["ram"][j][5])
    # the left difficulty switch acts when moved: power on at either, PLAY
    # is NORMAL (three lanes); moved to B, EASY (one lane); to A, NORMAL
    for diff, flips, want, label, shot in (
            ("A", [], 0, "at A from power-on", "a"), ("B", [], 0, "at B from power-on", "b"),
            ("A", ["B@20"], 1, "moved to B", "moved-b"),
            ("B", ["A@20", "B@25", "A@30"], 0, "moved to A, B, then A", "moved-aba")):
        taps, f = taps_to(ctx, 0, 1)
        d = run_harness(ctx, tap_args(taps) + [a for fl in flips for a in ("--flip", fl)] +
                        ["--diff", diff, "--shot", f"play-difficulty-{shot}@{f + ctx.c('LEAD') + 200}"],
                        f + ctx.c("LEAD") + 210, peek)
        check(set(d["lines"][2:]) == {262} and d["ram"][-1][3] >> 7 == want,
              f"6502.ts (harness), PLAY with the left difficulty {label}: "
              f"{'one lane' if want else 'three lanes'}, every frame 262 lines")


def check_shot_ball(ctx, path, sing, ballpos):
    """In 6502.ts's picture, is the ball's centre over the syllable's centre?
    The ball is the only thing drawn as a single 4-pixel run on its lines
    from 20 lines above the words down."""
    from PIL import Image
    im = Image.open(path).convert("RGB")
    w, h = im.size
    sx, sy = w // 160, 2
    px = [[im.getpixel((x * sx + 1, y * sy)) for x in range(160)] for y in range(h // sy)]
    # the sky behind the words: the commonest colour in the lower third
    # (the middle of the screen is now in the picture)
    from collections import Counter
    bg = Counter(p for r in px[len(px) * 2 // 3:] for p in r).most_common(1)[0][0]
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
        if y < at[1] - 20:
            continue            # the ball is among the words, not in the picture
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
    test_title(ctx)
    test_start(ctx)
    test_switch(ctx)
    test_controls(ctx)
    test_pictures(ctx)
    test_cycle(ctx)
    test_snow(ctx)
    test_sing_band(ctx)
    test_listen(ctx)
    songs = range(1) if args.quick else range(ctx.nsongs)
    for k in songs:
        sing_song(ctx, k)
    shortest = min(range(ctx.nsongs), key=lambda k: ctx.meta["songs"][k]["length"])
    test_play(ctx, shortest)
    test_catch(ctx, shortest)
    for k in songs:
        test_catch_song(ctx, k)
    test_streak_colours(ctx)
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
