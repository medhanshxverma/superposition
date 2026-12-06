import { table } from "./plots.mjs";

const fixed = (x) => Number(x).toFixed(7);
const scientific = (x) =>
  x == null ? "Unavailable" : Number(x).toExponential(3);
export const navigation =
  '<p><a href="#optimizer?view=budget">Compare optimizer budgets</a> · <a href="#optimizer?view=words">Explore predictive equivalence</a> · <a href="#engine?view=factor">Compare filter stability</a> · <a href="#forecast?view=eth">Inspect the ETH holdout</a></p>';

function curveChart(runs, time) {
  const rows = runs.map((r) => r.curve);
  const axis = time ? 1 : 0;
  const xmax = Math.max(...rows.map((r) => r.at(-1)[axis]));
  const ymin = Math.min(...rows.flat().map((p) => p[2]));
  const ymax = Math.max(...rows.flat().map((p) => p[2]));
  const paths = rows.map((points, i) => {
    const xy = points
      .map((p) =>
        [
          78 + (454 * p[axis]) / xmax,
          145 - (123 * (p[2] - ymin)) / (ymax - ymin || 1),
        ].join(","),
      )
      .join(" ");
    return (
      '<polyline points="' +
      xy +
      '" fill="none" stroke="' +
      ["var(--violet)", "var(--gold)", "var(--teal)"][i] +
      '" stroke-width="2.5" stroke-dasharray="' +
      ["none", "7 3", "2 3"][i] +
      '"/>'
    );
  });
  return (
    '<svg viewBox="0 0 560 195" role="img" aria-label="Penalized training objective by computational budget"><path d="M78 16V145H532" stroke="var(--line)" fill="none"/><text x="2" y="25">' +
    ymax.toFixed(5) +
    '</text><text x="2" y="145">' +
    ymin.toFixed(5) +
    '</text><text x="77" y="164">0</text><text x="482" y="164">' +
    (time ? xmax.toFixed(3) : xmax) +
    '</text><text x="200" y="188">' +
    (time ? "Training time (seconds)" : "Training sequence passes") +
    "</text>" +
    paths.join("") +
    "</svg>"
  );
}
export function budgetView(data, v) {
  const runs = data[v.asset][v.states].filter(
    (r) => r.start === Number(v.initial) - 1,
  );
  const header =
    runs.length === 1
      ? "Solid · L-BFGS-B"
      : "Solid · EM　Dashed · SQUAREM　Dotted · L-BFGS-B";
  return (
    "<h3>Computational budget and convergence</h3><p>" +
    v.asset +
    " development signs · macOS · start " +
    v.initial +
    ". Vertical axis shows mean training objective. " +
    header +
    "</p>" +
    curveChart(runs, v.axis === "Seconds") +
    table(
      ["Method", "Final evaluations", "Seconds", "Projected gradient", "Stop"],
      runs.map((r) => [
        r.method,
        r.evaluations,
        r.seconds.toFixed(4),
        scientific(r.projected),
        r.stop,
      ]),
    ) +
    table(
      ["Method", v.budget, "Objective", "Validation log loss"],
      runs.map((r) => {
        const c = r.checkpoints[v.budget];
        return [
          r.method,
          c ? c.passes + " passes" : "No accepted iterate",
          c ? fixed(c.objective) : "—",
          c ? fixed(c.validation) : "—",
        ];
      }),
    ) +
    "<p>One likelihood and reverse pass counts as two sequence passes. Timings include optimization overhead. Validation scoring is outside the timed fit. State count 0 denotes the instrument.</p>" +
    navigation
  );
}
export function wordView(data, v) {
  const group = data[v.generator],
    pos = parseInt(v.word, 2);
  const rows = Object.entries(group).map(([name, entry]) => {
    const r = name === "Oracle" ? entry : entry.runs[entry.selected];
    return [
      name,
      fixed(r.depth4[pos]),
      fixed(r.tv[7]),
      fixed(r.conditional_mae),
      fixed(r.matched_suffix_range),
    ];
  });
  return (
    "<h3>Predictive equivalence across observable words</h3><p>0 denotes Bull and 1 denotes Bear. Fits use the complete six-symbol law. Compare the probability of the selected four-symbol word and the total variation distance over all 256 eight-symbol words.</p>" +
    table(
      [
        "Model",
        "P(" + v.word + ")",
        "TV at length 8",
        "Conditional MAE",
        "Same-suffix range",
      ],
      rows,
    ) +
    "<p>Conditional MAE weights the next-symbol error by true six-symbol history mass. The range is the largest difference in next-Bull probability among six-symbol histories sharing their final two signs.</p>" +
    navigation
  );
}
export function factorView(data, v) {
  const r = data.cases[v.scenario];
  return (
    "<h3>Numerical stability by representation</h3><p>" +
    r.n +
    " symbols · Ω, Δ, γ, p, η = " +
    r.parameters.join(", ") +
    "</p>" +
    table(
      ["Filter", "Total NLL", "Time (ms)", "Minimum reconstructed eigenvalue"],
      [
        [
          "Kraus QR",
          r.factor_nll,
          (1000 * r.seconds.factor).toFixed(3),
          scientific(r.factor_min_eigenvalue),
        ],
        [
          "Direct population",
          r.population_nll,
          (1000 * r.seconds.population).toFixed(3),
          scientific(r.population_min_eigenvalue),
        ],
        [
          "Complex density",
          r.density_nll ?? "Undefined update",
          (1000 * r.seconds.density).toFixed(3),
          "Unrecorded",
        ],
      ],
    ) +
    "<p>Maximum QR–population one-step probability difference " +
    scientific(r.population_prediction_error) +
    ". The QR timing includes reconstruction and eigenvalue checks.</p>" +
    navigation
  );
}
export function ethView(data) {
  return (
    "<h3>Frozen ETH evaluation</h3><p>" +
    data.test +
    " common targets · January–June 2026 · macOS. The validation-selected classical comparator was " +
    data.classical +
    ".</p>" +
    table(
      ["Model", "Mean log loss", "Brier score"],
      Object.entries(data.scores).map(([name, r]) => [
        name,
        fixed(r.nll),
        fixed(r.brier),
      ]),
    ) +
    table(
      ["Block length", "95% interval", "97.5% interval"],
      data.bootstrap.map((r) => [
        r.length,
        r.limits.slice(1, 3).map(fixed).join(" to "),
        [r.limits[0], r.limits[3]].map(fixed).join(" to "),
      ]),
    ) +
    '<p>Differences are instrument minus selected classical log loss. <a href="data/v04/macos/predictions-ETH.csv">Download paired predictions</a></p>' +
    navigation
  );
}
