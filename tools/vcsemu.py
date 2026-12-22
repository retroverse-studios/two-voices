#!/usr/bin/env python3
"""vcsemu: a minimal Atari 2600 emulation for testing this cartridge.

Not a general emulator. It runs the 6502 with cycle counts, models WSYNC,
VSYNC/VBLANK, the RIOT timer, inputs and F8/F6/F4 bank switching, and logs
every TIA write with its cycle. From that log it can:
  * check frame timing (lines per frame, visible lines),
  * render a frame to PNG (approximate NTSC palette; players with copies and
    vertical delay, the missiles, the ball, the playfield),
  * synthesise the audio from the AUDC/AUDF/AUDV writes (pure-tone modes).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m6502 import DECODE  # noqa: E402

CYC_PER_LINE = 76
TIA_NAMES = {0x00: "VSYNC", 0x01: "VBLANK", 0x02: "WSYNC", 0x04: "NUSIZ0", 0x05: "NUSIZ1",
             0x06: "COLUP0", 0x07: "COLUP1", 0x08: "COLUPF", 0x09: "COLUBK", 0x0A: "CTRLPF",
             0x0D: "PF0", 0x0E: "PF1", 0x0F: "PF2", 0x10: "RESP0", 0x11: "RESP1",
             0x12: "RESM0", 0x13: "RESM1", 0x14: "RESBL", 0x15: "AUDC0", 0x16: "AUDC1", 0x17: "AUDF0", 0x18: "AUDF1",
             0x19: "AUDV0", 0x1A: "AUDV1", 0x1B: "GRP0", 0x1C: "GRP1", 0x1D: "ENAM0",
             0x1E: "ENAM1", 0x1F: "ENABL",
             0x20: "HMP0", 0x21: "HMP1", 0x22: "HMM0",
             0x23: "HMM1", 0x24: "HMBL", 0x25: "VDELP0", 0x26: "VDELP1",
             0x27: "VDELBL", 0x2A: "HMOVE", 0x2B: "HMCLR"}

# Bank-switching hotspots: address -> bank, by cartridge size
HOTSPOTS = {4096: {}, 8192: {0x1FF8: 0, 0x1FF9: 1},
            16384: {0x1FF6: 0, 0x1FF7: 1, 0x1FF8: 2, 0x1FF9: 3},
            32768: {0x1FF4 + n: n for n in range(8)}}


class VCS:
    def __init__(self, rom, bank=0):
        assert len(rom) in HOTSPOTS, f"cartridge of {len(rom)} bytes not modelled"
        self.rom = rom
        self.hot = HOTSPOTS[len(rom)]
        self.bank = bank            # the console may start in any bank
        self.ram = bytearray(128)
        self.a = self.x = self.y = 0
        self.sp = 0xFD
        self.p = 0x24
        self.cyc = 0
        self.wtime = 0
        self.timer = (0, 0, 1024)   # start cycle, value, interval
        self.vsync_on = False
        self.frames = []            # list of dicts: start cycle, writes
        self.writes = []
        self.frame_start = 0
        self.inputs = lambda frame: (0xFF, 0x80, 0x0B)   # SWCHA, INPT4, SWCHB
        self.pc = self.peek(0xFFFC) | (self.peek(0xFFFD) << 8)

    # ---------------------------------------------------------------- bus
    def peek(self, addr):
        """A cartridge byte, without switching bank (operand fetches)."""
        return self.rom[self.bank * 4096 + (addr & 0xFFF)]

    def read(self, addr):
        addr &= 0x1FFF
        if addr & 0x1000:
            v = self.rom[self.bank * 4096 + (addr & 0xFFF)]
            if addr in self.hot:
                self.bank = self.hot[addr]
            return v
        if not addr & 0x80:
            if addr & 0x0F == 0x0C:
                return self.inputs(len(self.frames))[1]
            return 0
        if not addr & 0x200:
            return self.ram[addr & 0x7F]
        r = addr & 0x287
        if r == 0x280:
            return self.inputs(len(self.frames))[0]
        if r == 0x282:
            return self.inputs(len(self.frames))[2]
        if r in (0x284, 0x286):
            return self.intim()
        return 0

    def read16(self, addr):
        return self.read(addr) | (self.read(addr + 1) << 8)

    def intim(self):
        """RIOT timer, as the 6532 counts it.

        The count drops by one on the first cycle after the write, then once
        per interval. It reads 0 for one interval, then wraps to $FF and
        counts down once per cycle. (Version 1 of this emulation dropped the
        first count one interval late, so it measured 262 lines where real
        hardware and the studio's checker measured 260.)
        """
        start, val, k = self.timer
        t = self.cyc - start            # cycles since the write
        if t < 1:
            return val
        v = val - 1 - (t - 1) // k
        if v >= 0:
            return v
        under = 1 + k * val             # cycle at which it wraps to $FF
        return (0xFF - (t - under)) & 0xFF

    def write(self, addr, v):
        addr &= 0x1FFF
        if addr & 0x1000:
            if addr in self.hot:
                self.bank = self.hot[addr]
            return
        if not addr & 0x80:
            reg = addr & 0x3F
            self.writes.append((self.wtime, reg, v))
            if reg == 0x02:     # WSYNC
                self.halt_to = (self.wtime // CYC_PER_LINE + 1) * CYC_PER_LINE
            elif reg == 0x00:
                on = bool(v & 2)
                if on and not self.vsync_on:
                    line_start = self.wtime // CYC_PER_LINE * CYC_PER_LINE
                    self.frames.append({"start": self.frame_start, "end": line_start,
                                        "writes": self.writes[:-1]})
                    self.frame_start = line_start
                    self.writes = [self.writes[-1]]
                self.vsync_on = on
            return
        if not addr & 0x200:
            self.ram[addr & 0x7F] = v
            return
        r = addr & 0x297
        if r in (0x294, 0x295, 0x296, 0x297):
            self.timer = (self.wtime, v, {0x294: 1, 0x295: 8, 0x296: 64, 0x297: 1024}[r])

    # ---------------------------------------------------------------- cpu
    def setnz(self, v):
        self.p = (self.p & 0x7D) | (v & 0x80) | (0 if v else 0x02)
        return v

    def push(self, v):
        if self.sp & 0x80:     # (a push to $1xx under $180 is a TIA write, not RAM)
            self.low_sp = min(getattr(self, "low_sp", 0xFF), self.sp)   # deepest stack byte written
        self.write(0x100 | self.sp, v)
        self.sp = (self.sp - 1) & 0xFF

    def pull(self):
        self.sp = (self.sp + 1) & 0xFF
        return self.read(0x100 | self.sp)

    def step(self):
        pc = self.pc
        op = self.peek(pc)
        if op not in DECODE:
            raise RuntimeError(f"illegal opcode {op:02X} at {pc:04X} in bank {self.bank}")
        mn, mode, cyc, pen = DECODE[op]
        b1 = self.peek(pc + 1)
        b2 = self.peek(pc + 2)
        ea = None
        extra = 0
        if mode == "imm":
            self.pc = pc + 2
        elif mode in ("imp", "acc"):
            self.pc = pc + 1
        elif mode == "zp":
            ea = b1; self.pc = pc + 2
        elif mode == "zpx":
            ea = (b1 + self.x) & 0xFF; self.pc = pc + 2
        elif mode == "zpy":
            ea = (b1 + self.y) & 0xFF; self.pc = pc + 2
        elif mode == "abs":
            ea = b1 | (b2 << 8); self.pc = pc + 3
        elif mode in ("absx", "absy"):
            base = b1 | (b2 << 8)
            ea = (base + (self.x if mode == "absx" else self.y)) & 0xFFFF
            if pen and (base & 0xFF00) != (ea & 0xFF00):
                extra = 1
            self.pc = pc + 3
        elif mode == "ind":
            ptr = b1 | (b2 << 8)
            ea = self.read(ptr) | (self.read((ptr & 0xFF00) | ((ptr + 1) & 0xFF)) << 8)
            self.pc = pc + 3
        elif mode == "indx":
            z = (b1 + self.x) & 0xFF
            ea = self.read(z) | (self.read((z + 1) & 0xFF) << 8); self.pc = pc + 2
        elif mode == "indy":
            base = self.read(b1) | (self.read((b1 + 1) & 0xFF) << 8)
            ea = (base + self.y) & 0xFFFF
            if pen and (base & 0xFF00) != (ea & 0xFF00):
                extra = 1
            self.pc = pc + 2
        elif mode == "rel":
            self.pc = pc + 2
        self.wtime = self.cyc + cyc + extra - 1
        self.halt_to = None
        # operand fetch for read ops
        val = b1 if mode == "imm" else None
        C = self.p & 1

        if mn in ("LDA", "LDX", "LDY", "ADC", "SBC", "AND", "ORA", "EOR", "CMP", "CPX", "CPY", "BIT"):
            if val is None:
                self.cyc_now = self.cyc + cyc + extra - 1
                saved = self.cyc
                self.cyc = self.cyc_now
                val = self.read(ea)
                self.cyc = saved
        if mn == "LDA": self.a = self.setnz(val)
        elif mn == "LDX": self.x = self.setnz(val)
        elif mn == "LDY": self.y = self.setnz(val)
        elif mn == "STA": self.write(ea, self.a)
        elif mn == "STX": self.write(ea, self.x)
        elif mn == "STY": self.write(ea, self.y)
        elif mn == "AND": self.a = self.setnz(self.a & val)
        elif mn == "ORA": self.a = self.setnz(self.a | val)
        elif mn == "EOR": self.a = self.setnz(self.a ^ val)
        elif mn in ("ADC", "SBC"):
            if self.p & 0x08:
                raise RuntimeError("decimal mode not emulated")
            v = val if mn == "ADC" else val ^ 0xFF
            r = self.a + v + C
            self.p = (self.p & 0xBE) | (1 if r > 0xFF else 0) | \
                (0x40 if (~(self.a ^ v) & (self.a ^ r) & 0x80) else 0)
            self.a = self.setnz(r & 0xFF)
        elif mn in ("CMP", "CPX", "CPY"):
            reg = {"CMP": self.a, "CPX": self.x, "CPY": self.y}[mn]
            r = (reg - val) & 0xFF
            self.p = (self.p & 0xFE) | (1 if reg >= val else 0)
            self.setnz(r)
        elif mn == "BIT":
            self.p = (self.p & 0x3D) | (val & 0xC0) | (0 if self.a & val else 0x02)
        elif mn in ("ASL", "LSR", "ROL", "ROR", "INC", "DEC"):
            v = self.a if mode == "acc" else self.read(ea)
            if mn == "ASL": c, v = v >> 7, (v << 1) & 0xFF
            elif mn == "LSR": c, v = v & 1, v >> 1
            elif mn == "ROL": c, v = v >> 7, ((v << 1) | C) & 0xFF
            elif mn == "ROR": c, v = v & 1, (v >> 1) | (C << 7)
            elif mn == "INC": c, v = C, (v + 1) & 0xFF
            else: c, v = C, (v - 1) & 0xFF
            self.p = (self.p & 0xFE) | c
            self.setnz(v)
            if mode == "acc":
                self.a = v
            else:
                self.write(ea, v)
        elif mode == "rel":
            cond = {"BPL": not self.p & 0x80, "BMI": bool(self.p & 0x80),
                    "BVC": not self.p & 0x40, "BVS": bool(self.p & 0x40),
                    "BCC": not C, "BCS": bool(C),
                    "BNE": not self.p & 0x02, "BEQ": bool(self.p & 0x02)}[mn]
            if cond:
                off = b1 - 256 if b1 & 0x80 else b1
                tgt = (self.pc + off) & 0xFFFF
                extra += 1 + (1 if (tgt & 0xFF00) != (self.pc & 0xFF00) else 0)
                self.pc = tgt
        elif mn == "JMP": self.pc = ea
        elif mn == "JSR":
            ret = (pc + 2) & 0xFFFF
            self.push(ret >> 8); self.push(ret & 0xFF)
            self.pc = ea
        elif mn == "RTS":
            lo = self.pull(); hi = self.pull()
            self.pc = ((hi << 8) | lo) + 1
        elif mn == "PHA": self.push(self.a)
        elif mn == "PLA": self.a = self.setnz(self.pull())
        elif mn == "PHP": self.push(self.p | 0x30)
        elif mn == "PLP": self.p = (self.pull() & 0xEF) | 0x20
        elif mn == "TAX": self.x = self.setnz(self.a)
        elif mn == "TAY": self.y = self.setnz(self.a)
        elif mn == "TXA": self.a = self.setnz(self.x)
        elif mn == "TYA": self.a = self.setnz(self.y)
        elif mn == "TSX": self.x = self.setnz(self.sp)
        elif mn == "TXS": self.sp = self.x
        elif mn == "INX": self.x = self.setnz((self.x + 1) & 0xFF)
        elif mn == "INY": self.y = self.setnz((self.y + 1) & 0xFF)
        elif mn == "DEX": self.x = self.setnz((self.x - 1) & 0xFF)
        elif mn == "DEY": self.y = self.setnz((self.y - 1) & 0xFF)
        elif mn == "CLC": self.p &= 0xFE
        elif mn == "SEC": self.p |= 1
        elif mn == "CLD": self.p &= 0xF7
        elif mn == "SED": self.p |= 0x08
        elif mn == "CLI": self.p &= 0xFB
        elif mn == "SEI": self.p |= 0x04
        elif mn == "CLV": self.p &= 0xBF
        elif mn == "NOP": pass
        else:
            raise RuntimeError(f"{mn} not emulated (at {pc:04X})")
        self.cyc += cyc + extra
        if self.halt_to is not None and self.halt_to > self.cyc:
            self.cyc = self.halt_to
        return pc

    def run_frames(self, n, on_frame=None):
        target = len(self.frames) + n
        while len(self.frames) < target:
            before = len(self.frames)
            self.step()
            if on_frame and len(self.frames) != before:
                on_frame(self, len(self.frames) - 1)


# -------------------------------------------------------------------- analysis

def frame_lines(fr):
    return (fr["end"] - fr["start"]) // CYC_PER_LINE


def visible_range(fr):
    """Lines (relative to frame start) where VBLANK is off."""
    on, start, spans = True, None, []
    for t, reg, v in fr["writes"]:
        if reg == 0x01:
            line = (t - fr["start"]) // CYC_PER_LINE
            if v & 2 and not on:
                spans.append((start, line))
                on = True
            elif not v & 2 and on:
                start = line
                on = False
    return spans


# -------------------------------------------------------------------- render

_HUE = {1: 55, 2: 35, 3: 20, 4: 5, 5: 330, 6: 290, 7: 255, 8: 230, 9: 210,
        10: 190, 11: 165, 12: 125, 13: 90, 14: 70, 15: 40}


def ntsc_rgb(c):
    import colorsys
    hue, lum = c >> 4, (c & 0x0E) / 14.0
    if hue == 0:
        g = int(lum * 236)
        return (g, g, g)
    r, g, b = colorsys.hsv_to_rgb(_HUE[hue] / 360.0, 0.75 - 0.35 * lum, 0.3 + 0.68 * lum)
    return (int(r * 255), int(g * 255), int(b * 255))


COPIES = {0: (0,), 1: (0, 16), 2: (0, 32), 3: (0, 16, 32), 4: (0, 64), 5: (0,),
          6: (0, 32, 64), 7: (0,)}


class TIAState:
    """The parts of the TIA's picture state this cartridge uses (players with
    copies, sizes, vertical delay and reflection; the missiles with their
    players' copies; the ball; the playfield)."""

    def __init__(self):
        self.regs = {k: 0 for k in range(0x40)}
        self.pos = [0, 0, 0, 0, 0]      # player 0, player 1, ball, missile 0, missile 1
        self.new = [0, 0]               # GRP0/GRP1 as last written
        self.old = [0, 0]               # the delayed copies (VDELPx)
        self.bl_new = self.bl_old = 0

    def apply(self, reg, v, cc):
        r = self.regs
        r[reg] = v
        if reg in (0x10, 0x11, 0x12, 0x13, 0x14):
            i = {0x10: 0, 0x11: 1, 0x14: 2, 0x12: 3, 0x13: 4}[reg]
            delay = 5 if i < 2 else 4
            self.pos[i] = delay - 2 if cc < 68 else (cc - 68 + delay) % 160
        elif reg == 0x1B:
            self.new[0] = v
            self.old[1] = self.new[1]
        elif reg == 0x1C:
            self.new[1] = v
            self.old[0] = self.new[0]
            self.bl_old = self.bl_new
        elif reg == 0x1F:
            self.bl_new = v
        elif reg == 0x2A:
            for i, hm in ((0, 0x20), (1, 0x21), (2, 0x24), (3, 0x22), (4, 0x23)):
                m = r[hm] >> 4
                m = m - 16 if m >= 8 else m
                self.pos[i] = (self.pos[i] - m) % 160
        elif reg == 0x2B:
            for hm in (0x20, 0x21, 0x22, 0x23, 0x24):
                r[hm] = 0

    def pixel(self, x):
        """Colour at screen x (0-159) now. Priority: player 0 and missile
        0, player 1 and missile 1, then ball and playfield, then background."""
        r = self.regs
        for i in (0, 1):
            g = self.old[i] if r[0x25 + i] & 1 else self.new[i]
            mode = r[0x04 + i] & 7
            if g:
                size = {5: 2, 7: 4}.get(mode, 1)
                for c in COPIES[mode]:
                    dx = (x - self.pos[i] - c) % 160
                    k = dx // size if r[0x0B + i] & 8 else 7 - dx // size
                    if dx < 8 * size and (g >> k) & 1:
                        return r[0x06 + i]
            if r[0x1D + i] & 2:
                w = 1 << ((r[0x04 + i] >> 4) & 3)
                for c in (COPIES[mode] if mode not in (5, 7) else (0,)):
                    if (x - self.pos[3 + i] - c) % 160 < w:
                        return r[0x06 + i]
        en = self.bl_old if r[0x27] & 1 else self.bl_new
        if en & 2:
            w = 1 << ((r[0x0A] >> 4) & 3)
            if (x - self.pos[2]) % 160 < w:
                return r[0x08]
        px = x % 80 // 4
        if x >= 80 and r[0x0A] & 1:
            px = 19 - px
        if px < 4:
            bit = (r[0x0D] >> (4 + px)) & 1
        elif px < 12:
            bit = (r[0x0E] >> (11 - px)) & 1
        else:
            bit = (r[0x0F] >> (px - 12)) & 1
        return r[0x08] if bit else r[0x09]


def render_rows(frames, index):
    """The visible picture of frames[index] as rows of colour codes (192 or
    so lines of 160). Earlier frames are replayed for the register state."""
    fr = frames[index]
    spans = visible_range(fr)
    if not spans:
        raise RuntimeError("no visible lines in frame")
    v0, v1 = spans[0]
    tia = TIAState()
    for prev in frames[:index]:
        for t, reg, v in prev["writes"]:
            tia.apply(reg, v, (t - prev["start"]) % CYC_PER_LINE * 3 + 3)
    writes = sorted(fr["writes"])
    wi = 0
    rows = []
    for line in range(0, v1):
        lstart = fr["start"] + line * CYC_PER_LINE
        lw = []
        while wi < len(writes) and writes[wi][0] < lstart + CYC_PER_LINE:
            t, reg, v = writes[wi]
            lw.append(((t - lstart) * 3 + 3, reg, v))
            wi += 1
        k = 0
        row = [] if line >= v0 else None
        for cc in range(0, 228):
            while k < len(lw) and lw[k][0] <= cc:
                tia.apply(lw[k][1], lw[k][2], lw[k][0])
                k += 1
            if row is not None and cc >= 68:
                row.append(tia.pixel(cc - 68))
        while k < len(lw):
            tia.apply(lw[k][1], lw[k][2], lw[k][0])
            k += 1
        if row is not None:
            rows.append(row)
    return rows, tia


def save_rows(rows, path, scale=(4, 2)):
    import numpy as np
    from PIL import Image
    img = np.array([[ntsc_rgb(c) for c in row] for row in rows], np.uint8)
    im = Image.fromarray(img).resize((160 * scale[0], len(rows) * scale[1]), Image.NEAREST)
    im.save(path)


def render(frames, index, path, scale=(4, 2)):
    """Render frames[index] to a PNG; returns the rows of colour codes."""
    rows, _ = render_rows(frames, index)
    save_rows(rows, path, scale)
    return rows


# -------------------------------------------------------------------- audio

TIA_RATE = 3579545.0 / 114.0
SAMPLE_CYC = 114 // 3        # CPU cycles per audio clock (38)


def channel_wave(audc, audf, n):
    """Return 0/1 waveform value for global audio-clock indices n."""
    import numpy as np
    d = audf + 1
    if audc in (0, 11):
        return np.ones_like(n)
    if audc in (4, 5):
        return ((n // d) % 2 == 0).astype(np.int32)
    if audc in (12, 13):
        return ((n // (3 * d)) % 2 == 0).astype(np.int32)
    if audc in (6, 10):
        return (((n // d) % 31) < 18).astype(np.int32)
    raise ValueError(f"AUDC {audc} not modelled")


def synth(frames, path_wav):
    """Synthesise audio from frame write logs. Register state is sampled per frame."""
    import numpy as np
    import wave
    state = {r: 0 for r in (0x15, 0x16, 0x17, 0x18, 0x19, 0x1A)}
    out = []
    for fr in frames:
        for _, reg, v in fr["writes"]:
            if reg in state:
                state[reg] = v
        a = fr["start"] // SAMPLE_CYC
        b = fr["end"] // SAMPLE_CYC
        n = np.arange(a, b, dtype=np.int64)
        mix = np.zeros(len(n))
        for ch in (0, 1):
            vol = state[0x19 + ch] & 0x0F
            if vol:
                mix += vol * channel_wave(state[0x15 + ch] & 0x0F, state[0x17 + ch] & 0x1F, n)
        out.append(mix)
    sig = np.concatenate(out) / 30.0
    # DC blocker, as a TV's audio stage would
    y = np.empty_like(sig)
    prev_x = prev_y = 0.0
    r = 0.999
    from scipy.signal import lfilter
    y = lfilter([1, -1], [1, -r], sig)
    pcm = np.clip(y * 0.9 * 32767, -32767, 32767).astype("<i2")
    with wave.open(path_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(int(round(TIA_RATE)))
        w.writeframes(pcm.tobytes())
    return len(pcm) / TIA_RATE
