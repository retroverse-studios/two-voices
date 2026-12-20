#!/usr/bin/env python3
"""carolc: compile carols.txt into TIA music data for the 2600 player.

For each song it searches transposition (semitones), a global detune
(cents) and the bass octave, picking whichever lands the notes closest
to real TIA pitches. The TIA only has 32 dividers per waveform, so this
search is the difference between "Atari-flavoured" and "out of tune".

Usage:
    python3 tools/carolc.py songs/carols.txt -o src/music.inc -r build/tuning.md
"""
import argparse
import bisect
import math
import re
import sys

# NTSC TIA audio clock: colour clock / 114
TIA_CLK = 3579545.0 / 114.0

# AUDC value -> frequency divisor on top of AUDF.
# 4 and 12 are both clean square waves, 6 is a 18/13 pulse (very close to square).
MODE_DIV = {4: 2, 12: 6, 6: 31, 1: 15}

LEAD_MODES = (4, 12)
BASS_MODES = (6, 12)

LEAD_RANGE = (150.0, 1200.0)   # Hz; keeps the tune out of the shrill top end
BASS_RANGE = (50.0, 270.0)     # Hz; below ~50 Hz a TV speaker gives up

DUR = {"w": 16, "h": 8, "q": 4, "e": 2, "s": 1}
NOTE_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
TOKEN = re.compile(r"^(?:(R)|([A-G])([#b]?)(-?\d))([whqes])(\.?)$")
CHORD = re.compile(r"^([A-G])([#b]?)[^:]*(?::(\d+))?$")


def fail(msg):
    sys.exit("carolc: " + msg)


# ---------------------------------------------------------------- parsing

def parse_file(path):
    songs, cur, section = [], None, None
    for lineno, raw in enumerate(open(path, encoding="utf-8"), 1):
        line = raw.rstrip()
        # "#" starts a comment only at the start of a line or after a space,
        # so sharps like F#4 survive.
        line = re.split(r"(?:^|\s)#\s", line + " ", maxsplit=1)[0].rstrip()
        if line.strip().startswith("#"):
            continue
        if not line.strip():
            continue
        s = line.strip()
        key, _, val = s.partition(":")
        key = key.strip().lower()
        if key == "song" and not line.startswith(" "):
            cur = {"title": val.strip(), "melody": "", "chords": "", "line": lineno}
            songs.append(cur)
            section = None
        elif cur is None:
            fail(f"line {lineno}: data before first 'song:'")
        elif s == "end":
            cur, section = None, None
        elif key in ("time", "tempo") and not line.startswith(" "):
            cur[key] = val.strip()
        elif key in ("melody", "chords") and not line.startswith(" "):
            section = key
            cur[section] += " " + val
        elif section:
            cur[section] += " " + s
        else:
            fail(f"line {lineno}: unexpected '{s}'")
    return songs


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
        for tok in bar:
            m = TOKEN.match(tok)
            if not m:
                fail(f"{song['title']}: bad note '{tok}' in bar {i + 1}")
            rest, name, acc, octv, d, dot = m.groups()
            units = DUR[d] * (3 if dot else 2) // 2 if dot else DUR[d]
            if dot and DUR[d] == 1:
                fail(f"{song['title']}: dotted sixteenth not supported")
            midi = None
            if not rest:
                midi = 12 * (int(octv) + 1) + NOTE_PC[name] + {"#": 1, "b": -1, "": 0}[acc]
            notes.append((midi, units))
            total += units
        bar_lens.append(total)
        first, last = i == 0, i == len(bars) - 1
        if total != full and not ((first and total < full) or (last and total < full)):
            fail(f"{song['title']}: bar {i + 1} has {total} sixteenths, expected {full}")
    return notes, bar_lens


def place_bass(pc):
    """Root in F2..E3 (MIDI 41..52)."""
    m = 41 + ((pc - 41) % 12)
    return m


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
                # root then fifth: "oom-pah" walking feel
                first = {16: 8, 12: 8 if upb == 4 else 6}[full]
                out.append((root, first))
                out.append((fifth, length - first))
            else:
                out.append((root, units))
    return out


# ---------------------------------------------------------------- tuning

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


def midi_cents(m):
    f = 440.0 * 2 ** ((m - 69) / 12)
    return 1200 * math.log2(f), f


def optimise(mel, bass):
    lead_t, bass_t = tone_list(LEAD_MODES), tone_list(BASS_MODES)
    lead_k, bass_k = [t[0] for t in lead_t], [t[0] for t in bass_t]
    mel_p = [m for m, _ in mel if m is not None]
    bass_p = [m for m, _ in bass if m is not None]
    best = None
    for t in range(-12, 13):
        if not all(LEAD_RANGE[0] <= midi_cents(m + t)[1] <= LEAD_RANGE[1] for m in mel_p):
            continue
        for b in (-12, 0, 12):
            if not all(BASS_RANGE[0] <= midi_cents(m + t + b)[1] <= BASS_RANGE[1] for m in bass_p):
                continue
            for d in range(-50, 51, 2):
                em = [nearest(lead_t, lead_k, midi_cents(m + t)[0] + d)[0] for m in mel_p]
                eb = [nearest(bass_t, bass_k, midi_cents(m + t + b)[0] + d)[0] for m in bass_p]
                am = sum(abs(e) for e in em) / len(em)
                ab = sum(abs(e) for e in eb) / len(eb)
                cost = 2 * am + ab + 0.6 * max(abs(e) for e in em) + 0.2 * max([abs(e) for e in eb] or [0])
                if best is None or cost < best[0]:
                    best = (cost, t, b, d, am, max(abs(e) for e in em), ab, max(abs(e) for e in eb))
    if best is None:
        fail("no transposition fits the TIA ranges")
    _, t, b, d, am, mm, ab, mb = best

    def assign(seq, shift, tones, keys):
        out = []
        for m, units in seq:
            if m is None:
                out.append((None, units))
            else:
                _, tone = nearest(tones, keys, midi_cents(m + shift)[0] + d)
                out.append(((tone[1], tone[2]), units))
        return out

    return {
        "transpose": t, "bass_octave": b, "detune": d,
        "mel_avg": am, "mel_max": mm, "bass_avg": ab, "bass_max": mb,
        "mel": assign(mel, t, lead_t, lead_k),
        "bass": assign(bass, t + b, bass_t, bass_k),
    }


