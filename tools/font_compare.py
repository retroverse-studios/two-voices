#!/usr/bin/env python3
"""font_compare: picture of the two fonts considered for the words (spec A3).

  python3 tools/font_compare.py preview/christmas/font-compare.png

Top: the narrow font the cartridge uses, about 11 letters a line.
Bottom: the fallback the design allowed, 6 wide letters a line (each letter
of the narrow font doubled in width, in its own 8-pixel column). Both are
drawn the way the cartridge draws text: 48 pixels wide, each row two TV
lines tall, at the emulators' 4 x 2 screenshot scale. This is a mock-up made
by the song compiler's own renderer, not a screenshot of a cartridge.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import songc  # noqa: E402
import vcsemu  # noqa: E402

NARROW = ["DASHING", "THROUGH THE", "SNOW, IN A", "ONE HORSE", "OPEN SLEIGH."]
WIDE = ["DASH-", "ING", "THRO-", "UGH", "THE", "SNOW,", "IN A", "ONE", "HORSE", "OPEN", "SLEIGH"]


def wide_line(text):
    rows = [[0] * 48 for _ in range(5)]
    left = (6 - len(text)) * 4
    for i, ch in enumerate(text):
        g = songc.NARROW[ch]
        w = len(g[0])
        scale = 2 if w <= 3 else 1
        x0 = left + i * 8 + (8 - w * scale) // 2
        for r in range(5):
            for x in range(w):
                if g[r][x] == "#":
                    for s in range(scale):
                        rows[r][x0 + x * scale + s] = 1
    return rows


def block(rows, fg, bg):
    out = []
    for r in rows:
        line = [bg] * 56 + [fg if v else bg for v in r] + [bg] * 56
        out += [line, line]
    return out


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "font-compare.png"
    sky, words = 0x80, 0x0E
    gap = [[sky] * 160 for _ in range(4)]
    rows = [[sky] * 160 for _ in range(6)]
    for t in NARROW:
        rows += block(songc.render_line(t, "")[0], words, sky) + gap
    rows += [[0x08] * 160 for _ in range(2)] + gap
    for t in WIDE:
        rows += block(wide_line(t), 0x1E, sky) + gap
    vcsemu.save_rows(rows, path)
    print(path)


if __name__ == "__main__":
    main()
