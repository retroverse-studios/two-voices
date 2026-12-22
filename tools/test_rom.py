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


SCREEN_NAMES = ["title", "menu", "sing", "listen", "play", "result", "pick", "options"]
MODE_LINES = ["MSING", "MPLAY", "MLISTEN", "MOPTS"]
LEVELS = ["EASY", "NORMAL", "HARD"]
LEVEL_LINES = ["LVEASY", "LVNORM", "LVHARD"]
AFTERS = ["STOP", "NEXT", "LOOP"]
AFTER_LINES = ["AFSTOP", "AFNEXT", "AFLOOP"]
STICKS = ["STEP", "HOLD", "CATCH"]
STICK_LINES = ["STSTEP", "STHOLD", "STCATCH"]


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
    """From the menu (song 1, SING): move down to the song, right to the mode."""
    for _ in range(song):
        cart.tap(DOWN, wait=4)
    for _ in range(mode):
        cart.tap(RIGHT, wait=4)


def level(cart):
    return cart.ram("OPTS") & 3


def after(cart):
    return cart.ram("OPTS") >> 2 & 3


def stick(cart):
    """STICK: 0 STEP, 1 HOLD, 2 CATCH."""
    o = cart.ram("OPTS")
    return 1 if o & 0x80 else 2 if o & 0x20 else 0


def lane(cart):
    """PLAY: the catcher's lane bit (1 low, 2 middle, 4 high)."""
    return cart.ram("ONELANE") & 7


def easy_lane(cart):
    return cart.ram("ONELANE") >> 7


def open_options(cart):
    """From the menu: right to OPTIONS, fire."""
    for _ in range(3 - cart.ram("MODE")):
        cart.tap(RIGHT, wait=4)
    cart.tap(fire=True, wait=6)


def set_options(cart, lv=None, af=None, st=None):
    """From the menu: set LEVEL, AFTER and STICK on the options screen, then
    back to the menu (fire), with the mode SING again."""
    open_options(cart)
    if lv is not None:
        for _ in range(2):
            cart.tap(LEFT, wait=3)
        for _ in range(lv):
            cart.tap(RIGHT, wait=3)
    if af is not None:
        cart.tap(DOWN, wait=3)
        cart.tap(DOWN, wait=3)
        for _ in range(2):
            cart.tap(LEFT, wait=3)
        for _ in range(af):
            cart.tap(RIGHT, wait=3)
    if st is not None:
        while cart.ram("OPTROW") < 3:
            cart.tap(DOWN, wait=3)
        while stick(cart) != st:
            cart.tap(RIGHT, wait=3)
    cart.tap(fire=True, wait=4)
    for _ in range(3):
        cart.tap(LEFT, wait=3)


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
            (RIGHT, 0, 1, "right: PLAY"), (RIGHT, 0, 2, "right again: LISTEN"),
            (RIGHT, 0, 3, "right again: OPTIONS"), (RIGHT, 0, 3, "right on OPTIONS stays"),
            (LEFT, 0, 2, "left: LISTEN"), (LEFT, 0, 1, "left: PLAY"),
            (LEFT, 0, 0, "left: SING"), (LEFT, 0, 0, "left on SING stays")):
        cart.tap(swcha)
        rows = last_rows(cart)
        shown = line_at(ctx, rows, MODE_LINES[want_mode]) is not None
        steps.append(check(cart.ram("SONG") == want_song and cart.ram("MODE") == want_mode and shown,
                           f"menu, {label} (song {cart.ram('SONG') + 1}, mode {cart.ram('MODE')}, "
                           f"its line drawn: {shown})"))
    # the menu's two rows: the song (number and title) and the mode; nothing else
    rows = last_rows(cart)
    ys = [line_at(ctx, rows, "MSING")]
    check(ys[0] is not None and ys[0][1] > 100, "menu: the mode is the last line, under the song")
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
    cart.tap(RIGHT)
    cart.tap(fire=True)
    check(cart.ram("SCREEN") == ctx.c("SC_LISTEN"), "fire with LISTEN chosen starts LISTEN")
    cart.run(100)
    cart.tap(swchb=DIFF_A & ~1)
    check(cart.ram("SCREEN") == ctx.c("SC_MENU"), "Game Reset in LISTEN returns to the menu")
    cart.tap(RIGHT)
    cart.tap(fire=True)
    check(cart.ram("SCREEN") == ctx.c("SC_OPTS") and cart.ram("OPTROW") == 0,
          "fire with OPTIONS chosen opens the options, at LEVEL")
    cart.tap(swchb=DIFF_A & ~1)
    check(cart.ram("SCREEN") == ctx.c("SC_MENU"), "Game Reset on the options returns to the menu")
    tally(ctx, cart, "title, menu, SING, PLAY, LISTEN and the options with the controls")


