import {
  navigation,
  budgetView,
  wordView,
  factorView,
  ethView,
} from "./equivalence.mjs";
import {
  pathsView,
  diagnosticView,
  profileView,
  freshView,
} from "./reproducibility.mjs";
import { validationView } from "./refinement.mjs";
import {
  representative as ref,
  path,
  step,
  rotate,
  pop,
  prepare,
  precision,
  entropy,
  measure,
  random,
  lindblad,
} from "./engine.mjs";
import { sphere, plot, table } from "./plots.mjs";
const $ = (id) => document.getElementById(id),
  fmt = (v, n = 4) => Number(v).toFixed(n),
  pct = (v) => fmt(100 * v, 2) + "%",
  vec = (r) => r.map((x) => fmt(x, 3)).join(", ");
const cache = new Map();
async function data(file) {
  if (!cache.has(file)) {
    const res = await fetch(file);
    if (!res.ok) throw Error("Evidence unavailable: " + file);
    cache.set(
      file,
      file.endsWith(".json") ? await res.json() : await res.text(),
    );
  }
  return cache.get(file);
}
const safe = (s) =>
  String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const slider = (key, label, min, max, inc, val) => ({
  key,
  label,
  min,
  max,
  inc,
  val,
});
const options = (key, label, values, val = values[0]) => ({
  key,
  label,
  values,
  val,
});
const n = slider("n", "Evolution steps", 0, 40, 1, 2),
  g = slider("g", "Dephasing γ", 0, 1, 0.01, 0),
  o = slider("o", "Coupling Ω", 0, 3.2, 0.000001, ref.o),
  d = slider("d", "Detuning Δ", -2, 2, 0.01, 0),
  p = slider("p", "Damping p", 0, 1, 0.000001, ref.p),
  t = slider("t", "Step Δt", 0, 3, 0.05, 1),
  angle = slider("theta", "Polar angle", 0, 3.14159, 0.01, 0),
  phi = slider("phi", "Relative phase", -3.14159, 3.14159, 0.01, 0),
  length = slider("r", "Bloch length", 0, 1, 0.01, 1),
  eta = slider("eta", "Strength η", 0, 1, 0.01, 0.65),
  seed = slider("seed", "Random seed", 1, 9999, 1, 731),
  shots = slider("shots", "Shots / basis", 1, 1000, 1, 128);
const group = (s) => '<div class="plot">' + s + "</div>";
const density = (r) =>
  "[[" +
  fmt(pop(r)) +
  ", " +
  fmt(r[0] / 2) +
  " " +
  (r[1] > 0 ? "−" : "+") +
  " " +
  fmt(Math.abs(r[1] / 2)) +
  "i], [" +
  fmt(r[0] / 2) +
  " " +
  (r[1] < 0 ? "−" : "+") +
  " " +
  fmt(Math.abs(r[1] / 2)) +
  "i, " +
  fmt(1 - pop(r)) +
  "]]";
const stats = (r) =>
  table(
    ["Observable", "Value"],
    [
      ["P(Bull)", pct(pop(r))],
      ["Bloch vector", vec(r)],
      ["Density matrix ρ", density(r)],
      ["Purity · Tr(ρ²)", fmt(precision(r))],
      ["Entropy · bits", fmt(entropy(r))],
      [
        "Eigenvalues",
        vec([(1 + Math.hypot(...r)) / 2, (1 - Math.hypot(...r)) / 2]),
      ],
    ],
  );
