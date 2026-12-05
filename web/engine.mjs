// Real Pauli coordinates. A positive y gives a negative imaginary part in rho_01.
export const representative = (() => {
  const a = 1346 / 2956,
    b = 1346 / 2384,
    p = b - a;
  return {
    o: Math.asin(Math.sqrt(a / (1 - p))),
    d: 0,
    g: 0,
    p,
    t: 1,
    reverse: false,
  };
})();
export function rotate(r, axis, angle) {
  const norm = Math.hypot(...axis);
  if (!norm) return [...r];
  const [x, y, z] = axis.map((v) => v / norm),
    [a, b, c] = r;
  const dot = x * a + y * b + z * c,
    cos = Math.cos(angle),
    sin = Math.sin(angle);
  return [
    a * cos + (y * c - z * b) * sin + x * dot * (1 - cos),
    b * cos + (z * a - x * c) * sin + y * dot * (1 - cos),
    c * cos + (x * b - y * a) * sin + z * dot * (1 - cos),
  ];
}
export function step(r, { o, d, g, p, t = 1, reverse = false }) {
  const b = rotate(r, [2 * o, 0, d], Math.hypot(2 * o, d) * t);
  const transverse = (1 - g) * Math.sqrt(1 - p);
  return [
    transverse * b[0],
    transverse * b[1],
    (1 - p) * b[2] + (reverse ? -p : p),
  ];
}
export const pop = (r) => (1 + r[2]) / 2;
export function measure(r, eta, outcome) {
  const sign = outcome === 0 ? 1 : -1,
    den = 1 + sign * eta * r[2];
  if (den <= 0) return { p: 0, post: null };
  const s = Math.sqrt(1 - eta * eta);
  return {
    p: den / 2,
    post: [(s * r[0]) / den, (s * r[1]) / den, (r[2] + sign * eta) / den],
  };
}
export function path(config, n = 16, initial = [0, 0, 1], measureEvery = 0) {
  const states = [initial];
  for (let i = 1; i <= n; i++) {
    let r = step(states.at(-1), config);
    if (measureEvery && i % measureEvery === 0) r = [0, 0, r[2]];
    states.push(r);
  }
  return states;
}
export const precision = (r) => (1 + r.reduce((s, x) => s + x * x, 0)) / 2;
export const entropy = (r) =>
  [
    (1 + Math.min(1, Math.hypot(...r))) / 2,
    (1 - Math.min(1, Math.hypot(...r))) / 2,
  ].reduce((s, x) => s - (x ? x * Math.log2(x) : 0), 0);
export function prepare(theta, phi, length = 1) {
  return [
    Math.sin(theta) * Math.cos(phi),
    Math.sin(theta) * Math.sin(phi),
    Math.cos(theta),
  ].map((x) => x * length);
}
export function random(seed) {
  let state = seed >>> 0;
  return () => {
    state = (Math.imul(1664525, state) + 1013904223) >>> 0;
    return state / 4294967296;
  };
}
// Bloch-form Lindblad ODE with dephasing and asymmetric relaxation rates per model time.
export function lindblad(r, { o, d, dephase, down, up }, time) {
  const decay = dephase + (down + up) / 2;
  const f = ([x, y, z]) => [
    -d * y - decay * x,
    d * x - 2 * o * z - decay * y,
    2 * o * y - (down + up) * z + down - up,
  ];
  const add = (a, b, c) => a.map((v, i) => v + c * b[i]);
  const substeps = Math.max(
      1,
      Math.ceil(
        time * (1 + Math.abs(o) * 2 + Math.abs(d) + dephase + down + up) * 20,
      ),
    ),
    dt = time / substeps;
  let v = [...r];
  for (let i = 0; i < substeps; i++) {
    const a = f(v),
      b = f(add(v, a, dt / 2)),
      c = f(add(v, b, dt / 2)),
      e = f(add(v, c, dt));
    v = v.map((x, k) => x + (dt * (a[k] + 2 * b[k] + 2 * c[k] + e[k])) / 6);
  }
  return v;
}
