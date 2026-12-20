#!/usr/bin/env python3
"""Test the cartridge in vcsemu and render previews.

  python3 tools/test_rom.py build/carols.bin --out build

Checks: 262 lines every frame, 192 visible lines, playfield/colour writes in
HBLANK, songs play in order and loop, controls work. Writes a screenshot,
a WAV of the whole cartridge and one WAV per carol.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vcsemu  # noqa: E402

SONG = 0x00          # RAM offsets (see carols.asm Variables)
PTRLO = 0x01


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        check.failed = True


check.failed = False


CHECKER = os.path.expanduser("~/.claude/skills/atari-2600/scripts/check.mjs")


def riot_timer_check():
    """The 6532 timer drops its first count on the cycle after the write.

    Version 1's emulation dropped it one interval late, so it measured 262
    lines a frame where the hardware (and the studio's checker) gave 260.
    """
    v = vcsemu.VCS(bytes(4096))
    v.timer = (1000, 10, 64)
    reads = {}
    for t in (1, 64, 65, 1 + 64 * 9, 64 * 10, 1 + 64 * 10, 2 + 64 * 10):
        v.cyc = 1000 + t
        reads[t] = v.intim()
    want = {1: 9, 64: 9, 65: 8, 1 + 64 * 9: 0, 64 * 10: 0, 1 + 64 * 10: 0xFF, 2 + 64 * 10: 0xFE}
    check(reads == want, f"RIOT timer counts as the hardware does ({reads})")


def independent_check(rom_path, args, label):
    """Run the studio's 2600 checker (6502.ts, independent of vcsemu)."""
    if not (shutil.which("node") and os.path.exists(CHECKER)):
        print(f"SKIP {label}: node or the studio checker is not installed")
        return None
    with tempfile.TemporaryDirectory() as tmp:
        rom = os.path.join(tmp, "rom.bin")
        shutil.copy(rom_path, rom)
        out = subprocess.run(["node", CHECKER, rom] + args, capture_output=True, text=True).stdout
    m = re.search(r"TIMING OK: every frame was exactly 262 lines", out)
    seen = re.search(r"TIMING.*", out)
    check(bool(m), f"{label}: independent checker, {seen.group(0) if seen else out.strip()[:200]}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--out", default="build")
    ap.add_argument("--titles", nargs="*", default=[])
    args = ap.parse_args()
    rom = open(args.rom, "rb").read()

    riot_timer_check()
    independent_check(args.rom, ["--frames", "1200", "--tap", "right@300", "--tap", "left@600",
                                 "--tap", "fire@800", "--reset", "1000"], "all screens and controls")

    # ---------------------------------------------------- run A: full playthrough
    vcs = vcsemu.VCS(rom)
    songs, bad_lines, bad_vis, late = [], [], [], []

    def on_frame(v, i):
        fr = v.frames[i]
        songs.append(v.ram[SONG])
        if i < 2:
            return
        n = vcsemu.frame_lines(fr)
        if n != 262:
            bad_lines.append((i, n))
        spans = vcsemu.visible_range(fr)
        if len(spans) != 1 or spans[0][1] - spans[0][0] != 192:
            bad_vis.append((i, spans))
        else:
            v0, v1 = spans[0]
            for t, reg, val in fr["writes"]:
                line = (t - fr["start"]) // 76
                if v0 <= line < v1 and reg in (0x08, 0x0D, 0x0E, 0x0F):
                    cyc = (t - fr["start"]) % 76
                    if cyc * 3 + 3 > 68:
                        late.append((i, line - v0, vcsemu.TIA_NAMES[reg], cyc))

    # play until the cartridge comes back round to carol 1
    while True:
        vcs.run_frames(60, on_frame)
        seen = [s for k, s in enumerate(songs) if k == 0 or songs[k - 1] != s]
        if len(seen) > 1 and seen[-1] == 0 and max(seen) > 0:
            break
        if len(songs) > 60 * 60 * 15:
            break
    order = [s for k, s in enumerate(songs) if k == 0 or songs[k - 1] != s]
    nsongs = max(order) + 1
    check(not bad_lines, f"every frame is 262 lines ({len(songs)} frames, bad: {bad_lines[:3]})")
    check(not bad_vis, f"every frame has 192 visible lines (bad: {bad_vis[:2]})")
    check(not late, f"playfield and colour writes land in HBLANK (late: {late[:3]})")
    check(order == list(range(nsongs)) + [0], f"carols play in order and loop: {order}")

    # screenshot: mid-way through carol 1, on a frame where the melody is sounding
    os.makedirs(args.out, exist_ok=True)
    shot = None
    for i in range(600, 900):
        if songs[i] == 0:
            regs = [w for w in vcs.frames[i]["writes"] if w[1] == 0x19]
            if regs and regs[-1][2] >= 10:
                shot = i
                break
    pos = vcsemu.render(vcs.frames, shot or 700, os.path.join(args.out, "screenshot.png"))
    check(all(p == 72 for p in pos), f"star and digit centred at x=72 (got {pos})")

    # audio: whole cartridge, plus each carol
    total = vcsemu.synth(vcs.frames[1:], os.path.join(args.out, "all-carols.wav"))
    print(f"     audio: {total:.0f} s for the full cycle")
    for s in range(nsongs):
        idx = [i for i, v in enumerate(songs) if v == s and i > 0]
        if s == 0:
            idx = [i for i in idx if i < songs.index(1)]
        name = f"carol-{s + 1}.wav"
        vcsemu.synth([vcs.frames[i] for i in idx], os.path.join(args.out, name))

    # ---------------------------------------------------- run B: controls
    script = {}
    def press(frames, swcha=0xFF, inpt4=0x80, swchb=0x0B):
        for f in frames:
            script[f] = (swcha, inpt4, swchb)
    press(range(100, 104), swcha=0x7F)        # right
    press(range(200, 204), swcha=0xBF)        # left
    press(range(300, 304), swcha=0xBF)        # left again, wraps to last
    press(range(400, 404), swchb=0x09)        # select
    press(range(500, 504), swcha=0x7F)        # right
    press(range(600, 604), swchb=0x0A)        # reset
    press(range(700, 704), swcha=0x7F)        # right
    press(range(900, 904), inpt4=0x00)        # fire: restart current carol
    vcs = vcsemu.VCS(rom)
    vcs.inputs = lambda f: script.get(f, (0xFF, 0x80, 0x0B))
    log = {}
    ptr = {}

    def on_frame_b(v, i):
        log[i] = v.ram[SONG]
        ptr[i] = v.ram[PTRLO] | (v.ram[PTRLO + 2] << 8)
    vcs.run_frames(1000, on_frame_b)
    check(log[150] == 1, f"right moves to carol 2 (song={log[150] + 1})")
    check(log[250] == 0, f"left moves back to carol 1 (song={log[250] + 1})")
    check(log[350] == nsongs - 1, f"left from carol 1 wraps to carol {nsongs} (song={log[350] + 1})")
    check(log[450] == 0, f"select wraps to carol 1 (song={log[450] + 1})")
    check(log[650] == 0, f"reset returns to carol 1 (song={log[650] + 1})")
    check(log[750] == 1 and ptr[905] < ptr[895], f"fire restarts carol 2 (ptr {ptr[895]:04X} -> {ptr[905]:04X})")
    sys.exit(1 if check.failed else 0)


if __name__ == "__main__":
    main()
