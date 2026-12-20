"""6502 opcode table shared by the assembler and the emulator.

OPS[(mnemonic, mode)] = (opcode, base_cycles, page_cross_penalty)
Modes: imp acc imm zp zpx zpy abs absx absy ind indx indy rel
"""

OPS = {}


def _add(mn, mode, op, cyc, pen=False):
    OPS[(mn, mode)] = (op, cyc, pen)


# Group 1: ORA AND EOR ADC STA LDA CMP SBC  (aaabbb01)
_G1 = ["ORA", "AND", "EOR", "ADC", "STA", "LDA", "CMP", "SBC"]
_G1_MODES = [("indx", 0, 6), ("zp", 1, 3), ("imm", 2, 2), ("abs", 3, 4),
             ("indy", 4, 5), ("zpx", 5, 4), ("absy", 6, 4), ("absx", 7, 4)]
for a, mn in enumerate(_G1):
    for mode, b, cyc in _G1_MODES:
        if mn == "STA" and mode == "imm":
            continue
        op = (a << 5) | (b << 2) | 1
        if mn == "STA":
            cyc = {"absx": 5, "absy": 5, "indy": 6}.get(mode, cyc)
            _add(mn, mode, op, cyc)
        else:
            _add(mn, mode, op, cyc, mode in ("absx", "absy", "indy"))

# Read-modify-write shifts and inc/dec
for mn, base in (("ASL", 0x00), ("ROL", 0x20), ("LSR", 0x40), ("ROR", 0x60)):
    _add(mn, "acc", base | 0x0A, 2)
    _add(mn, "zp", base | 0x06, 5)
    _add(mn, "zpx", base | 0x16, 6)
    _add(mn, "abs", base | 0x0E, 6)
    _add(mn, "absx", base | 0x1E, 7)
for mn, base in (("DEC", 0xC0), ("INC", 0xE0)):
    _add(mn, "zp", base | 0x06, 5)
    _add(mn, "zpx", base | 0x16, 6)
    _add(mn, "abs", base | 0x0E, 6)
    _add(mn, "absx", base | 0x1E, 7)

# Loads/stores of X and Y, compares
_add("LDX", "imm", 0xA2, 2); _add("LDX", "zp", 0xA6, 3); _add("LDX", "zpy", 0xB6, 4)
_add("LDX", "abs", 0xAE, 4); _add("LDX", "absy", 0xBE, 4, True)
_add("LDY", "imm", 0xA0, 2); _add("LDY", "zp", 0xA4, 3); _add("LDY", "zpx", 0xB4, 4)
_add("LDY", "abs", 0xAC, 4); _add("LDY", "absx", 0xBC, 4, True)
_add("STX", "zp", 0x86, 3); _add("STX", "zpy", 0x96, 4); _add("STX", "abs", 0x8E, 4)
_add("STY", "zp", 0x84, 3); _add("STY", "zpx", 0x94, 4); _add("STY", "abs", 0x8C, 4)
_add("CPX", "imm", 0xE0, 2); _add("CPX", "zp", 0xE4, 3); _add("CPX", "abs", 0xEC, 4)
_add("CPY", "imm", 0xC0, 2); _add("CPY", "zp", 0xC4, 3); _add("CPY", "abs", 0xCC, 4)
_add("BIT", "zp", 0x24, 3); _add("BIT", "abs", 0x2C, 4)

# Jumps and branches
_add("JMP", "abs", 0x4C, 3); _add("JMP", "ind", 0x6C, 5)
_add("JSR", "abs", 0x20, 6)
for mn, op in (("BPL", 0x10), ("BMI", 0x30), ("BVC", 0x50), ("BVS", 0x70),
               ("BCC", 0x90), ("BCS", 0xB0), ("BNE", 0xD0), ("BEQ", 0xF0)):
    _add(mn, "rel", op, 2)

# Implied
for mn, op, cyc in (("BRK", 0x00, 7), ("PHP", 0x08, 3), ("CLC", 0x18, 2), ("PLP", 0x28, 4),
                    ("SEC", 0x38, 2), ("RTI", 0x40, 6), ("PHA", 0x48, 3), ("CLI", 0x58, 2),
                    ("RTS", 0x60, 6), ("PLA", 0x68, 4), ("SEI", 0x78, 2), ("DEY", 0x88, 2),
                    ("TXA", 0x8A, 2), ("TYA", 0x98, 2), ("TXS", 0x9A, 2), ("TAY", 0xA8, 2),
                    ("TAX", 0xAA, 2), ("CLV", 0xB8, 2), ("TSX", 0xBA, 2), ("INY", 0xC8, 2),
                    ("DEX", 0xCA, 2), ("CLD", 0xD8, 2), ("INX", 0xE8, 2), ("NOP", 0xEA, 2),
                    ("SED", 0xF8, 2)):
    _add(mn, "imp", op, cyc)

DECODE = {op: (mn, mode, cyc, pen) for (mn, mode), (op, cyc, pen) in OPS.items()}
assert len(DECODE) == 151, len(DECODE)

MODE_LEN = {"imp": 1, "acc": 1, "imm": 2, "zp": 2, "zpx": 2, "zpy": 2, "abs": 3,
            "absx": 3, "absy": 3, "ind": 3, "indx": 2, "indy": 2, "rel": 2}