# ---------------------------------------------------------------------- options

def marker_on(ctx, rows, xy):
    """Is the options' marker (the ball) beside the line drawn at xy?"""
    if xy is None:
        return False
    y = xy[1]
    x = ctx.c("OPTX")
    return all(sum(1 for c in rows[y + dy][x - 4:x + 8] if c == ctx.c("MODECOL")) >= 3 for dy in range(10))


def test_options(ctx):
    cart = to_menu(ctx)
    check(level(cart) == 1 and after(cart) == 2 and stick(cart) == 0,
          "power-on: LEVEL is NORMAL, AFTER is LOOP and STICK is STEP")
    open_options(cart)
    rows = last_rows(cart)
    heading = line_at(ctx, rows, "OPTIONS")
    lines = [line_at(ctx, rows, n) for n in ("LVNORM", "PICTURE", "AFLOOP", "STSTEP", "BACK")]
    check(cart.ram("SCREEN") == ctx.c("SC_OPTS") and cart.ram("OPTROW") == 0 and heading is not None
          and all(lines) and [y for _, y in lines] == sorted(y for _, y in lines)
          and marker_on(ctx, rows, lines[0]),
          f"options: the heading, then LEVEL NORMAL, PICTURE, AFTER LOOP, STICK STEP and BACK, the marker on LEVEL "
          f"({heading}, {lines})")
    row_lines = lambda lv, af, st: [LEVEL_LINES[lv], "PICTURE", AFTER_LINES[af], STICK_LINES[st], "BACK"]
    seq = [(RIGHT, 0, 2, 2, 0, "LEVEL, right: HARD"), (RIGHT, 0, 2, 2, 0, "right on HARD stays"),
           (LEFT, 0, 1, 2, 0, "left: NORMAL"), (LEFT, 0, 0, 2, 0, "left: EASY"),
           (LEFT, 0, 0, 2, 0, "left on EASY stays"), (RIGHT, 0, 1, 2, 0, "right: NORMAL"),
           (DOWN, 1, 1, 2, 0, "down: PICTURE"), (RIGHT, 1, 1, 2, 0, "right on PICTURE changes nothing"),
           (DOWN, 2, 1, 2, 0, "down: AFTER"), (LEFT, 2, 1, 1, 0, "AFTER, left: NEXT"),
           (LEFT, 2, 1, 0, 0, "left: STOP"), (LEFT, 2, 1, 0, 0, "left on STOP stays"),
           (RIGHT, 2, 1, 1, 0, "right: NEXT"), (RIGHT, 2, 1, 2, 0, "right: LOOP"),
           (RIGHT, 2, 1, 2, 0, "right on LOOP stays"), (DOWN, 3, 1, 2, 0, "down: STICK"),
           (RIGHT, 3, 1, 2, 1, "STICK, right: HOLD"), (RIGHT, 3, 1, 2, 2, "right: CATCH"),
           (RIGHT, 3, 1, 2, 0, "right on CATCH: round to STEP"), (LEFT, 3, 1, 2, 2, "left on STEP: round to CATCH"),
           (LEFT, 3, 1, 2, 1, "left: HOLD"), (LEFT, 3, 1, 2, 0, "left: STEP"),
           (DOWN, 4, 1, 2, 0, "down: BACK"), (DOWN, 4, 1, 2, 0, "down on BACK stays"),
           (UP, 3, 1, 2, 0, "up: STICK"), (UP, 2, 1, 2, 0, "up: AFTER"), (UP, 1, 1, 2, 0, "up: PICTURE"),
           (UP, 0, 1, 2, 0, "up: LEVEL"), (UP, 0, 1, 2, 0, "up on LEVEL stays")]
    for swcha, row, lv, af, st, label in seq:
        cart.tap(swcha, wait=3)
        rows = last_rows(cart)
        at = [line_at(ctx, rows, n) for n in row_lines(lv, af, st)]
        ok = (cart.ram("OPTROW") == row and level(cart) == lv and after(cart) == af and stick(cart) == st
              and all(at) and marker_on(ctx, rows, at[row])
              and not any(marker_on(ctx, rows, at[r]) for r in range(5) if r != row))
        check(ok, f"options, {label}: line {row}, LEVEL {LEVELS[level(cart)]}, AFTER {AFTERS[after(cart)]}, "
              f"STICK {STICKS[stick(cart)]}, each line drawn with the marker on the chosen one")
    cart.tap(fire=True)
    check(cart.ram("SCREEN") == ctx.c("SC_MENU"), "options: fire on LEVEL goes back to the menu")
    cart.tap(fire=True)
    check(cart.ram("SCREEN") == ctx.c("SC_OPTS") and level(cart) == 1 and after(cart) == 2,
          "options: they open again with the settings kept")
    cart.tap(DOWN)
    cart.tap(fire=True, wait=10)
    check(cart.ram("SCREEN") == ctx.c("SC_PICK"), "options: fire on PICTURE opens the picture chooser")
    cart.tap(RIGHT)
    cart.tap(fire=True)
    check(cart.ram("SCREEN") == ctx.c("SC_OPTS") and cart.ram("OPTROW") == 1 and cart.ram("PICSEL") == 1,
          "the chooser: fire chooses the picture and goes back to the options, on PICTURE")
    cart.tap(DOWN)
    cart.tap(fire=True)
    check(cart.ram("SCREEN") == ctx.c("SC_MENU"), "options: fire on AFTER goes back to the menu")
    cart.tap(fire=True)
    for _ in range(3):
        cart.tap(DOWN)
    cart.tap(fire=True)
    check(cart.ram("SCREEN") == ctx.c("SC_MENU"), "options: fire on STICK goes back to the menu")
    cart.tap(fire=True)
    for _ in range(4):
        cart.tap(DOWN)
    cart.tap(fire=True)
    check(cart.ram("SCREEN") == ctx.c("SC_MENU"), "options: fire on BACK goes back to the menu")
    vcsemu.render(cart.vcs.frames, cart.frame() - 1, os.path.join(ctx.screens_dir, "vcsemu-menu.png"))
    open_options(cart)
    vcsemu.render(cart.vcs.frames, cart.frame() - 1, os.path.join(ctx.screens_dir, "vcsemu-options.png"))
    cart.tap(fire=True)
    cart.tap(fire=True)
    cart.tap(swchb=DIFF_A & ~2)
    check(cart.ram("SCREEN") == ctx.c("SC_MENU") and cart.ram("SONG") == 1 % ctx.nsongs,
          "options: Game Select goes to the menu with the next song")
    tally(ctx, cart, "the options screen, every line and value")


