#!/usr/bin/env python3
"""asm2600: a small two-pass 6502 assembler for the dasm subset this project uses.

It exists so the ROM can be built where dasm is not installed, such as the
"Build your own" web page, which runs the build in the browser. The source
stays plain dasm syntax, and every volume's ROM comes out byte for byte the
same with either: names are case-sensitive, as in dasm, unused bytes are
$FF, and the gaps left by align and ds are zeros.

Supported: labels in column 0, NAME = expr, processor, seg, seg.u, org,
ds, .byte / dc.b, .word / dc.w, align, include, all official opcodes
(with dasm's .w / .wx / .wy suffixes to force absolute addressing),
expressions with + - * / & | ^ << >> and unary < > -, [ ] grouping,
$hex, %binary and decimal numbers.

Usage: python3 tools/asm2600.py bank.asm -o bank.bin [-l bank.lst] [-s bank.sym] [-I folder]
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m6502 import OPS, MODE_LEN  # noqa: E402


class AsmError(Exception):
    pass


TOKEN_RE = re.compile(r"\s*(\$[0-9A-Fa-f]+|%[01]+|\d+|[A-Za-z_.][A-Za-z0-9_.]*|<<|>>|[-+*/&|^<>\[\]()])")


class Expr:
    def __init__(self, text, symbols):
        self.toks = []
        pos = 0
        text = text.strip()
        while pos < len(text):
            m = TOKEN_RE.match(text, pos)
            if not m:
                raise AsmError(f"bad expression '{text}'")
            self.toks.append(m.group(1))
            pos = m.end()
            while pos < len(text) and text[pos].isspace():
                pos += 1
        self.i = 0
        self.symbols = symbols
        self.unknown = False

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else None

    def take(self):
        t = self.peek()
        self.i += 1
        return t

    def value(self):
        v = self.binary(0)
        if self.peek() is not None:
            raise AsmError(f"junk in expression: {self.toks}")
        return v

    PREC = [("|",), ("^",), ("&",), ("<<", ">>"), ("+", "-"), ("*", "/")]

    def binary(self, level):
        if level == len(self.PREC):
            return self.unary()
        v = self.binary(level + 1)
        while self.peek() in self.PREC[level]:
            op = self.take()
            r = self.binary(level + 1)
            v = {"|": lambda a, b: a | b, "^": lambda a, b: a ^ b, "&": lambda a, b: a & b,
                 "<<": lambda a, b: a << b, ">>": lambda a, b: a >> b,
                 "+": lambda a, b: a + b, "-": lambda a, b: a - b,
                 "*": lambda a, b: a * b, "/": lambda a, b: a // b if b else 0}[op](v, r)
        return v

    def unary(self):
        t = self.take()
        if t == "<":
            return self.unary() & 0xFF
        if t == ">":
            return (self.unary() >> 8) & 0xFF
        if t == "-":
            return -self.unary()
        if t in ("[", "("):
            v = self.binary(0)
            if self.take() not in ("]", ")"):
                raise AsmError("unbalanced brackets")
            return v
        if t is None:
            raise AsmError("missing operand")
        if t[0] == "$":
            return int(t[1:], 16)
        if t[0] == "%":
            return int(t[1:], 2)
        if t[0].isdigit():
            return int(t)
        key = t                 # names are case-sensitive, as in dasm
        if key in self.symbols:
            return self.symbols[key]
        self.unknown = True
        return 0


def evaluate(text, symbols):
    e = Expr(text, symbols)
    v = e.value()
    return v, e.unknown


def split_args(s):
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch in "[(":
            depth += 1
        elif ch in "])":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return [a.strip() for a in out]


INCLUDE_DIRS = []
CWD = None          # the folder dasm would run in; None means os.getcwd()


def find_include(name, base):
    # As dasm: the current folder first, then each -I folder in order, then
    # (as a last resort) the including file's own folder.
    for d in [CWD or os.getcwd()] + INCLUDE_DIRS + [base]:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    raise AsmError(f"include file not found: {name}")


def read_source(path, seen=None):
    seen = seen or set()
    base = os.path.dirname(path)
    lines = []
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        code = raw.split(";", 1)[0].rstrip()
        m = re.match(r"^\s+include\s+\"([^\"]+)\"", code, re.I)
        if m:
            inc = find_include(m.group(1), base)
            if inc in seen:
                raise AsmError(f"recursive include {inc}")
            lines += read_source(inc, seen | {inc})
        else:
            lines.append((path, n, code))
    return lines


def parse_operand(mn, arg):
    a = arg.strip()
    if not a:
        return ("acc" if (mn, "acc") in OPS else "imp"), None
    if a.upper() == "A" and (mn, "acc") in OPS:
        return "acc", None
    if a.startswith("#"):
        return "imm", a[1:]
    m = re.match(r"^\((.*)\)\s*,\s*[yY]$", a)
    if m:
        return "indy", m.group(1)
    m = re.match(r"^\((.*),\s*[xX]\s*\)$", a)
    if m:
        return "indx", m.group(1)
    m = re.match(r"^\((.*)\)$", a)
    if m and mn == "JMP":
        return "ind", m.group(1)
    m = re.match(r"^(.*),\s*([xXyY])$", a)
    if m:
        return "idx" + m.group(2).lower(), m.group(1)
    return "addr", a


def assemble(path, listing=None):
    src = read_source(path)
    symbols = {}
    sizes = {}
    for pass_no in range(1, 8):
        pc, out, changed, unresolved = 0, {}, False, []
        useg = False
        lst = []
        for idx, (fname, n, code) in enumerate(src):
            where = f"{os.path.basename(fname)}:{n}"
            if not code.strip():
                continue
            try:
                label, rest = None, code
                if code[0] not in " \t":
                    parts = code.split(None, 1)
                    label = parts[0].rstrip(":")
                    rest = parts[1] if len(parts) > 1 else ""
                rest = rest.strip()
                m = re.match(r"^(=|equ\b)\s*(.*)$", rest, re.I)
                if label and m:
                    v, unk = evaluate(m.group(2), symbols)
                    if unk:
                        unresolved.append(where)
                    if symbols.get(label) != v:
                        changed = True
                    symbols[label] = v
                    continue
                if label:
                    if symbols.get(label) != pc:
                        changed = True
                    symbols[label] = pc
                if not rest:
                    continue
                parts = rest.split(None, 1)
                op = parts[0].lower()
                arg = parts[1] if len(parts) > 1 else ""
                start = pc
                emitted = []
                if op == "processor":
                    continue
                elif op in ("seg", "seg.u"):
                    useg = op == "seg.u"
                    continue
                elif op == "org":
                    pc, unk = evaluate(split_args(arg)[0], symbols)
                    continue
                elif op == "align":
                    # dasm fills the gap with zeros, except in an
                    # uninitialised (seg.u) segment
                    a, _ = evaluate(arg, symbols)
                    cnt = (pc + a - 1) // a * a - pc
                    if useg:
                        pc += cnt
                        continue
                    emitted = [0] * cnt
                elif op == "ds":
                    cnt, _ = evaluate(split_args(arg)[0], symbols)
                    if useg:
                        pc += cnt
                        continue
                    emitted = [0] * cnt
                elif op in (".byte", "dc.b", "byte"):
                    for a in split_args(arg):
                        v, unk = evaluate(a, symbols)
                        if unk:
                            unresolved.append(where)
                        if not unk and not -128 <= v <= 255:
                            raise AsmError(f"byte out of range: {a} = {v}")
                        emitted.append(v & 0xFF)
                elif op in (".word", "dc.w", "word"):
                    for a in split_args(arg):
                        v, unk = evaluate(a, symbols)
                        if unk:
                            unresolved.append(where)
                        emitted += [v & 0xFF, (v >> 8) & 0xFF]
                else:
                    mn, _, suffix = op.upper().partition(".")
                    if suffix not in ("", "W", "WX", "WY"):
                        raise AsmError(f"unknown suffix '.{suffix.lower()}'")
                    if not any(k[0] == mn for k in OPS):
                        raise AsmError(f"unknown instruction or directive '{op}'")
                    mode, expr = parse_operand(mn, arg)
                    val, unk = (0, False) if expr is None else evaluate(expr, symbols)
                    if unk:
                        unresolved.append(where)
                    if mode == "addr":
                        if (mn, "rel") in OPS:
                            mode = "rel"
                        else:
                            zp_ok = (mn, "zp") in OPS and not unk and 0 <= val < 256 and not suffix
                            mode = "zp" if zp_ok else "abs"
                    elif mode in ("idxx", "idxy"):
                        r = mode[-1]
                        zp_ok = (mn, "zp" + r) in OPS and not unk and 0 <= val < 256 and not suffix
                        mode = ("zp" + r) if zp_ok else ("abs" + r)
                    if (mn, mode) not in OPS:
                        raise AsmError(f"{mn} does not support mode {mode}")
                    opc = OPS[(mn, mode)][0]
                    ln = MODE_LEN[mode]
                    if sizes.get(idx) != ln:
                        changed = True
                    sizes[idx] = ln
                    if mode == "rel":
                        off = val - (pc + 2)
                        if not unk and not -128 <= off <= 127:
                            raise AsmError(f"branch out of range ({off})")
                        emitted = [opc, off & 0xFF]
                    elif ln == 1:
                        emitted = [opc]
                    elif ln == 2:
                        if not unk and mode != "imm" and not 0 <= val < 256:
                            raise AsmError(f"operand {val:#x} does not fit zero page")
                        if not unk and mode == "imm" and not -128 <= val <= 255:
                            raise AsmError(f"immediate {val} out of range")
                        emitted = [opc, val & 0xFF]
                    else:
                        emitted = [opc, val & 0xFF, (val >> 8) & 0xFF]
                for b in emitted:
                    if pc in out:
                        raise AsmError(f"overlapping code at ${pc:04X}")
                    out[pc] = b
                    pc += 1
                if emitted:
                    lst.append(f"{start:04X}  {' '.join(f'{b:02X}' for b in emitted[:8]):<24} {code.strip()}")
            except AsmError as e:
                sys.exit(f"{where}: {e}")
        if not changed and pass_no > 1:
            break
    if unresolved:
        sys.exit("undefined symbols at: " + ", ".join(sorted(set(unresolved))[:10]))
    if listing:
        with open(listing, "w") as fh:
            fh.write("\n".join(lst) + "\n\nSymbols\n")
            for k in sorted(symbols, key=lambda k: symbols[k]):
                fh.write(f"{symbols[k]:04X}  {k}\n")
    return out, symbols


def assemble_file(source, out, listing=None, symbols_path=None, include=(), cwd=None):
    """Assemble one 4K bank and write it to out, as dasm -f3 would (unused
    bytes are $FF). Called in the same process by tools/build.py, so the
    build also runs where no program can be started (a web page). Errors
    raise SystemExit with the message."""
    global CWD
    INCLUDE_DIRS[:] = list(include)
    CWD = cwd
    try:
        mem, symbols = assemble(source, listing)
    finally:
        INCLUDE_DIRS[:] = []
        CWD = None
    if symbols_path:
        with open(symbols_path, "w") as fh:
            for k in sorted(symbols):
                fh.write(f"{k:<24} {symbols[k] & 0xFFFF:04X}\n")
    rom = bytearray(b"\xff" * 4096)
    for addr, b in mem.items():
        if addr < 0xF000:
            continue
        rom[addr - 0xF000] = b
    with open(out, "wb") as fh:
        fh.write(rom)
    return mem


def main():
    ap = argparse.ArgumentParser(description="Assemble a 4K Atari 2600 ROM")
    ap.add_argument("source")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("-l", "--listing")
    ap.add_argument("-s", "--symbols", help="write NAME ADDR lines, like dasm's -s")
    ap.add_argument("-I", dest="include", action="append", default=[], help="include folder")
    args = ap.parse_args()
    mem = assemble_file(args.source, args.out, args.listing, args.symbols, args.include)
    code_end = max(a for a in mem if a < 0xFFFC)
    used = code_end - 0xF000 + 1
    print(f"{args.out}: 4096 bytes, {used} used, {0xFFFC - code_end - 1} free before vectors")


if __name__ == "__main__":
    main()
