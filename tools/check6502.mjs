#!/usr/bin/env node
// check6502.mjs: run a cartridge in 6502.ts, the emulator inside the studio's
// 2600 checker, with more control than the checker gives: the console
// switches (Select, Reset, the left difficulty switch) and RAM read out every
// frame. The tests use it as a second, independent emulator.
//
//   node tools/check6502.mjs rom.bin --frames 600 --tap fire@100-101
//        --tap select@200 --diff A --flip B@400 --peek 0x9a,0x9b --shot name@300 --out dir
//
// --diff sets the left difficulty switch at power-on; --flip X@f moves it
// to X (A or B) at frame f.
//
// Prints one JSON object: the lines in every frame, the peeked RAM bytes at
// the start of every frame, the cartridge type and the screenshots saved.
// Needs the studio checker's node_modules (6502.ts); set CHECKER_MODULES to
// use another copy.

import { createRequire } from 'node:module';
import { deflateSync } from 'node:zlib';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const modules = process.env.CHECKER_MODULES ??
  path.join(os.homedir(), '.claude/skills/atari-2600/scripts/node_modules');
const require = createRequire(path.join(modules, 'x.js'));
const unwrap = (m) => m.default ?? m;
const Board = unwrap(require('6502.ts/lib/machine/stella/Board'));
const Config = unwrap(require('6502.ts/lib/machine/stella/Config'));
const CartridgeFactory = unwrap(require('6502.ts/lib/machine/stella/cartridge/CartridgeFactory'));
const CartridgeInfo = unwrap(require('6502.ts/lib/machine/stella/cartridge/CartridgeInfo'));

const args = process.argv.slice(2);
const opts = { frames: 300, taps: [], peek: [], shots: [], diff: 'B', flips: [], out: '.' };
const romPath = args.shift();
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === '--frames') opts.frames = Number(args[++i]);
  else if (a === '--diff') opts.diff = args[++i].toUpperCase();
  else if (a === '--out') opts.out = args[++i];
  else if (a === '--flip') {
    const m = /^([AB])@(\d+)$/i.exec(args[++i]);
    if (!m) throw new Error(`bad --flip ${args[i]}`);
    opts.flips.push({ to: m[1].toUpperCase(), at: Number(m[2]) });
  }
  else if (a === '--peek') opts.peek = args[++i].split(',').map((x) => Number(x));
  else if (a === '--tap') {
    const m = /^(\w+)@(\d+)(?:-(\d+))?$/.exec(args[++i]);
    if (!m) throw new Error(`bad --tap ${args[i]}`);
    const at = Number(m[2]);
    opts.taps.push({ button: m[1], at, until: m[3] ? Number(m[3]) : at + 10 });
  } else if (a === '--shot') {
    const m = /^([\w-]+)@(\d+)$/.exec(args[++i]);
    opts.shots.push({ name: m[1], at: Number(m[2]) });
  } else throw new Error(`unknown option ${a}`);
}

function png(pixels, w, h, sx, sy) {
  const W = w * sx;
  const H = h * sy;
  const raw = Buffer.alloc((W * 3 + 1) * H);
  for (let y = 0; y < H; y++) {
    const row = y * (W * 3 + 1);
    raw[row] = 0;
    for (let x = 0; x < W; x++) {
      const p = pixels[Math.floor(y / sy) * w + Math.floor(x / sx)];
      raw[row + 1 + x * 3] = p & 0xff;
      raw[row + 2 + x * 3] = (p >> 8) & 0xff;
      raw[row + 3 + x * 3] = (p >> 16) & 0xff;
    }
  }
  const crcTable = new Int32Array(256).map((_, n) => {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    return c;
  });
  const crc = (buf) => {
    let c = -1;
    for (const b of buf) c = crcTable[(c ^ b) & 0xff] ^ (c >>> 8);
    return (c ^ -1) >>> 0;
  };
  const chunk = (type, data) => {
    const len = Buffer.alloc(4);
    len.writeUInt32BE(data.length);
    const td = Buffer.concat([Buffer.from(type), data]);
    const c = Buffer.alloc(4);
    c.writeUInt32BE(crc(td));
    return Buffer.concat([len, td, c]);
  };
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(W, 0);
  ihdr.writeUInt32BE(H, 4);
  ihdr[8] = 8;
  ihdr[9] = 2;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr),
    chunk('IDAT', deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]);
}

const rom = new Uint8Array(fs.readFileSync(romPath));
const cartridge = await new CartridgeFactory().createCartridge(rom);
const board = new Board(Config.create({ tvMode: 0 }), cartridge);
const video = board.getVideoOutput();
const bus = board.getBus();
const width = video.getWidth();
const height = video.getHeight();

let frames = 0;
let lineNow = 0;
let lineAtLast = 0;
const lines = [];
const ram = [];
const saved = [];
video.setSurfaceFactory(() => {
  const pixels = new Uint32Array(width * height);
  const surface = { getWidth: () => width, getHeight: () => height, getBuffer: () => pixels,
    getByteOrder: () => 0, fill(v) { pixels.fill(v); return surface; } };
  return surface;
});
video.newFrame.addHandler((surface) => {
  lines.push(lineNow - lineAtLast);
  lineAtLast = lineNow;
  ram.push(opts.peek.map((a) => bus.peek(a)));
  frames++;
  for (const s of opts.shots) {
    if (s.at === frames) {
      const file = path.join(opts.out, `${s.name}.png`);
      fs.writeFileSync(file, png(new Uint32Array(surface.getBuffer()), width, height, 4, 2));
      saved.push(file);
    }
  }
});
board.boot();

const joy = board.getJoystick0();
const panel = board.getControlPanel();
const buttons = { left: joy.getLeft(), right: joy.getRight(), up: joy.getUp(), down: joy.getDown(),
  fire: joy.getFire(), select: panel.getSelectSwitch(), reset: panel.getResetButton() };
// The left difficulty switch. In 6502.ts a switch that is on reads as 0 in
// SWCHB bit 6, which is B (amateur); off reads 1, A (pro).
const diff = panel.getDifficultySwitchP0();
diff.toggle(opts.diff === 'B');

let seen = -1;
let crashed = null;
while (frames < opts.frames && lineNow < (opts.frames + 4) * 262 * 4) {
  if (frames !== seen) {
    seen = frames;
    for (const [name, sw] of Object.entries(buttons)) {
      sw.toggle(opts.taps.some((t) => t.button === name && frames >= t.at && frames < t.until));
    }
    for (const f of opts.flips) {
      if (f.at === frames) diff.toggle(f.to === 'B');
    }
  }
  try {
    board.tick(228);
  } catch (e) {
    crashed = String(e.message ?? e);
    break;
  }
  lineNow++;
}
console.log(JSON.stringify({
  type: CartridgeInfo.describeCartridgeType(cartridge.getType()),
  frames, crashed, lines, ram, shots: saved,
}));