def test_switch(ctx):
    """The left difficulty switch acts when it is moved; the options screen
    sets LEVEL too; the last change counts."""
    for start, name in ((DIFF_B, "B"), (DIFF_A, "A")):
        cart = Cart(ctx, start)
        cart.run(30)
        check(level(cart) == 1, f"power on with the left difficulty at {name}: LEVEL is NORMAL")
    cart = Cart(ctx, DIFF_B)
    cart.run(30)
    cart.tap(fire=True)
    set_options(cart, lv=2)
    check(level(cart) == 2, "the options set LEVEL to HARD, the switch still at B")
    cart.swchb = DIFF_A
    cart.run(4)
    check(level(cart) == 1, "moving the switch to A sets NORMAL")
    cart.swchb = DIFF_B
    cart.run(4)
    a = level(cart)
    cart.run(60)
    check(a == 0 and level(cart) == 0, "moving it to B sets EASY, and it stays EASY")
    set_options(cart, lv=2)
    cart.run(60)
    check(level(cart) == 2, "the options set HARD after it; the switch, not moved, leaves it HARD")
    cart.swchb = DIFF_A
    cart.run(4)
    check(level(cart) == 1, "moving the switch again sets NORMAL")
    choose(cart, 0, 1)
    cart.tap(fire=True, wait=4)
    check(cart.ram("SCREEN") == ctx.c("SC_PLAY") and easy_lane(cart) == 0, "PLAY at NORMAL: three lanes")
    cart.swchb = DIFF_B
    cart.run(4)
    cart.tap(swchb=DIFF_B & ~1)
    cart.tap(fire=True, wait=4)
    check(cart.ram("SCREEN") == ctx.c("SC_PLAY") and easy_lane(cart) == 1,
          "the switch moved to B during PLAY: the next PLAY is EASY, one lane")
    tally(ctx, cart, "the left difficulty switch and LEVEL")


