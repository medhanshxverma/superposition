import assert from "node:assert/strict";
import fs from "node:fs";
import { step, measure, path, representative, pop } from "../web/engine.mjs";
const data = JSON.parse(fs.readFileSync("evidence/audit.json"));
let max = 0;
for (const f of data.fixtures) {
  const [o, d, g, p, t] = f.params;
  step(f.start, { o, d, g, p, t }).forEach(
    (x, i) => (max = Math.max(max, Math.abs(x - f.out[i]))),
  );
}
for (const [g, vals] of Object.entries(data.split))
  path({ ...representative, g: +g }, 12).forEach((r, i) =>
    assert.ok(Math.abs(pop(r) - vals[i]) < 1e-12),
  );
assert.ok(max < 1e-12);
assert.equal(measure([0, 0, -1], 1, 0).post, null);
console.log(
  JSON.stringify({
    runtime: process.version,
    fixtures: data.fixtures.length,
    max_bloch_difference: max,
    split_steps: 39,
  }),
);
const { rotate } = await import("../web/engine.mjs");
for (const f of JSON.parse(fs.readFileSync("evidence/diagnostics.json"))
  .gateFixtures) {
  const gs = {
    h: [[1, 0, 1], Math.PI],
    x: [[1, 0, 0], Math.PI],
    y: [[0, 1, 0], Math.PI],
    z: [[0, 0, 1], Math.PI],
    s: [[0, 0, 1], Math.PI / 2],
    rx: [[1, 0, 0], f.angle],
    ry: [[0, 1, 0], f.angle],
    rz: [[0, 0, 1], f.angle],
  };
  rotate(f.input, ...gs[f.gate]).forEach((x, i) =>
    assert.ok(Math.abs(x - f.expected[i]) < 1e-12),
  );
}
const { lindblad } = await import("../web/engine.mjs");
const z = lindblad(
  [0, 0, -1],
  { o: 0, d: 0, dephase: 0, down: 0.2, up: 0.1 },
  2,
)[2];
assert.ok(Math.abs(z - (1 / 3 - (4 / 3) * Math.exp(-0.6))) < 1e-9);