const classPath = (k) => path({ ...ref, g: 1 }, k);
const common = { ...ref };
const config = (v) => ({ ...common, ...v, reverse: v.reverse === "Reverse" });
const savedKey = "superposition-notebook-v1";
function records() {
  try {
    return JSON.parse(localStorage.getItem(savedKey) || "[]");
  } catch {
    return [];
  }
}
function download(name, contents, mime = "text/plain") {
  const a = document.createElement("a"),
    u = URL.createObjectURL(new Blob([contents], { type: mime }));
  a.href = u;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(u), 2000);
}
let cleanup = () => {};
export function closeLab() {
  cleanup();
  cleanup = () => {};
}
function mount(id, defs, render) {
  const control = $("controls"),
    display = $("display");
  let values = {},
    latest = "",
    timer = null;
  const params = new URLSearchParams(location.hash.split("?")[1] || "");
  for (const def of defs) {
    const label = document.createElement("label"),
      title = document.createElement("span");
    title.textContent = def.label;
    label.append(title);
    const input = document.createElement(def.values ? "select" : "input");
    input.id = "control-" + def.key;
    if (def.values) {
      for (const value of def.values) input.add(new Option(value, value));
      input.value = def.values.includes(params.get(def.key))
        ? params.get(def.key)
        : def.val;
      values[def.key] = input.value;
    } else if (def.text) {
      input.type = "text";
      input.maxLength = 160;
      input.value = (params.get(def.key) ?? def.val).slice(0, 160);
      values[def.key] = input.value;
    } else {
      input.type = "range";
      input.min = def.min;
      input.max = def.max;
      input.step = def.inc;
      const raw = params.has(def.key) ? Number(params.get(def.key)) : def.val;
      input.value = Number.isFinite(raw) ? raw : def.val;
      values[def.key] = params.has(def.key) ? +input.value : def.val;
    }
    label.append(input);
    const out = document.createElement("output");
    if (input.type === "range") {
      out.value = fmt(+input.value, def.inc === 1 ? 0 : 3);
      label.append(out);
    }
    input.oninput = () => {
      values[def.key] = input.type === "range" ? +input.value : input.value;
      out.value = fmt(+input.value, def.inc === 1 ? 0 : 3);
      draw();
    };
    control.append(label);
  }
  function action(name, fn) {
    const b = document.createElement("button");
    b.textContent = name;
    b.onclick = fn;
    control.append(b);
    return b;
  }
  function update(key, value) {
    const el = $("control-" + key);
    el.value = value;
    el.dispatchEvent(new Event("input"));
  }
  if (["physics", "split", "phase", "noise"].includes(id)) {
    const play = action("Play", () => {
      if (timer) {
        stop();
        return;
      }
      play.textContent = "Pause";
      timer = setInterval(() => update("n", (values.n + 1) % 41), 600);
    });
    function stop() {
      clearInterval(timer);
      timer = null;
      play.textContent = "Play";
    }
    action("Single step", () => update("n", Math.min(40, values.n + 1)));
    action("Reset", () => {
      stop();
      update("n", 0);
    });
    const onHide = () => {
      if (document.hidden) stop();
    };
    document.addEventListener("visibilitychange", onHide);
    cleanup = () => {
      stop();
      document.removeEventListener("visibilitychange", onHide);
    };
  }
  if (id === "observe") {
    for (const [name, char] of [
      ["Append Bull", "B"],
      ["Append Bear", "D"],
    ])
      action(name, () =>
        update("history", (values.history + char).slice(-160)),
      );
  }
  function draw() {
    latest = render(values);
    display.innerHTML = latest;
    if (
      ["optimizer", "engine", "forecast"].includes(id) &&
      !["budget", "words", "factor", "eth"].includes(params.get("view"))
    )
      display.insertAdjacentHTML("beforeend", navigation);
    if (values.distance) {
      const horizons = values.series === "US-equity" ? [1, 2, 5] : [1, 5, 20];
      const unit = values.series === "US-equity" ? "year" : "fixing";
      Array.from($("control-distance").options).forEach((opt, i) => {
        opt.textContent =
          horizons[i] + " " + unit + (horizons[i] === 1 ? "" : "s");
      });
    }
    const originDetails = display.querySelector("#origin-record");
    if (originDetails) bindOriginInspector(originDetails);
    if (["forecast", "uncertainty"].includes(id) && values.dataset) {
      const link = document.createElement("a");
      link.href = "#" + id;
      link.textContent = "Open the v0.2 frozen evaluation";
      display.prepend(link);
    }
    if (
      [
        "split",
        "observe",
        "map",
        "forecast",
        "uncertainty",
        "optimizer",
        "engine",
      ].includes(id)
    ) {
      const link = document.createElement("a");
      const params = new URLSearchParams(location.hash.split("?")[1]);
      for (const [key, value] of Object.entries(values)) params.set(key, value);
      if (values.dataset) params.set("edition", "archive");
      if (values.grid !== undefined) params.set("view", "profile");
      link.href = "#" + id + "?" + params;
      link.textContent = "Link to this configuration";
      display.append(link);
    }
    if (id === "map" && values.o !== undefined) {
      const svg = display.querySelector("svg");
      svg.onclick = (e) => {
        const pt = new DOMPoint(e.clientX, e.clientY).matrixTransform(
          svg.getScreenCTM().inverse(),
        );
        update("o", Math.max(0, Math.min(2, ((pt.x - 50) / 343) * 2)));
        update("d", Math.max(-2, Math.min(2, 2 - ((pt.y - 18) / 186.2) * 4)));
      };
    }
  }
  draw();
  if (id !== "notebook") {
    const feedback = document.createElement("output");
    action("Save experiment", () => {
      try {
        const list = records();
        list.push({
          id,
          parameters: { ...values },
          when: new Date().toISOString(),
          title: $("labtitle").textContent,
          summary: display.innerText.slice(0, 5000),
          dataset:
            (params.get("view") === "eth"
              ? "ETH"
              : values.generator || values.scenario) ||
            values.asset ||
            (values.grid !== undefined || values.method
              ? "GBP development sample"
              : "") ||
            values.series ||
            values.dataset ||
            (["split", "map", "optimizer", "time"].includes(id)
              ? "Saved SPY aggregate"
              : "Model experiment"),
          initialState: {
            polar: values.theta ?? 0,
            phase: values.phi ?? 0,
            length: values.r ?? 1,
          },
          seed: values.seed ?? null,
          question: $("description").textContent,
          reproduction:
            location.pathname +
            "#" +
            id +
            "?" +
            new URLSearchParams({ ...Object.fromEntries(params), ...values }),
          version: "0.4.0",
          figure: display.querySelector("svg")?.outerHTML || null,
        });
        localStorage.setItem(savedKey, JSON.stringify(list.slice(-40)));
        feedback.value = "Saved to Research Notebook";
      } catch {
        feedback.value = "Browser storage unavailable";
      }
    });
    control.append(feedback);
  }
}
function physics(v) {
  const states = path(config(v), v.n, prepare(v.theta, v.phi, v.r));
  return (
    '<div class="twocol">' +
    group(sphere(states, v.view)) +
    stats(states.at(-1)) +
    '</div><p class="mono">H = [[' +
    fmt(v.d / 2) +
    ", " +
    fmt(v.o) +
    "], [" +
    fmt(v.o) +
    ", " +
    fmt(-v.d / 2) +
    "]]. ℏ = 1.</p>"
  );
}
function split(v) {
  const cfg = { ...ref, o: v.o ?? ref.o, d: v.d ?? 0 };
  const all = [v.ga, v.gb, 1].map((g) =>
    path({ ...cfg, g }, v.n, [0, 0, 1], v.measure === "Every step" ? 1 : 0),
  );
  const end = all.map((a) => a.at(-1));
  const prob = step([0, 0, 1], cfg),
    prob2 = step([0, 0, -1], cfg);
  return (
    '<div class="twocol">' +
    all
      .slice(0, 2)
      .map((a, i) =>
        group(
          '<div class="cap">System ' +
            (i ? "B" : "A") +
            "<strong>" +
            pct(pop(a.at(-1))) +
            "</strong></div>" +
            sphere(a),
        ),
      )
      .join("") +
    "</div>" +
    group(
      plot(
        all.map((a, i) => ({
          name: ["System A", "System B", "Markov"][i],
          values: a.map(pop),
        })),
      ),
    ) +
    table(
      ["At step " + v.n, "System A", "System B", "Markov"],
      [
        ["P(Bull)", ...end.map((r) => pct(pop(r)))],
        ["Purity", ...end.map((r) => fmt(precision(r)))],
        ["ρ", ...end.map(density)],
      ],
    ) +
    table(
      ["Common one-step Q", "Bull", "Bear"],
      [
        ["Bull", fmt(pop(prob)), fmt(1 - pop(prob))],
        ["Bear", fmt(pop(prob2)), fmt(1 - pop(prob2))],
      ],
    ) +
    "<details><summary>Inspect each evolution step</summary>" +
    table(
      ["Step", "A · P(Bull)", "B · P(Bull)", "A minus B"],
      all[0].map((r, i) => [
        i,
        fmt(pop(r), 6),
        fmt(pop(all[1][i]), 6),
        fmt(pop(r) - pop(all[1][i]), 6),
      ]),
    ) +
    "</details><p>Both systems share the displayed one-step matrix. The default coupling and detuning reconstruct the archived counts. Reading after every step removes transverse coherence before the next rotation.</p>"
  );
}
function observation(v) {
  if (!/^[BD]*$/i.test(v.history))
    return "<p>Use B for Bull and D for Bear. Each character represents one observed outcome.</p>";
  let r = prepare(v.theta, 0, v.r),
    ll = 0,
    rows = [];
  for (const [i, c] of [...v.history.toUpperCase()].entries()) {
    const prior = r,
      evolved = step(r, config(v)),
      j = +(c === "D"),
      m = measure(evolved, v.eta, j);
    if (!m.post)
      return (
        "<p>Observation " +
        (i + 1) +
        " has probability zero. The posterior is undefined.</p>"
      );
    r = m.post;
    ll += Math.log(m.p);
    rows.push([i + 1, c, vec(prior), vec(evolved), fmt(m.p), vec(r), fmt(ll)]);
  }
  let averaged = r,
    unread = r;
  for (let i = 1; i < v.horizon; i++) {
    const [x, y, z] = step(averaged, config(v));
    const scale = Math.sqrt(1 - v.eta * v.eta);
    averaged = [scale * x, scale * y, z];
    unread = step(unread, config(v));
  }
  const next = (state) => measure(step(state, config(v)), v.eta, 0).p;
  return (
    '<div class="twocol">' +
    group(sphere([r])) +
    stats(r) +
    '</div><p>Next P(observed Bull) <b class="stat">' +
    pct(measure(step(r, config(v)), v.eta, 0).p) +
    "</b> · sequence log likelihood " +
    fmt(ll) +
    '.</p><p class="mono">Bull operator diag(' +
    fmt(Math.sqrt((1 + v.eta) / 2)) +
    ", " +
    fmt(Math.sqrt((1 - v.eta) / 2)) +
    "). Bear exchanges the diagonal entries.</p>" +
    table(
      ["Horizon " + v.horizon + " · P(observed Bull)", "Probability"],
      [
        ["Intermediate measurements, outcomes summed", fmt(next(averaged), 6)],
        ["Only the final measurement", fmt(next(unread), 6)],
      ],
    ) +
    "<p>Summing unobserved intermediate outcomes multiplies the transverse coordinates by √(1−η²) after each intermediate channel step.</p>" +
    table(
      [
        "Step",
        "Symbol",
        "Prior (x,y,z)",
        "Evolved",
        "Likelihood",
        "Posterior",
        "Σ log p",
      ],
      rows,
    )
  );
}
function mapView(v) {
  const a = 1346 / 2956,
    b = 1346 / 2384;
  const loss = (omega, delta) => {
    const cfg = { ...ref, o: omega, d: delta, g: v.g },
      u = 1 - pop(step([0, 0, 1], cfg)),
      l = pop(step([0, 0, -1], cfg));
    return 2 * ((a - u) ** 2 + (b - l) ** 2);
  };
  let cells = "";
  const size = 50;
  for (let j = 0; j < size; j++)
    for (let i = 0; i < size; i++) {
      const e = loss((2 * i) / (size - 1), 2 - (4 * j) / (size - 1)),
        light = 24 + 60 * Math.max(0, 1 + Math.log10(Math.max(e, 1e-8)) / 6);
      cells +=
        '<rect x="' +
        (50 + i * 7) +
        '" y="' +
        (18 + j * 3.8) +
        '" width="7.1" height="4" fill="hsl(' +
        (260 - 215 * Math.min(1, -Math.log10(Math.max(e, 1e-7)) / 6)) +
        ",60%," +
        (103 - light) +
        '%)"/>';
    }
  const exactFamily = [];
  for (let i = 0; i <= 800; i++) {
    const k = 0.001 + (2.83 * i) / 800,
      f = Math.sin(k) ** 2;
    if (f < Math.sin(ref.o) ** 2) continue;
    const coupling = (k * Math.sin(ref.o)) / Math.sqrt(f),
      delta = 2 * Math.sqrt(Math.max(0, k * k - coupling * coupling));
    if (coupling <= 2 && delta <= 2)
      for (const sign of [-1, 1])
        exactFamily.push(
          '<circle cx="' +
            (50 + (coupling / 2) * 343) +
            '" cy="' +
            (18 + ((2 - sign * delta) / 4) * 186.2) +
            '" r=".7" fill="#16121f"/>',
        );
  }
  const cnt = [
      [1610, 1346],
      [1346, 1038],
    ],
    profile = Array.from({ length: 21 }, (_, i) => {
      let z = 0;
      for (let k = 0; k < 2; k++) {
        const pr = pop(
          step([0, 0, k ? -1 : 1], { ...ref, o: v.o, d: v.d, g: i / 20 }),
        );
        z += cnt[k][0] * Math.log(pr) + cnt[k][1] * Math.log1p(-pr);
      }
      return z;
    });
  const k = Math.hypot(v.o, v.d / 2);
  const flip = k ? ((v.o * Math.sin(k)) / k) ** 2 : 0;
  const companion = Math.asin(Math.sqrt(Math.min(1, flip)));
  const profileText = Number.isFinite(profile[0]) ? fmt(profile[0], 5) : "−∞";
  return (
    group(
      '<svg role="img" aria-label="One-step loss heatmap, coupling horizontal and detuning vertical" viewBox="0 0 450 250">' +
        cells +
        exactFamily.join("") +
        '<circle cx="' +
        (50 + (v.o / 2) * 343) +
        '" cy="' +
        (18 + ((2 - v.d) / 4) * 186.2) +
        '" r="5" fill="none" stroke="black" stroke-width="2"/><text x="8" y="27">Δ +2</text><text x="12" y="205">−2</text><text x="50" y="230">0</text><text x="185" y="230">Coupling Ω</text><text x="390" y="230">2</text></svg>',
    ) +
    table(
      ["One-step representative", "Ω", "Δ", "Squared loss"],
      [
        ["Selected", fmt(v.o, 6), fmt(v.d, 6), loss(v.o, v.d).toExponential(5)],
        [
          "Resonant companion",
          fmt(companion, 6),
          "0",
          loss(companion, 0).toExponential(5),
        ],
      ],
    ) +
    "<p>The companion preserves the unitary flip probability at this step duration. Its coupling is arcsin(√s) at zero detuning.</p>" +
    '<p>Squared loss at selected coordinates <b class="stat">' +
    loss(v.o, v.d).toExponential(6) +
    "</b>. Light gold marks low loss. Black points trace analytically equivalent exact fits. Vary γ to test the flat dimension. Select a point directly or use the coordinate sliders.</p><p>At fixed Ω, Δ and p, the recorded-count log likelihood is " +
    profileText +
    ' at every one of 21 γ values from 0 to 1. The numerical Jacobian at the interior reference point has singular values 1.780, 0.993, 9.27×10⁻¹² and 0.</p><a href="#split?o=' +
    v.o +
    "&d=" +
    v.d +
    "&ga=" +
    v.g +
    '&gb=1">Compare the two dephasing choices in Split</a>'
  );
}
function phase(v) {
  const series = [0, v.phi].map((ph) =>
    path(config(v), v.n, prepare(Math.PI / 2, ph)),
  );
  return (
    group(
      plot(
        series.map((a, i) => ({
          name: "Relative phase " + fmt(i ? v.phi : 0, 2),
          values: a.map(pop),
        })),
      ),
    ) +
    table(
      ["Relative phase", "Initial P(Bull)", "Final vector", "Final P(Bull)"],
      series.map((a, i) => [
        i ? v.phi : 0,
        pct(pop(a[0])),
        vec(a.at(-1)),
        pct(pop(a.at(-1))),
      ]),
    ) +
    "<p>A global phase cancels in the outer product. Relative phase changes the transverse direction on the sphere.</p>"
  );
}
function noise(v) {
  const states = [0, v.freq, 1].map((f) => path(config(v), v.n, [0, 0, 1], f));
  if (v.continuous === "Lindblad comparison") {
    const cfg = {
        o: ref.o,
        d: 0,
        dephase: v.rate,
        down: v.reverse === "Reverse" ? 0 : v.relax,
        up: v.reverse === "Reverse" ? v.relax : 0,
      },
      ct = [[0, 0, 1]];
    for (let i = 0; i < v.n; i++) ct.push(lindblad(ct.at(-1), cfg, 1));
    return (
      group(
        plot([
          { name: "Discrete composition", values: states[0].map(pop) },
          { name: "Simultaneous generator", values: ct.map(pop) },
        ]),
      ) +
      stats(ct.at(-1)) +
      "<p>Rates per unit time are independent of the discrete per-step probabilities. The continuous curve uses fourth-order Runge–Kutta substeps.</p>"
    );
  }
  return (
    group(
      plot(
        states.map((a, i) => ({
          name: ["Unmeasured", "Intermittent", "Every step"][i],
          values: a.map(pop),
        })),
      ),
    ) +
    table(
      ["Evolution", "Purity", "Entropy (bits)", "Coherence |ρ₀₁|"],
      states.map((a, i) => {
        const r = a.at(-1);
        return [
          ["Unmeasured", "Intermittent", "Every step"][i],
          fmt(precision(r)),
          fmt(entropy(r)),
          fmt(Math.hypot(r[0], r[1]) / 2),
        ];
      }),
    )
  );
}
function tomo(v) {
  const r = prepare(v.theta, v.phi, v.r),
    rng = random(v.seed),
    axes = v.bases === "Z only" ? [2] : [0, 1, 2],
    raw = [0, 0, 0],
    rows = [];
  for (const j of axes) {
    let up = 0;
    for (let i = 0; i < v.shots; i++) up += rng() < (1 + r[j]) / 2;
    raw[j] = (2 * up) / v.shots - 1;
    rows.push(["XYZ"[j], up, v.shots - up, fmt(raw[j])]);
  }
  const norm = Math.hypot(...raw),
    est = raw.map((x) => x / Math.max(1, norm));
  return (
    table(["Basis", "+1 shots", "−1 shots", "Sample mean"], rows) +
    "<p>Unconstrained length " +
    fmt(norm) +
    ". " +
    (norm > 1
      ? "Finite-sample estimate lies outside the ball. Euclidean projection rescales it to unit length."
      : "The sample estimate lies inside the Bloch ball.") +
    " " +
    (axes.length === 1
      ? "Unobserved X and Y are set to zero as one compatible completion."
      : "All three axes sampled.") +
    "</p>" +
    table(
      ["Prepared ρ", "Reconstructed ρ", "Trace distance"],
      [
        [
          density(r),
          density(est),
          fmt(Math.hypot(...r.map((x, i) => x - est[i])) / 2),
        ],
      ],
    )
  );
}
function circuits(v) {
  let r = [0, 0, 1];
  const seq = v.seq.trim().toUpperCase().split(/\s+/).filter(Boolean),
    states = [r],
    gates = {
      X: [[1, 0, 0], Math.PI],
      Y: [[0, 1, 0], Math.PI],
      Z: [[0, 0, 1], Math.PI],
      H: [[1, 0, 1], Math.PI],
      S: [[0, 0, 1], Math.PI / 2],
      RX: [[1, 0, 0], v.angle],
      RY: [[0, 1, 0], v.angle],
      RZ: [[0, 0, 1], v.angle],
    };
  for (const gate of seq) {
    if (!Object.hasOwn(gates, gate))
      return "<p>Supported gates are H, X, Y, Z, S, RX, RY and RZ, separated by spaces.</p>";
    r = rotate(r, ...gates[gate]);
    states.push(r);
  }
  const rng = random(v.seed);
  let bull = 0;
  for (let i = 0; i < v.shots; i++) bull += rng() < pop(r);
  return (
    group(
      '<p class="mono">|0〉 ─ ' + seq.join(" ─ ") + " ─ M</p>" + sphere(states),
    ) +
    table(
      ["Analytical P(0)", "0 shots", "1 shots"],
      [[pct(pop(r)), bull, v.shots - bull]],
    )
  );
}
const parseCSV = (s) =>
  s
    .trim()
    .split(/\r?\n/)
    .map((r) => r.split(","));