# ---------------------------------------------------------------------- controls

def hold(cart, swcha=CENTRE, fire=False, n=20):
    """Hold the stick (and fire) for n frames from the next frame, then let go."""
    cart.press(cart.frame() + 1, swcha, fire, n=n)
    cart.run(n)
    cart.run(2)


def start_mode(ctx, mode, song=0, lv=1, st=0):
    cart = to_menu(ctx)
    if lv != 1 or st:
        set_options(cart, lv=None if lv == 1 else lv, st=st or None)
    choose(cart, song, mode)
    cart.tap(fire=True, wait=4)
    return cart


def test_controls(ctx):
    """PLAY's STICK option (STEP and HOLD), and the joystick doing what the
    console switches do: fire to the menu in SING, LISTEN and (held) PLAY;
    right and left for the next and previous song in SING and LISTEN."""
    n = ctx.nsongs
    sc = lambda c: c.ram("SCREEN")

    # STEP (the default): one lane a push, kept when let go, round both ways
    keep = lambda c, i: poke(c, "MISSRUN", 0)      # notes missed here must not stop the song
    cart = start_mode(ctx, 1, lv=1)
    cart.hooks.append(keep)
    check(sc(cart) == ctx.c("SC_PLAY") and stick(cart) == 0 and lane(cart) == 2 and easy_lane(cart) == 0,
          "PLAY, STICK STEP (the default): the catcher starts in the middle lane")
    got = []
    for push, want, label in ((RIGHT, 4, "right: high"), (RIGHT, 1, "right on high: round to low"),
                              (RIGHT, 2, "right: middle"), (LEFT, 1, "left: low"),
                              (LEFT, 4, "left on low: round to high"), (LEFT, 2, "left: middle")):
        cart.press(cart.frame() + 1, push, n=30)
        cart.run(30)
        held = lane(cart)
        cart.run(20)
        got.append((label, held, lane(cart)))
        check(sc(cart) == ctx.c("SC_PLAY") and held == want and lane(cart) == want,
              f"PLAY, STEP, {label}: held for 30 frames it moves one lane and does not repeat; "
              f"let go, it stays (lane {held}, then {lane(cart)})")
    cart.tap(swchb=DIFF_A & ~1)
    tally(ctx, cart, "PLAY with STICK STEP, pushes held and let go")

    # HOLD: the catcher follows the stick, as before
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

    # PLAY: fire held about 2 seconds goes to the menu; short presses and a
    # press held a little long do not; the hold counts from a fresh press
    cart = start_mode(ctx, 1, lv=0)
    for _ in range(12):
        cart.tap(fire=True, wait=6)
    hold(cart, fire=True, n=60)
    a = sc(cart)
    hold(cart, fire=True, n=100)
    b = sc(cart)
    check(a == ctx.c("SC_PLAY") and b == ctx.c("SC_PLAY"),
          "PLAY: short presses and fire held 1 or 1.7 seconds keep playing")
    cart.press(cart.frame() + 1, fire=True, n=200)
    cart.run(1)
    t0 = cart.frame()
    cart.run_until(lambda c: sc(c) != ctx.c("SC_PLAY"), 200)
    took = cart.frame() - t0
    check(sc(cart) == ctx.c("SC_MENU") and 105 <= took <= 135,
          f"PLAY: fire held from a fresh press goes to the menu after {took} frames (about 2 seconds)")
    cart.run(80)
    check(sc(cart) == ctx.c("SC_MENU"), "the menu: fire still held from PLAY does not start a song")
    tally(ctx, cart, "PLAY, fire held to go to the menu")
    # held over from the menu: no fresh press, so no count
    cart = to_menu(ctx)
    set_options(cart, lv=0)
    choose(cart, 0, 1)
    cart.press(cart.frame() + 1, fire=True, n=260)
    cart.run(250)
    check(sc(cart) == ctx.c("SC_PLAY"), "PLAY: fire held over from the menu, 4 seconds, does not end PLAY")

    # SING and LISTEN: fire to the menu; right and left change the song
    for mode, name in ((0, "SING"), (2, "LISTEN")):
        want = ctx.c("SC_SING") if mode == 0 else ctx.c("SC_LISTEN")
        cart = to_menu(ctx)
        choose(cart, 0, mode)
        cart.press(cart.frame() + 1, fire=True, n=90)
        cart.run(90)
        check(sc(cart) == want, f"{name}: fire held over from the menu does not end it")
        cart.run(10)
        cart.tap(fire=True)
        check(sc(cart) == ctx.c("SC_MENU") and cart.ram("SONG") == 0,
              f"{name}: a fresh press of fire goes back to the menu, the song stopped")
        cart.run(20)
        check(sc(cart) == ctx.c("SC_MENU"), f"{name}: one press acts once (still on the menu)")
        cart = to_menu(ctx)
        choose(cart, 0, mode)
        cart.tap(fire=True, wait=60)
        steps = []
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
        cart.tap(swchb=DIFF_A & ~2)
        if mode == 0:
            check(sc(cart) == ctx.c("SC_MENU") and cart.ram("SONG") == 1 % n,
                  "SING: Game Select still goes to the menu with the next song")
        else:
            check(sc(cart) == want and cart.ram("SONG") == 1 % n,
                  "LISTEN: Game Select still plays the next song")
        cart.tap(swchb=DIFF_A & ~1)
        check(sc(cart) == ctx.c("SC_MENU"), f"{name}: Game Reset still goes to the menu")
        tally(ctx, cart, f"{name} with the joystick's song and menu controls")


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
    cart = to_menu(ctx)
    if lv != 1 or st:
        set_options(cart, lv=None if lv == 1 else lv, st=st or None)
    choose(cart, k, 1)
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
    as before, fire held still goes to the menu."""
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
    check(sc(cart) == ctx.c("SC_MENU") and 105 <= took <= 135,
          f"PLAY, STICK CATCH: fire held goes to the menu after {took} frames (about 2 seconds)")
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


def open_chooser(ctx):
    """Menu, OPTIONS, down to PICTURE, fire."""
    cart = to_menu(ctx)
    open_options(cart)
    cart.tap(DOWN, wait=4)
    cart.tap(fire=True, wait=10)
    return cart


def test_pictures(ctx):
    pm = ctx.meta["pictures"]
    items, pages = pm["items"], pm["pages"]
    n = len(items)
    cart = open_chooser(ctx)
    want = name_wanted("AUTO")
    check(cart.ram("SCREEN") == ctx.c("SC_PICK") and cart.ram("PKCUR") == 0 and name_shown(cart) == want,
          "fire on the options' PICTURE opens the chooser at AUTO, with its name drawn")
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

    # a scene: RIGHT twice (past CYCLE), fire
    cart.tap(RIGHT, wait=4)
    cart.tap(RIGHT, wait=4)
    cart.tap(fire=True, wait=4)
    check(cart.ram("SCREEN") == ctx.c("SC_OPTS") and cart.ram("PICSEL") == 2 and
          cart.ram("OPTROW") == 1,
          f"chooser: fire on {items[2]['name']} chooses it and goes back to the options")
    cart.tap(UP, wait=4)
    cart.tap(fire=True, wait=4)
    check(cart.ram("SCREEN") == ctx.c("SC_MENU") and
          cart.ram("PICBANK") == ctx.c("SCNBANK") and cart.ram("PICKERN") == ctx.c("K_SCENE"),
          f"the menu shows {items[2]['name']}")

    # a sprite, BIG: to the first sprite, down to the TILE / BIG line, right, fire
    first = pm["first_spr"]
    open_options(cart)
    cart.tap(DOWN, wait=4)
    cart.tap(fire=True, wait=10)
    check(cart.ram("PKCUR") == 2 and cart.ram("PKROW") == 0,
          "chooser: opens again at the picture chosen")
    for _ in range(first - 2):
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
    cart.tap(DOWN, wait=4)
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
    for k in range(2, first):
        shots[f"vcsemu-band-{items[k]['name'].lower().replace(' ', '-')}"] = k
    shots["vcsemu-band-tile"] = first
    shots["vcsemu-band-big"] = first | 0x80
    for where in ("title", "menu", "sing", "listen", "listen-full"):
        cart = Cart(ctx)
        cart.run(30)
        if where != "title":
            cart.tap(fire=True, wait=6)
        if where.startswith("listen"):
            choose(cart, 0, 2)
        if where != "title" and where != "menu":
            cart.tap(fire=True, wait=6)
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
    cart.tap(RIGHT, wait=8)
    check(items[1]["name"] == "CYCLE" and cart.ram("PKCUR") == 1 and cart.ram("PKPAGE") == 0 and
          cart.ram("PKCELL") == 1 and name_shown(cart) == name_wanted("CYCLE"),
          "chooser: CYCLE is the second picture of the first page, beside AUTO, with its name drawn")
    vcsemu.render(cart.vcs.frames, cart.frame() - 1, os.path.join(ctx.screens_dir, "vcsemu-pick-cycle.png"))
    cart.tap(fire=True, wait=4)
    check(cart.ram("SCREEN") == ctx.c("SC_OPTS") and cart.ram("PICSEL") == 1 and cart.ram("OPTROW") == 1,
          "chooser: fire on CYCLE chooses it (picSel 1) and goes back to the options")
    cart.tap(UP, wait=4)
    cart.tap(fire=True, wait=4)
    check(cart.ram("SCREEN") == ctx.c("SC_MENU") and cart.ram("PICSEL") == 1,
          "CYCLE is kept on the menu")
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

    # SING, the title and the menu with CYCLE: each kind, lines a frame
    for where in ("sing", "title", "menu"):
        cart = Cart(ctx)
        cart.run(30)
        if where != "title":
            cart.tap(fire=True, wait=6)
        if where == "sing":
            cart.tap(fire=True, wait=6)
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
    cart = to_menu(ctx)
    poke(cart, "PICSEL", 2)                     # the first scene
    cart.tap(fire=True, wait=60)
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


def to_listen(ctx, k, af=None, pic=2):
    cart = to_menu(ctx)
    if af is not None:
        set_options(cart, af=af)
    choose(cart, k, 2)
    if pic is not None:
        poke(cart, "PICSEL", pic)
    cart.tap(fire=True, wait=0)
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

    # every verse, then STOP: the menu, the next song chosen
    k = min(range(ctx.nsongs), key=lambda j: song_frames(ctx.meta["songs"][j]))
    meta = ctx.meta["songs"][k]
    cart = to_listen(ctx, k, af=0)
    verses = []
    cart.hooks.append(lambda c, i: (c.ram("SCREEN") == ctx.c("SC_LISTEN") and
                                    (not verses or verses[-1] != c.ram("VERSE")) and verses.append(c.ram("VERSE"))))
    ok = cart.run_until(lambda c: c.ram("SCREEN") != ctx.c("SC_LISTEN"),
                        song_frames(meta) + 60 * len(meta["verses"]) + 600)
    check(ok and verses == list(range(len(meta["verses"]))) and cart.ram("SCREEN") == ctx.c("SC_MENU")
          and cart.ram("SONG") == (k + 1) % ctx.nsongs,
          f"LISTEN {meta['title']}, AFTER STOP: all {len(meta['verses'])} verses ({verses}), then the "
          f"menu with the next song chosen")
    tally(ctx, cart, f"LISTEN {meta['title']}, every verse")

    # NEXT and LOOP, from the first song and from the last
    for af, k, want_scr, want_song, label in (
            (1, 0, "SC_LISTEN", 1 % ctx.nsongs, "NEXT, song 1: the next song plays"),
            (1, last, "SC_MENU", 0, "NEXT, the last song: the menu, with song 1 chosen"),
            (2, 0, "SC_LISTEN", 1 % ctx.nsongs, "LOOP, song 1: the next song plays"),
            (2, last, "SC_LISTEN", 0, "LOOP, the last song: round to song 1"),
            (0, last, "SC_MENU", 0, "STOP, the last song: the menu, with song 1 chosen")):
        cart = to_listen(ctx, k, af=af)
        cart.run(30)
        end_verse(ctx, cart)
        check(cart.ram("SCREEN") == ctx.c(want_scr) and cart.ram("SONG") == want_song
              and (want_scr != "SC_LISTEN" or (cart.ram("VERSE") == 0 and cart.ram("LST") > 0)),
              f"LISTEN, AFTER {label} (screen {SCREEN_NAMES[cart.ram('SCREEN')]}, song {cart.ram('SONG') + 1})")
        tally(ctx, cart, f"LISTEN, AFTER {AFTERS[af]}")

    # the controls: Select plays the next song, fire goes to the menu
    cart = to_listen(ctx, 0)
    cart.run(30)
    cart.tap(swchb=DIFF_A & ~2)
    check(cart.ram("SCREEN") == ctx.c("SC_LISTEN") and cart.ram("SONG") == 1 % ctx.nsongs
          and cart.ram("LST") > 0, "LISTEN: Game Select plays the next song, title first")
    cart.tap(fire=True)
    check(cart.ram("SCREEN") == ctx.c("SC_MENU") and cart.ram("SONG") == 1 % ctx.nsongs,
          "LISTEN: fire goes back to the menu")
    tally(ctx, cart, "LISTEN with the controls")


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
    for _ in range(mode):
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

    taps, f = taps_to(ctx, 0, 1)
    pl = f + 3 + ctx.c("LEAD")
    taps += [f"right@{pl + 20}-{pl + 50}", f"left@{pl + 70}-{pl + 72}", f"left@{pl + 90}-{pl + 92}",
             f"fire@{pl + 110}-{pl + 112}", f"fire@{pl + 140}-{pl + 290}"]
    run_checker(ctx, [a for t in taps for a in ("--tap", t)], "play-step", pl + 330)
    taps, f = taps_to(ctx, 0, 3)
    run_checker(ctx, [a for t in taps for a in ("--tap", t)], "options", f + 60)
    # PLAY with STICK CATCH: steered, fire pressed now and then
    taps += [f"down@{f + 12 * j}-{f + 12 * j + 2}" for j in range(1, 4)] + \
        [f"right@{f + 48}-{f + 50}", f"right@{f + 60}-{f + 62}", f"fire@{f + 72}-{f + 74}"] + \
        [f"left@{f + 84 + 12 * j}-{f + 86 + 12 * j}" for j in range(3)] + \
        [f"right@{f + 120}-{f + 122}", f"fire@{f + 132}-{f + 134}"]
    pc = f + 134 + ctx.c("LEAD")
    taps += [f"right@{pc + 20}-{pc + 22}", f"fire@{pc + 40}-{pc + 42}", f"left@{pc + 60}-{pc + 62}",
             f"left@{pc + 80}-{pc + 82}", f"fire@{pc + 100}-{pc + 102}"]
    run_checker(ctx, [a for t in taps for a in ("--tap", t)], "play-catch", pc + 300)
    taps, f = taps_to(ctx, 0, 2)
    run_checker(ctx, [a for t in taps for a in ("--tap", t)], "listen-title", f + 60)
    run_checker(ctx, [a for t in taps for a in ("--tap", t)], "listen", f + 420)
    # PLAY at HARD with no input: the warning flash, then the result
    taps, f = taps_to(ctx, 0, 3)
    taps += [f"right@{f + 12}-{f + 14}", f"fire@{f + 24}-{f + 26}"] + \
        [f"left@{f + 36 + 12 * j}-{f + 38 + 12 * j}" for j in range(3)] + \
        [f"right@{f + 80}-{f + 82}", f"fire@{f + 92}-{f + 94}"]
    run_checker(ctx, [a for t in taps for a in ("--tap", t)], "play-hard", f + 94 + ctx.c("LEAD") + 900)

    # the pictures in 6502.ts: the chooser, then a choice of each kind in SING
    # and in LISTEN
    pm = ctx.meta["pictures"]
    base = ["fire@40-42", "right@70-72", "right@82-84", "right@94-96", "fire@106-108",
            "down@120-122", "fire@132-134"]
    run_checker(ctx, [a for t in base for a in ("--tap", t)], "pick", 220)
    picks = [("scene", 2, False), ("pattern-rainbow", pm["first_pat"], False),
             ("pattern-maze", pm["first_pat"] + 5, False), ("pattern-flash", pm["first_pat"] + 4, False),
             ("sprite-tile", pm["first_spr"], False), ("sprite-big", pm["first_spr"], True)]
    for (label, item, big), mode in [(p, m) for p in picks for m in (0, 2)]:
        taps, f = list(base), 150
        for _ in range(item):
            taps.append(f"right@{f}-{f + 2}")
            f += 10
        if big:
            for _ in range(3):
                taps.append(f"down@{f}-{f + 2}")
                f += 10
            taps.append(f"right@{f}-{f + 2}")
            f += 10
        taps.append(f"fire@{f}-{f + 2}")     # chosen: back to the options, on PICTURE
        f += 12
        taps.append(f"up@{f}-{f + 2}")
        f += 12
        taps.append(f"fire@{f}-{f + 2}")     # on LEVEL: the menu (mode OPTIONS)
        f += 12
        for _ in range(3 - mode):
            taps.append(f"left@{f}-{f + 2}")
            f += 12
        taps.append(f"fire@{f}-{f + 2}")     # SING or LISTEN
        name = ("sing-" if mode == 0 else "listen-") + label
        run_checker(ctx, [a for t in taps for a in ("--tap", t)], name, f + (150 if mode == 0 else 420))
    # CYCLE in LISTEN past frame 1024, where the picture changes
    taps, f = list(base) + ["right@150-152"], 160
    for t, df in (("fire", 12), ("up", 12), ("fire", 12), ("left", 12)):
        taps.append(f"{t}@{f}-{f + 2}")
        f += df
    taps.append(f"fire@{f}-{f + 2}")
    run_checker(ctx, [a for t in taps for a in ("--tap", t)], "listen-cycle", 1200)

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
    # the left difficulty switch acts when moved: power on at either, PLAY
    # is NORMAL (three lanes); moved to B, EASY (one lane); to A, NORMAL
    for diff, flips, want, label, shot in (
            ("A", [], 0, "at A from power-on", "a"), ("B", [], 0, "at B from power-on", "b"),
            ("A", ["B@20"], 1, "moved to B", "moved-b"),
            ("B", ["A@20", "B@25", "A@30"], 0, "moved to A, B, then A", "moved-aba")):
        taps, f = taps_to(ctx, 0, 1)
        d = run_harness(ctx, [a for t in taps for a in ("--tap", t)] + [a for fl in flips for a in ("--flip", fl)] +
                        ["--diff", diff, "--shot", f"play-difficulty-{shot}@{f + 3 + ctx.c('LEAD') + 200}"],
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
    test_menu(ctx)
    test_options(ctx)
    test_switch(ctx)
    test_controls(ctx)
    test_pictures(ctx)
    test_cycle(ctx)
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
