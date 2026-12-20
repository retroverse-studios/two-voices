// The Two Voices player: 6502.ts's embeddable emulator, Stellerator (MIT,
// Christian Speckner and contributors), with the console's switches as page
// buttons. Taken from Long Haul's site/player-src (itself from Wake Diver's
// and Deep Six's). Built into ../player/player.js by `npm run build`.
//
//   TwoVoicesPlayer.mount({ canvas, rom: 'two-voices-christmas.bin',
//                           worker: 'player/worker.js', keys: element, onState: fn })
//   -> { start(), load(rom), reset(down), select(down), lanes(three),
//        sound(on), resize(), stop() }
//
// The cartridge type is left for Stellerator to detect (F4, 32K, for both
// volumes now). load() swaps the cartridge for another volume.
import * as stelleratorModule from '6502.ts/lib/web/embedded/stellerator/Stellerator';

// The module is CommonJS and bundlers wrap its export in different ways.
function unwrap(m) {
  let v = m;
  while (v && typeof v !== 'function' && 'Stellerator' in v) v = v.Stellerator;
  while (v && typeof v !== 'function' && 'default' in v) v = v.default;
  return v;
}
const Stellerator = unwrap(stelleratorModule);

const VOLUME = 0.5;     // Stellerator's own default

function mount({ canvas, rom, worker, keys, onState }) {
  const s = new Stellerator(canvas, worker, {
    keyboardTarget: keys || document,
    fullscreenViaKeyboard: false,
    pauseViaKeyboard: false,
    resetViaKeyboard: false,
    enableGamepad: true,
    enableTouch: true,
    pauseViaTouch: false,
    fullscreenViaTouch: false,
    tvEmulation: 'composite',
    scalingMode: 'qis',
    phosphorLevel: 0.4,
    scanlineLevel: 0.15,
    volume: VOLUME,
  });
  const panel = () => s.getControlPanel();
  const say = (state) => onState && onState(state);
  let bytes = null;
  let running = false;
  return {
    async start() {
      say('loading');
      if (!bytes) {
        const r = await fetch(rom, { cache: 'no-cache' });
        if (!r.ok) throw new Error(`Could not load ${rom}: ${r.status}`);
        bytes = new Uint8Array(await r.arrayBuffer());
      }
      const state = await s.run(bytes, 'ntsc');
      if (state === 'error') throw s.lastError() || new Error('The emulator could not start the game.');
      running = true;
      say('running');
      s.resize();
    },
    // Another volume: stop, forget the old bytes, and start the new ROM.
    async load(next) {
      rom = next;
      bytes = null;
      if (running) { await s.stop(); running = false; await this.start(); }
    },
    // The console's switches. RESET and SELECT are buttons: held while down.
    reset(down) { panel().reset().toggle(down); },
    select(down) { panel().select().toggle(down); },
    // The left difficulty switch: A gives PLAY three lanes, B one. The
    // emulator's switch reads true for B.
    lanes(three) { panel().difficultyPlayer1().toggle(!three); },
    // Sound off sets the volume to nothing; the game plays on as before.
    sound(on) { s.setVolume(on ? VOLUME : 0); },
    resize() { s.resize(); },
    async stop() { await s.stop(); running = false; say('stopped'); },
  };
}

window.TwoVoicesPlayer = { mount };