function bindOriginInspector(details) {
  details.ontoggle = async () => {
    if (!details.open) return;
    const body = details.querySelector("div");
    details.ontoggle = null;
    body.textContent = "Loading matched predictions…";
    try {
      const records = parseCSV(
        await data(
          details.dataset.folder +
            "predictions-" +
            details.dataset.key +
            ".csv",
        ),
      );
      if (!details.isConnected) return;
      const rows = records.slice(1).filter((r) => +r[2] === +details.dataset.h);
      const slider = document.createElement("input");
      slider.type = "range";
      slider.min = 0;
      slider.max = rows.length - 1;
      slider.value = 0;
      slider.setAttribute("aria-label", "Forecast origin");
      const output = document.createElement("div");
      function show() {
        const r = rows[+slider.value];
        output.innerHTML =
          "<p>Origin " +
          r[0] +
          " · target " +
          r[1] +
          " · observed " +
          (+r[3] === 0 ? "Bull" : "Bear") +
          "</p>" +
          table(
            ["Model", "P(Bull)"],
            records[0]
              .slice(4)
              .map((name, i) => [safe(name), fmt(+r[i + 4], 6)]),
          );
      }
      slider.oninput = show;
      body.replaceChildren(slider, output);
      show();
    } catch (error) {
      body.textContent =
        "Matched predictions could not be loaded. Reopen to retry.";
      bindOriginInspector(details);
    }
  };
}

