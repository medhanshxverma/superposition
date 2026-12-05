import { table } from "./plots.mjs";

const f = (x, n = 7) => Number(x).toFixed(n);
const e = (x) => Number(x).toExponential(3);
export function pathsView(mac, linux, v) {
  const pair = [mac, linux].map((r) =>
    r.gbp.runs.find(
      (row) => row.method === v.method && row.start_id === +v.start - 1,
    ),
  );
  const colors = ["var(--violet)", "var(--gold)"];
  const px = (o) => 55 + (435 * o) / 1.57,
    py = (d) => 125 - 100 * d;
  const lines = pair.map((r, i) => {
    const pts = r.trace
      .map((t) => [px(t.parameters[0]), py(t.parameters[1])].join(","))
      .join(" ");
    const end = r.parameters;
    return (
      '<polyline fill="none" stroke="' +
      colors[i] +
      '" stroke-width="2.5" stroke-dasharray="' +
      (i ? "6 4" : "none") +
      '" points="' +
      pts +
      '"/><circle fill="' +
      colors[i] +
      '" cx="' +
      px(end[0]) +
      '" cy="' +
      py(end[1]) +
      '" r="4"/>'
    );
  });
  return (
    '<p>GBP development sample · accepted optimizer iterates. Solid violet is macOS. Dashed gold is Linux. A point marks the final location projected onto coupling and detuning.</p><svg role="img" aria-label="Recorded coupling and detuning paths" viewBox="0 0 530 260"><path d="M55 20V228H495 M55 125H495" fill="none" stroke="var(--line)"/><text x="4" y="27">Δ +1</text><text x="12" y="228">−1</text><text x="55" y="248">0</text><text x="220" y="248">Coupling Ω</text><text x="464" y="248">1.57</text>' +
    lines.join("") +
    "</svg>" +
    table(
      [
        "Platform",
        "Train NLL / sign",
        "Validation",
        "Iterations / evaluations",
        "Projected gradient",
        "Stop",
      ],
      pair.map((r, i) => [
        ["macOS", "Linux"][i],
        f(r.train, 9),
        f(r.validation, 9),
        r.iterations + " / " + r.evaluations,
        e(r.projected_norm),
        r.message,
      ]),
    ) +
    table(
      ["Platform", "Ω", "Δ", "γ", "p", "η"],
      pair.map((r, i) => [
        ["macOS", "Linux"][i],
        ...r.parameters.map((x) => f(x, 6)),
      ]),
    ) +
    "<details><summary>Inspect recorded iterates</summary>" +
    table(
      ["Platform", "Iteration", "Ω", "Δ", "Training objective"],
      pair.flatMap((r, i) =>
        r.trace.map((t, k) => [
          ["macOS", "Linux"][i],
          k,
          f(t.parameters[0]),
          f(t.parameters[1]),
          f(t.train, 10),
        ]),
      ),
    ) +
    '</details><p><a href="#optimizer?edition=archive">Archived transition-matrix optimizer</a> · <a href="#engine">Numerical reproducibility report</a></p>'
  );
}

export function diagnosticView(report, v) {
  const d = report.defect,
    point = d.trace[+v.step - 1];
  return (
    "<p>" +
    report.platform +
    " " +
    report.arch +
    " · " +
    report.blas +
    " · NumPy " +
    report.numpy +
    " · Numba " +
    report.numba +
    "</p>" +
    table(
      ["Likelihood implementation", "Training NLL"],
      [
        ["Legacy compiled", d.compiled],
        ["Legacy Python", d.uncompiled],
        ["Two populations and coherence", f(d.corrected, 12)],
        ["Independent complex density", f(d.density, 12)],
        ["160-digit diagonal recurrence", f(d.decimal160, 12)],
      ],
    ) +
    table(
      [
        "Step",
        "Observed sign",
        "Legacy prior z",
        "Legacy weight",
        "Population weight",
        "Posterior Bear mass",
      ],
      [
        [
          point.step,
          point.symbol ? "Down" : "Up",
          f(point.prior_z, 16),
          f(point.old_weight, 9),
          f(point.pop_weight, 9),
          e(point.posterior_bear),
        ],
      ],
    ) +
    "<p>The first nonphysical z occurs after observation " +
    d.first_nonphysical +
    ". A rare down observation near the Bull boundary amplifies an existing error by a factor of approximately " +
    f(d.rare_outcome_amplification, 2) +
    ".</p>" +
    table(
      ["Random and boundary checks", "Maximum discrepancy"],
      [
        ["NLL · " + report.random.count + " cases", e(report.random.max_nll)],
        ["One-step probability", e(report.random.max_probability)],
      ],
    ) +
    '<p><a href="data/v03/' +
    (v.platform === "Linux" ? "linux" : "macos") +
    '/review.json">Full numerical record</a> · <a href="#engine?edition=archive">Archived engine checks</a></p>'
  );
}

export function profileView(r, v) {
  const row = r.profile[+v.grid],
    best = row.candidates[row.selected];
  return (
    "<p>GBP sign training likelihood · fixed γ on an eleven-point grid. Two nuisance fits per point. Compare this locally optimized likelihood with the analytically flat γ direction of the one-step count experiment.</p>" +
    table(
      ["γ", "Lowest training NLL / sign", "Validation", "Ω", "|Δ|", "p", "η"],
      [
        [
          f(row.gamma, 1),
          f(best.train, 9),
          f(best.validation, 9),
          ...[0, 1, 3, 4].map((i) => f(best.parameters[i], 5)),
        ],
      ],
    ) +
    table(
      ["Grid γ", "Start A objective", "Start B objective"],
      r.profile.map((x) => [
        f(x.gamma, 1),
        ...x.candidates.map((t) => f(t.train, 9)),
      ]),
    ) +
    '<p>Reflecting the sign of detuning gives the same word probabilities for the diagonal initial state. Local fits give upper bounds on the minimum NLL at each grid point.</p><a href="#map">Return to the one-step equivalent families</a>'
  );
}

export function freshView(r, v) {
  const chosen = r.fits;
  return (
    "<p>Frozen 2025 evaluation · " +
    v.asset +
    " · " +
    r.test_origins +
    " matched one-step targets · " +
    r.first_target +
    " through " +
    r.last_target +
    ". The classical comparator selected on validation was " +
    r.classical +
    ".</p>" +
    table(
      ["Model", "Validation NLL / sign", "Test log loss", "Test Brier"],
      Object.entries(r.scores).map(([k, s]) => [
        k,
        f(chosen[k].runs[chosen[k].selected].validation),
        f(s.logloss),
        f(s.brier),
      ]),
    ) +
    table(
      [
        "Block",
        "Instrument − comparator",
        "95% interval",
        "Two-series adjusted",
      ],
      r.intervals.map((a) => [
        a.block,
        f(r.delta),
        a.ordinary.map((x) => f(x, 6)).join(" to "),
        a.adjusted.map((x) => f(x, 6)).join(" to "),
      ]),
    ) +
    '<p>Negative differences favor the instrument. Treasury10 labels yield increases, including ties. BTC labels nonnegative daily USD price changes.</p><p><a href="data/v03/' +
    (v.platform === "Linux" ? "linux" : "macos") +
    "/" +
    v.asset +
    '.csv">Matched forecast rows</a> · <a href="data/v03/sources/README.md">Data attribution</a> · <a href="#forecast?edition=v02">Open the v0.2 study</a></p>'
  );
}