# ---------------------------------------------------------------- output

KEYS = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]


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


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("songs")
    ap.add_argument("-o", "--out", default="src/music.inc")
    ap.add_argument("-r", "--report", default=None)
    args = ap.parse_args()

    songs = parse_file(args.songs)
    if not 1 <= len(songs) <= 9:
        fail("the player shows one digit, so use 1 to 9 songs")

    compiled, tone_ids = [], {}
    for s in songs:
        mel, bar_lens = parse_melody(s)
        bass = parse_chords(s, bar_lens)
        if sum(u for _, u in mel) != sum(u for _, u in bass):
            fail(f"{s['title']}: melody and bass lengths differ")
        res = optimise(mel, bass)
        fpu = int(s["tempo"]) / 4.0
        res["mel_ev"] = to_events(res["mel"], fpu, s["title"])
        res["bass_ev"] = to_events(res["bass"], fpu, s["title"])
        for ev in (res["mel_ev"], res["bass_ev"]):
            for _, tone in ev:
                if tone is not None and tone not in tone_ids:
                    tone_ids[tone] = None
        res["song"] = s
        compiled.append(res)

    ordered = sorted(tone_ids, key=lambda t: (t[0], t[1]))
    for i, t in enumerate(ordered, 1):
        tone_ids[t] = i
    if len(ordered) > 255:
        fail("too many distinct tones")

    L = []
    w = L.append
    w("; music.inc: generated by tools/carolc.py from " + args.songs)
    w("; Do not edit by hand; edit the song file and rebuild.")
    w("")
    w(f"NUMSONGS = {len(compiled)}")
    w("")
    for tbl, key in (("Ch0Lo", "<Mel"), ("Ch0Hi", ">Mel"), ("Ch1Lo", "<Bass"), ("Ch1Hi", ">Bass")):
        op, kind = key[0], key[1:]
        w(f"{tbl}")
        w("    .byte " + ", ".join(f"{op}Song{i}{kind}" for i in range(len(compiled))))
    w("")
    w("; Tone table: index 0 is a rest. AUDC = waveform, AUDF = divider.")
    w("ToneC")
    for i in range(0, len(ordered) + 1, 16):
        chunk = ([0] + [t[0] for t in ordered])[i:i + 16]
        w("    .byte " + ", ".join(f"{v:2d}" for v in chunk))
    w("ToneF")
    for i in range(0, len(ordered) + 1, 16):
        chunk = ([0] + [t[1] for t in ordered])[i:i + 16]
        w("    .byte " + ", ".join(f"{v:2d}" for v in chunk))
    w("")
    total = 0
    for i, r in enumerate(compiled):
        for kind, ev in (("Mel", r["mel_ev"]), ("Bass", r["bass_ev"])):
            w(f"; {r['song']['title']}: {'melody' if kind == 'Mel' else 'bass'} ({len(ev)} events)")
            w(f"Song{i}{kind}")
            pairs = [f"{fr},{tone_ids[t] if t else 0}" for fr, t in ev] + ["0"]
            total += 2 * len(ev) + 1
            for j in range(0, len(pairs), 8):
                w("    .byte " + ", ".join(pairs[j:j + 8]))
        w("")
    with open(args.out, "w") as fh:
        fh.write("\n".join(L) + "\n")

    rep = ["# TIA tuning report", "",
           "| # | Song | Key | Detune | Melody avg / max error | Bass avg / max error | Length |",
           "|---|------|-----|--------|------------------------|----------------------|--------|"]
    for i, r in enumerate(compiled):
        frames = sum(fr for fr, _ in r["mel_ev"])
        rep.append(f"| {i + 1} | {r['song']['title']} | shifted {r['transpose']:+d} st "
                   f"| {r['detune']:+d} cents | {r['mel_avg']:.0f} / {r['mel_max']:.0f} cents "
                   f"| {r['bass_avg']:.0f} / {r['bass_max']:.0f} cents | {frames / 60:.0f} s |")
    rep += ["", f"Distinct TIA tones: {len(ordered)}. Music data: {total + 2 * (len(ordered) + 1) + 4 * len(compiled)} bytes.", "",
            "Error is measured after the detune, so it is how far each note sits from",
            "the song's own (slightly shifted) tuning: what your ear actually judges.",
            "Under about 25 cents sounds in tune; 25 to 50 sounds sour; above 50 is a wrong note."]
    text = "\n".join(rep) + "\n"
    if args.report:
        with open(args.report, "w") as fh:
            fh.write(text)
    print(text)


if __name__ == "__main__":
    main()