async function research(id, current) {
  const params = new URLSearchParams(location.hash.split("?")[1]);
  if (
    id === "forecast" &&
    !params.has("dataset") &&
    !params.has("series") &&
    !["archive", "v02"].includes(params.get("edition"))
  ) {
    const [mac, linux] = await Promise.all(
      ["macos", "linux"].map((os) =>
        data("data/v03/" + os + "/historical.json"),
      ),
    );
    if (!current()) return;
    return mount(
      id,
      [
        options("asset", "Frozen series", ["Treasury10", "BTC"]),
        options("platform", "Fitted on", ["macOS", "Linux"]),
      ],
      (v) => freshView((v.platform === "Linux" ? linux : mac)[v.asset], v),
    );
  }
  if (
    ["forecast", "uncertainty"].includes(id) &&
    params.get("edition") !== "archive" &&
    !params.has("dataset")
  ) {
    const [mac, linux] = await Promise.all([
      data("data/v02/historical.json"),
      data("data/v02/linux/historical.json"),
    ]);
    if (!current()) return;
    return mount(
      id,
      [
        options("series", "Historical series", ["GBP", "JPY", "US-equity"]),
        options("platform", "Fitted on", ["macOS", "Linux"]),
        options("lag", "Trailing sign window", ["1", "5"]),
        options("distance", "Forecast horizon within series", [
          "Nearest",
          "Middle",
          "Farthest",
        ]),
      ],
      (v) => validationView(id, v.platform === "Linux" ? linux : mac, v),
    );
  }
  const study = await data("data/study.json");
  if (!current()) return;
  const sets = options("dataset", "Dataset", [
      "ECB",
      "OrderFlow",
      ...Object.keys(study).filter((x) => !["ECB", "OrderFlow"].includes(x)),
    ]),
    h = options("h", "Horizon", ["1", "5", "10", "20"]);
  if (id === "forecast" || id === "uncertainty") {
    const forecasts = {};
    for (const name of id === "forecast" ? sets.values : []) {
      const lines = await data("data/predictions-" + name + ".csv");
      forecasts[name] = parseCSV(lines);
    }
    if (!current()) return;
    const model = options("model", "Inspect model", [
      "Instrument",
      "HMM",
      "Markov 1",
      "Markov 2",
      "Ridge logistic",
      "Frequency",
      "Majority",
      "Persistence",
    ]);
    mount(id, [sets, h, model], (v) => {
      const s = study[v.dataset],
        rows = s.results.filter((r) => r.h === +v.h),
        u = s.uncertainty.find((r) => r.h === +v.h),
        rec = rows.find((r) => r.model === v.model);
      if (!rec)
        return "<p>The interval has too few observations for this horizon.</p>";
      if (id === "uncertainty") {
        return (
          table(
            [
              "Block size",
              "Paired difference",
              "2.5th percentile",
              "97.5th percentile",
            ],
            u.intervals.map((x) => [
              x.block,
              fmt(u.mean, 6),
              fmt(x.lo, 6),
              fmt(x.hi, 6),
            ]),
          ) +
          group(
            plot(
              u.intervals.map((x) => ({
                name: "Block " + x.block,
                values: [...x.draws].sort((a, b) => a - b),
              })),
              "Ordered bootstrap replicate",
              "Mean Δ log loss",
              null,
            ),
          ) +
          "<p>Positive differences favor the HMM. Resampling uses matched forecast origins. These descriptive intervals assume locally representative blocks. Very short simulator series and nonstationary generators limit that interpretation.</p>"
        );
      }
      const lines = forecasts[v.dataset],
        col = lines[0].indexOf(v.model),
        points = lines.slice(1).filter((x) => +x[1] === +v.h);
      return (
        table(
          ["Model", "Origins", "Log loss", "Brier"],
          rows.map((r) => [r.model, r.n, fmt(r.logloss, 5), fmt(r.brier, 5)]),
        ) +
        group(
          plot(
            [{ name: v.model, values: points.map((x) => +x[col]) }],
            "Held-out origin offset",
            "Forecast P(up)",
          ),
        ) +
        table(
          ["Calibration bin count", "Mean forecast", "Observed up"],
          rec.bins.map((x) => [x[0], fmt(x[1]), fmt(x[2])]),
        ) +
        table(
          ["Actual / predicted", "Up", "Down"],
          rec.confusion.map((x, i) => [i ? "Down" : "Up", ...x]),
        ) +
        "<p>Test observations start at index " +
        s.test_start +
        " of " +
        s.n +
        '. Forecasts condition only on the prefix through their origin. <a href="data/predictions-' +
        v.dataset +
        '.csv">Download all matched outcomes and predictions</a>.</p>'
      );
    });
    return;
  }
  if (id === "three") {
    const ad = await data("data/advanced.json");
    if (!current()) return;
    const q = ad.qutrit,
      states = await data("data/qutrit-states.json");
    if (!current()) return;
    mount(
      id,
      [
        options("model", "Transition matrix", Object.keys(q.matrices)),
        options("start", "Initial level", q.states),
        slider("step", "Unmeasured qutrit steps", 0, 16, 1, 2),
      ],
      (v) =>
        table(
          ["Start / next", "Up", "Neutral", "Down"],
          q.matrices[v.model].map((row, i) => [
            q.states[i],
            ...row.map((x) => fmt(x)),
          ]),
        ) +
        table(
          ["Model", "Held-out log loss"],
          Object.entries(q.scores).map(([k, s]) => [k, fmt(s, 6)]),
        ) +
        group(
          plot(
            q.states.map((name, k) => ({
              name,
              values: states[q.states.indexOf(v.start)]
                .slice(0, v.step + 1)
                .map((r) => r.pop[k]),
            })),
            "Unmeasured model steps",
            "Level population",
          ),
        ) +
        table(
          ["Density matrix ρ", "Up", "Neutral", "Down"],
          states[q.states.indexOf(v.start)][v.step].re.map((row, i) => [
            q.states[i],
            ...row.map(
              (val, j) =>
                fmt(val, 3) +
                " + (" +
                fmt(states[q.states.indexOf(v.start)][v.step].im[i][j], 3) +
                ")i",
            ),
          ]),
        ) +
        "<p>The plotted trajectory propagates without intermediate readout. The fitted evaluation model measures every step. Three outcomes use a ±0.002 log-return band. All " +
        q.test_n +
        " targets are matched. The projective qutrit retains only observed populations between steps. The three-state HMM carries a filtered hidden distribution.</p>",
    );
    return;
  }
  const timeline = await data("data/timeline.json");
  const rollingEvidence =
    id === "time" ? await data("data/historical-windows.json") : [];
  const roll = parseCSV(await data("data/rolling_parameter_fits.csv")).slice(1);
  if (!current()) return;
  const modes = options("definition", "State definition", [
    "Daily direction",
    "Neutral band ±0.2%",
    "20-observation trend",
    "Drawdown 3%",
    "20-observation volatility",
  ]);
  mount(
    id,
    [
      options("dataset", "Series", ["ECB", "OrderFlow"]),
      modes,
      slider("progress", "Position in available history (%)", 0, 100, 0.1, 100),
      slider("window", "Lookback (observations)", 20, 756, 1, 252),
    ],
    (v) => {
      const series = timeline[v.dataset],
        rows = series.observations,
        prices = rows.map((r) => r.price),
        dates = rows.map((r) => r.at),
        i = 20 + Math.round(((rows.length - 21) * v.progress) / 100),
        begin = Math.max(20, i - v.window + 1);
      function classify(k) {
        const r = Math.log(prices[k] / prices[k - 1]);
        switch (v.definition) {
          case "Daily direction":
            return r >= 0 ? "Up" : "Down";
          case "Neutral band ±0.2%":
            return r > 0.002 ? "Up" : r < -0.002 ? "Down" : "Neutral";
          case "20-observation trend":
            return prices[k] >= prices[k - 20] ? "Up" : "Down";
          case "Drawdown 3%":
            return prices[k] / Math.max(...prices.slice(0, k + 1)) < 0.97
              ? "Drawdown"
              : "Near peak";
          default: {
            const rs = Array.from({ length: 20 }, (_, j) =>
              Math.log(prices[k - j] / prices[k - j - 1]),
            );
            const mean = rs.reduce((a, b) => a + b) / 20;
            return Math.sqrt(rs.reduce((a, b) => a + (b - mean) ** 2, 0) / 19) >
              0.006
              ? "High vol"
              : "Low vol";
          }
        }
      }
      const labels = Array.from({ length: i - begin + 1 }, (_, j) =>
          classify(begin + j),
        ),
        classes = [...new Set(labels)],
        counts = classes.map(() => classes.map(() => 0));
      for (let j = 1; j < labels.length; j++)
        counts[classes.indexOf(labels[j - 1])][classes.indexOf(labels[j])]++;
      const num = (x) => (x === null ? "—" : fmt(x));
      const row = (k) => [
        dates[k],
        prices[k],
        classify(k),
        rows[k].period,
        num(rows[k].hmm_hidden0),
        num(rows[k].quantum_basis0),
        num(rows[k].forecast_hmm),
        num(rows[k].forecast_quantum),
      ];
      const unit = v.dataset === "ECB" ? "USD / EUR" : "Execution-price ticks";
      let detail = "";
      if (v.definition === "Daily direction" && classes.length === 2) {
        const up = classes.indexOf("Up"),
          dn = classes.indexOf("Down"),
          a = counts[up][dn] / counts[up].reduce((a, b) => a + b),
          b = counts[dn][up] / counts[dn].reduce((a, b) => a + b);
        if (Number.isFinite(a + b)) {
          const p = Math.abs(a - b),
            survival = Math.min(a, b) + (1 - Math.max(a, b)),
            s = survival ? Math.min(a, b) / survival : 0;
          detail =
            "<p>Window inverse: p = " +
            fmt(p) +
            ", s = " +
            fmt(s) +
            ", " +
            (b >= a ? "down-to-up" : "up-to-down") +
            " damping. " +
            (p === 1
              ? "The flip probability is unidentified at full damping."
              : "At zero detuning Ω = " + fmt(Math.asin(Math.sqrt(s))) + ".") +
            "</p>";
        }
      }
      return (
        "<p>" +
        (v.dataset === "ECB"
          ? "European Central Bank · USD per EUR"
          : "OrderFlow · simulated event time in milliseconds") +
        " · " +
        dates[begin] +
        " to " +
        dates[i] +
        ". " +
        labels.length +
        " observations.</p>" +
        group(
          plot(
            [{ name: unit, values: prices.slice(begin, i + 1) }],
            "Observation offset",
            unit,
            null,
          ),
        ) +
        table(
          ["Start / next", ...classes],
          counts.map((r, j) => [
            classes[j],
            ...r.map((x) =>
              r.reduce((a, b) => a + b)
                ? fmt(x / r.reduce((a, b) => a + b))
                : "Undefined",
            ),
          ]),
        ) +
        detail +
        table(
          [
            "Time",
            "Price",
            "Trailing label",
            "Period",
            "Filtered HMM state 0",
            "Filtered ρ₀₀",
            "Next up · HMM",
            "Next up · instrument",
          ],
          Array.from({ length: Math.min(8, labels.length) }, (_, j) =>
            row(i - j),
          ),
        ) +
        "<p>The fitted models predict daily or per-trade direction. The display definition changes the descriptive labels. Hidden state 0 is an arbitrary HMM component. Frozen-filter values begin at test origins.</p>" +
        (id === "time"
          ? "<h3>Corrected ECB windows</h3>" +
            table(
              [
                "Window end",
                "Next interval",
                "Test count",
                "Signed damping · 95% block interval",
                "Next-block Brier",
              ],
              rollingEvidence
                .filter((w) => v.dataset !== "ECB" || w.test_end <= dates[i])
                .map((w) => [
                  w.end,
                  w.test_start + " to " + w.test_end,
                  w.n_test,
                  w.signed_p_interval.map((x) => fmt(x)).join(" to "),
                  fmt(w.heldout_brier),
                ]),
            ) +
            "<h3>Original SPY rolling fits</h3>" +
            table(["Endpoint", "Ω", "Δ", "p", "Saved loss"], roll) +
            "<p>Recorded grid representatives. Detuning varies along an observationally equivalent family.</p>"
          : "") +
        (v.dataset === "ECB"
          ? '<a href="https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html">ECB source and publication calendar</a>'
          : "<p>Intervention " +
            timeline.intervention.event +
            " at " +
            timeline.intervention.time +
            " simulator ms. No independently observed latent regime label is available.</p>")
      );
    },
  );
}
export async function openLab(id, current) {
  cleanup();
  cleanup = () => {};
  const view = new URLSearchParams(location.hash.split("?")[1]).get("view");
  const files = {
    budget: "development",
    words: "projection",
    factor: "factor",
    eth: "ETH",
  };
  if (
    (id === "optimizer" && ["budget", "words"].includes(view)) ||
    (id === "engine" && view === "factor") ||
    (id === "forecast" && view === "eth")
  ) {
    const report = await data("data/v04/macos/" + files[view] + ".json");
    if (!current()) return;
    if (view === "budget")
      return mount(
        id,
        [
          options("asset", "Development series", Object.keys(report)),
          options("states", "Hidden states (0 = instrument)", [
            "4",
            "3",
            "2",
            "0",
          ]),
          options("initial", "Initialization", ["1", "2"]),
          options("axis", "Horizontal axis", ["Passes", "Seconds"]),
          options("budget", "Resource checkpoint", [
            "p64",
            "p256",
            "p1024",
            "ms10",
            "ms100",
          ]),
        ],
        (v) => budgetView(report, v),
      );
    if (view === "words")
      return mount(
        id,
        [
          options("generator", "Generating law", [
            "strong",
            "weak",
            "persistent",
            "fair",
          ]),
          options(
            "word",
            "Four-symbol word",
            Array.from({ length: 16 }, (_, i) =>
              i.toString(2).padStart(4, "0"),
            ),
          ),
        ],
        (v) => wordView(report, v),
      );
    if (view === "factor")
      return mount(
        id,
        [options("scenario", "Stress history", Object.keys(report.cases))],
        (v) => factorView(report, v),
      );
    return mount(id, [], () => ethView(report));
  }
  if (
    ["forecast", "uncertainty", "regime", "timeline", "time", "three"].includes(
      id,
    )
  )
    return research(id, current);
  if (id === "physics")
    return mount(
      id,
      [
        o,
        d,
        g,
        p,
        t,
        n,
        angle,
        phi,
        length,
        options("reverse", "Damping direction", ["Bear to Bull", "Reverse"]),
        slider("view", "View rotation", -3.14, 3.14, 0.02, 0.48),
      ],
      physics,
    );
  if (id === "split")
    return mount(
      id,
      [
        { ...n },
        slider("ga", "System A · γ", 0, 1, 0.01, 0),
        slider("gb", "System B · γ", 0, 1, 0.01, 0.35),
        o,
        d,
        options("measure", "Intermediate readout", [
          "Unmeasured",
          "Every step",
        ]),
      ],
      split,
    );
  if (id === "observe")
    return mount(
      id,
      [
        eta,
        slider("horizon", "Forecast horizon", 1, 20, 1, 4),
        o,
        d,
        g,
        p,
        angle,
        length,
        {
          key: "history",
          label: "Observed history (B / D)",
          text: true,
          val: "BDB",
        },
      ],
      observation,
    );
  const params = new URLSearchParams(location.hash.split("?")[1]);
  const platformControl = options("platform", "Execution platform", [
    "macOS",
    "Linux",
  ]);
  if (id === "map" && params.get("view") === "profile") {
    const [mac, linux] = await Promise.all(
      ["macos", "linux"].map((os) => data("data/v03/" + os + "/controls.json")),
    );
    if (!current()) return;
    return mount(
      id,
      [
        platformControl,
        slider("grid", "Fixed dephasing grid index", 0, 10, 1, 5),
      ],
      (v) => profileView(v.platform === "Linux" ? linux : mac, v),
    );
  }
  if (id === "map")
    return mount(
      id,
      [{ ...o, max: 2 }, d, g],
      (v) =>
        mapView(v) +
        '<p><a href="#map?view=profile">Inspect the GBP likelihood profile</a></p>',
    );
  if (
    ["engine", "optimizer"].includes(id) &&
    params.get("edition") !== "archive" &&
    !params.has("i")
  ) {
    const [mac, linux] = await Promise.all(
      ["macos", "linux"].map((os) => data("data/v03/" + os + "/review.json")),
    );
    if (!current()) return;
    if (id === "engine")
      return mount(
        id,
        [
          platformControl,
          slider("step", "Failure replay observation", 1, 193, 1, 193),
        ],
        (v) => diagnosticView(v.platform === "Linux" ? linux : mac, v),
      );
    return mount(
      id,
      [
        options("method", "Optimization method", Object.keys(mac.gbp.selected)),
        options("start", "Initialization", ["1", "2", "3", "4"]),
      ],
      (v) => pathsView(mac, linux, v),
    );
  }
  if (id === "phase")
    return mount(id, [{ ...phi, val: 1.57 }, o, d, g, p, n], phase);
  if (id === "noise")
    return mount(
      id,
      [
        { ...g, val: 0.35 },
        p,
        options("reverse", "Damping direction", ["Bear to Bull", "Reverse"]),
        slider("freq", "Measurement spacing", 1, 10, 1, 3),
        options("continuous", "Dynamics", [
          "Discrete comparison",
          "Lindblad comparison",
        ]),
        slider("rate", "Continuous dephasing rate", 0, 2, 0.01, 0.35),
        slider("relax", "Continuous relaxation rate", 0, 2, 0.01, 0.12),
        { ...n, val: 16 },
      ],
      noise,
    );
  if (id === "ensemble")
    return mount(
      id,
      [{ ...n, val: 12 }, slider("count", "Family members", 2, 24, 1, 8)],
      (v) => {
        const series = Array.from({ length: v.count }, (_, i) =>
          path({ ...ref, g: i / (v.count - 1) }, v.n).map(pop),
        );
        const rows = Array.from({ length: v.n + 1 }, (_, i) => {
          const s = series.map((a) => a[i]).sort((a, b) => a - b);
          return [
            i,
            fmt(s[0]),
            fmt(
              (s[Math.floor((s.length - 1) / 2)] +
                s[Math.floor(s.length / 2)]) /
                2,
            ),
            fmt(s.at(-1)),
          ];
        });
        return (
          group(
            plot(
              [0, 1, 2].map((k) => ({
                name: ["Minimum", "Median", "Maximum"][k],
                values: rows.map((r) => +r[k + 1]),
              })),
            ),
          ) +
          table(["Step", "Minimum", "Median", "Maximum"], rows) +
          "<p>Uniformly spaced dephasing values describe structural ambiguity. The envelope has no sampling coverage interpretation.</p>"
        );
      },
    );
  if (id === "tomography")
    return mount(
      id,
      [
        { ...angle, val: 1.2 },
        { ...phi, val: 0.7 },
        length,
        shots,
        seed,
        options("bases", "Bases", ["X, Y and Z", "Z only"]),
      ],
      tomo,
    );
  if (id === "circuits")
    return mount(
      id,
      [
        { key: "seq", text: true, label: "Gate sequence", val: "H S RX" },
        slider("angle", "Rotation (radians)", -3.14, 3.14, 0.01, 0.8),
        shots,
        seed,
      ],
      circuits,
    );
  if (["optimizer", "engine"].includes(id)) {
    const audit = await data("data/audit.json"),
      js = await data("data/js-parity.json"),
      perf = await data("data/performance.json");
    if (!current()) return;
    const trace = audit.bench["bounded optimizer"].trace;
    return mount(
      id,
      [slider("i", "Objective evaluation", 1, trace.length, 1, trace.length)],
      (v) =>
        table(
          ["Method", "Evaluations", "Wall seconds", "Squared loss"],
          Object.entries(audit.bench).map(([k, b]) => [
            k,
            b.evaluations,
            fmt(b.seconds, 7),
            b.loss.toExponential(4),
          ]),
        ) +
        group(
          plot(
            [
              {
                name: "Recorded bounded evaluations",
                values: trace
                  .slice(0, v.i)
                  .map((r) => Math.log10(Math.max(r[3], 1e-32))),
              },
            ],
            "Evaluation offset",
            "log₁₀ squared loss",
            null,
          ),
        ) +
        table(
          ["Parity fixture", "Maximum error"],
          [
            ...Object.entries(audit.errors),
            ["JS Bloch coordinates", js.max_bloch_difference],
          ].map(([k, x]) => [k, x.toExponential(4)]),
        ) +
        (id === "engine"
          ? table(
              [
                "Implementation",
                "Five batches · ns per call",
                "Maximum discrepancy",
              ],
              Object.entries(perf.results).map(([k, row]) => [
                k,
                row.ns_per_call.map((v) => fmt(v, 0)).join(" / "),
                row.max_entry_error.toExponential(3),
              ]),
            )
          : "") +
        "<p>Selected bounded search evaluation: Ω " +
        fmt(trace[v.i - 1][0]) +
        ", Δ " +
        fmt(trace[v.i - 1][1]) +
        ", p " +
        fmt(trace[v.i - 1][2]) +
        ". Initialization [0.3, 0.1, 0.2]. Iterations " +
        audit.bench["bounded optimizer"].iterations +
        ". Converged: " +
        audit.bench["bounded optimizer"].success +
        ".</p>" +
        "<p>Single fits on " +
        audit.machine.system +
        " " +
        audit.machine.chip +
        '. Libraries and raw traces are in the <a href="data/audit.json">native evidence</a>.</p>',
    );
  }
  if (id === "archive")
    return mount(
      id,
      [],
      () =>
        '<h2>Original Q Lab work</h2><p>Medhansh Verma developed <i>Quantum Two-Level Oscillation Model of Bull–Bear Market Regimes</i> at TJ Quantum Lab. The Colab notebook recorded 5,341 SPY return signs and 5,340 transitions. The short pipeline recorded a different 5,315-sign sample. The new derivations, software and experiments involved AI-assisted development.</p><div class="gridlinks"><a href="https://qlab.sites.tjhsst.edu/projects/detail/135/">Original listing</a><a href="archive/ledger.json">Provenance ledger</a><a href="archive/recorded/quantum_bull_bear_colab.ipynb">Colab notebook</a><a href="archive/recorded/short_term_pipeline.ipynb">Short pipeline</a><a href="data/rolling_parameter_fits.csv">Rolling fits</a></div><h3>One-step test matrix errors as recorded</h3>' +
        table(
          ["Fit", "Squared error"],
          [
            ["Classical Markov", "0.000367840"],
            ["One-step quantum grid", "0.000431808"],
            ["Fit to matrix powers", "0.000323471"],
          ],
        ) +
        '<p>The standalone PNGs were blank. This rolling figure is recovered from Colab cell 19.</p><img style="max-width:100%" src="archive/recorded/quantum_bull_bear_colab-cell19-out0.png" alt="Original rolling Bull-to-Bull and Bear-to-Bull transition probabilities across calendar windows">',
    );
  if (id === "notebook") {
    const list = records();
    if (!list.length) {
      $("display").textContent =
        "Save an experiment from any instrument to begin a local notebook.";
      return;
    }
    mount(
      id,
      [
        options(
          "index",
          "Saved experiment",
          list.map((x, i) => String(i + 1)),
          String(list.length),
        ),
        options("compare", "Compare with", [
          "None",
          ...list.map((x, i) => String(i + 1)),
        ]),
      ],
      (v) => {
        const rec = list[+v.index - 1],
          other = v.compare !== "None" ? list[+v.compare - 1] : null;
        return (
          (other
            ? table(
                ["Parameter", safe(rec.title), safe(other.title)],
                [
                  ...new Set([
                    ...Object.keys(rec.parameters),
                    ...Object.keys(other.parameters),
                  ]),
                ].map((k) => [
                  safe(k),
                  safe(rec.parameters[k] ?? "—"),
                  safe(other.parameters[k] ?? "—"),
                ]),
              )
            : "") +
          "<h2>" +
          safe(rec.title) +
          "</h2><p>" +
          safe(rec.when) +
          "</p><pre>" +
          safe(JSON.stringify(rec.parameters, null, 2)) +
          '</pre><a href="#' +
          encodeURIComponent(rec.id) +
          "?" +
          new URLSearchParams(rec.parameters).toString() +
          '">Restore configuration</a><pre>' +
          safe(rec.summary) +
          "</pre>"
        );
      },
    );
    for (const kind of ["JSON", "CSV", "SVG", "Markdown"]) {
      const b = document.createElement("button");
      b.textContent = "Export " + kind;
      b.onclick = () => {
        const rec = list[+$("control-index").value - 1],
          lines = rec.summary.split("\n");
        let content,
          ext = kind.toLowerCase();
        if (kind === "JSON") content = JSON.stringify(rec, null, 2);
        if (kind === "CSV")
          content = lines
            .map((x) =>
              x
                .split("\t")
                .map((c) => '"' + c.replaceAll('"', '""') + '"')
                .join(","),
            )
            .join("\n");
        if (kind === "Markdown") {
          ext = "md";
          content =
            "# " +
            rec.title +
            "\n\n" +
            JSON.stringify(rec.parameters) +
            "\n\n" +
            rec.summary;
        }
        if (kind === "SVG") {
          if (!rec.figure) {
            $("display").append(" This experiment has no SVG figure.");
            return;
          }
          content = rec.figure
            .replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ')
            .replaceAll("var(--violet)", "#7957a3")
            .replaceAll("var(--gold)", "#ac7028")
            .replaceAll("var(--line)", "#82728b")
            .replaceAll("var(--teal)", "#327870")
            .replaceAll("var(--text)", "#332638");
        }
        download("superposition-" + rec.id + "." + ext, content);
      };
      $("controls").append(b);
    }
  }
}
