// Build your own: the build, in a worker so the page keeps moving.
// Python compiled to WebAssembly (Pyodide, MPL 2.0) runs tools/mix.py on the
// same song, scene and sprite files as the volumes; kit.zip holds them
// (made by `make mix`, which runs tools/mix.py --kit).
//
//   post {id, kind: "warm"}                         -> {id, ok}
//   post {id, kind: "build", job: {name, picks, pictures}}
//                                                   -> {id, ok, rom, report} or {id, ok: false, error}
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.29.3/full/";
importScripts(PYODIDE + "pyodide.js");

const ready = (async () => {
  const py = await loadPyodide({ indexURL: PYODIDE, stdout: () => {} });   // the build report comes back as text
  const r = await fetch("kit.zip", { cache: "no-cache" });
  if (!r.ok) throw new Error("could not load the song files (" + r.status + ")");
  py.unpackArchive(await r.arrayBuffer(), "zip", { extractDir: "/tv" });
  py.runPython("import sys\nsys.path.insert(0, '/tv/tools')\nimport mix");
  return py;
})();

const BUILD = `
import json
def _build(job):
    job = json.loads(job)
    try:
        rom, report = mix.build_mix(job["name"], [tuple(p) for p in job["picks"]],
                                    job["pictures"], use_dasm=False)
        return rom, report, ""
    except mix.MixError as e:
        return b"", "", str(e)
_build
`;

self.onmessage = async (e) => {
  const { id, kind, job } = e.data;
  let py;
  try {
    py = await ready;
  } catch (err) {
    self.postMessage({ id, ok: false, error: "Python did not load: " + (err.message || err) });
    return;
  }
  if (kind === "warm") { self.postMessage({ id, ok: true }); return; }
  try {
    const run = py.runPython(BUILD);
    const res = run(JSON.stringify(job));
    const [rom, report, error] = res.toJs();
    res.destroy();
    run.destroy();
    if (error) { self.postMessage({ id, ok: false, error }); return; }
    const bytes = rom instanceof Uint8Array ? rom : new Uint8Array(rom);
    self.postMessage({ id, ok: true, rom: bytes.buffer, report }, [bytes.buffer]);
  } catch (err) {
    self.postMessage({ id, ok: false, error: "the build stopped: " + String(err.message || err).split("\n").slice(-2).join(" ") });
  }
};
