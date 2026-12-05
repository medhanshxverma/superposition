const violet = "var(--violet)",
  gold = "var(--gold)",
  grid = "var(--line)";
const poly = (pts, color, width = 1, dash = "") =>
  '<polyline fill="none" stroke="' +
  color +
  '" stroke-width="' +
  width +
  '" stroke-dasharray="' +
  dash +
  '" points="' +
  pts.map((p) => p.map((x) => x.toFixed(2)).join(",")).join(" ") +
  '"/>';
const line = (a, b, col = grid, w = 1) => poly([a, b], col, w);
const text = (x, y, s) => '<text x="' + x + '" y="' + y + '">' + s + "</text>";
export function sphere(states, view = 0.48) {
  const r = 135,
    cx = 210,
    cy = 175,
    tilt = 0.3,
    cs = Math.cos(view),
    sn = Math.sin(view);
  function xy([x, y, z]) {
    const u = cs * x - sn * y,
      v = sn * x + cs * y;
    return [cx + r * u, cy - r * (z * Math.cos(tilt) + v * Math.sin(tilt))];
  }
  const circle = (fn, n = 100) =>
    Array.from({ length: n + 1 }, (_, i) => xy(fn((2 * Math.PI * i) / n)));
  let s =
    '<svg role="img" aria-label="Bloch sphere with numerical state trajectory" viewBox="0 0 420 350">';
  for (const z of [-0.75, -0.5, 0, 0.5, 0.75])
    s += poly(
      circle((a) => [
        Math.sqrt(1 - z * z) * Math.cos(a),
        Math.sqrt(1 - z * z) * Math.sin(a),
        z,
      ]),
      grid,
      z === 0 ? 1.7 : 0.7,
    );
  for (let phi = 0; phi < Math.PI; phi += Math.PI / 6)
    s += poly(
      circle((a) => [
        Math.cos(phi) * Math.sin(a),
        Math.sin(phi) * Math.sin(a),
        Math.cos(a),
      ]),
      grid,
      0.7,
    );
  s +=
    '<circle cx="210" cy="175" r="135" fill="none" stroke="' +
    violet +
    '" stroke-opacity=".6"/>';
  for (const axis of [
    [1, 0, 0],
    [0, 1, 0],
    [0, 0, 1],
  ]) {
    const end = xy(axis.map((x) => 1.12 * x));
    s +=
      line(xy(axis.map((x) => -x)), end, grid) +
      text(end[0] + 3, end[1], axis[2] ? "|0〉" : axis[0] ? "x" : "y");
  }
  s += text(cx + 8, cy + r + 18, "|1〉");
  s += poly(states.map(xy), violet, 2, "4 3");
  for (const state of states.slice(0, -1)) {
    const [x, y] = xy(state);
    s +=
      '<circle cx="' + x + '" cy="' + y + '" r="2.5" fill="' + violet + '"/>';
  }
  const end = xy(states.at(-1));
  s +=
    line([cx, cy], end, gold, 3) +
    '<circle cx="' +
    end[0] +
    '" cy="' +
    end[1] +
    '" r="5" fill="' +
    gold +
    '"/>';
  return s + "</svg>";
}
export function plot(
  series,
  xlabel = "Evolution step",
  ylabel = "P(Bull)",
  range = [0, 1],
) {
  const w = 600,
    h = 226,
    left = 56,
    top = 26,
    bottom = 184,
    right = 574;
  const flat = series.flatMap((s) => s.values),
    lo = range ? range[0] : Math.min(...flat),
    hi = range ? range[1] : Math.max(...flat);
  let s =
    '<svg role="img" aria-label="' +
    ylabel +
    " by " +
    xlabel +
    '" viewBox="0 0 ' +
    w +
    " " +
    h +
    '">' +
    text(left, 15, ylabel);
  for (let k = 0; k <= 4; k++) {
    const y = top + ((bottom - top) * k) / 4;
    s +=
      line([left, y], [right, y]) +
      text(1, y + 4, (hi + ((lo - hi) * k) / 4).toFixed(2));
  }
  const colors = [violet, gold, "var(--teal)", "var(--text)"];
  let length = 0;
  series.forEach((set, i) => {
    length = Math.max(length, set.values.length);
    s += poly(
      set.values.map((v, k) => [
        left + ((right - left) * k) / Math.max(1, set.values.length - 1),
        bottom - ((bottom - top) * (v - lo)) / (hi - lo || 1),
      ]),
      colors[i % 4],
      2.3,
      ["", "6 3", "2 3", "9 4"][i % 4],
    );
  });
  return (
    s +
    text(left, bottom + 17, "0") +
    text(right - 20, bottom + 17, String(length - 1)) +
    text(215, 218, xlabel) +
    '</svg><p class="mono">' +
    series
      .map(
        (v, i) =>
          ["Solid", "Dashed", "Dotted", "Long dash"][i % 4] + " · " + v.name,
      )
      .join("　") +
    "</p>"
  );
}
export function table(cols, rows) {
  return (
    '<div class="sheet"><table><thead><tr>' +
    cols.map((k) => '<th scope="col">' + k + "</th>").join("") +
    "</tr></thead><tbody>" +
    rows
      .map(
        (row) =>
          "<tr>" + row.map((x) => "<td>" + x + "</td>").join("") + "</tr>",
      )
      .join("") +
    "</tbody></table></div>"
  );
}
