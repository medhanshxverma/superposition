import { table } from "./plots.mjs";

const fixed = (v) => (typeof v === "number" ? v.toFixed(6) : "∞");

function intervals(u) {
  const width = Math.max(
    1e-9,
    ...u.intervals.flatMap((r) => [Math.abs(r.lo), Math.abs(r.hi)]),
  );
  const x = (value) => 200 + (130 * value) / width;
  const rows = u.intervals.map((r, i) => {
    const y = 22 + 26 * i;
    return (
      '<text x="4" y="' +
      (y + 4) +
      '">Block ' +
      r.block +
      '</text><line stroke="currentColor" stroke-width="3" x1="' +
      x(r.lo) +
      '" x2="' +
      x(r.hi) +
      '" y1="' +
      y +
      '" y2="' +
      y +
      '"/><circle fill="currentColor" cx="' +
      x(u.delta) +
      '" cy="' +
      y +
      '" r="4"/>'
    );
  });
  return (
    '<svg role="img" aria-label="Paired 95 percent intervals around zero, exact limits below" viewBox="0 0 350 114"><line stroke="currentColor" stroke-dasharray="3 3" x1="200" x2="200" y1="6" y2="89"/>' +
    rows.join("") +
    '<text x="55" y="106">Favors instrument</text><text x="224" y="106">Favors HMM</text></svg>'
  );
}

export function validationView(id, all, v) {
  const folder = v.platform === "Linux" ? "data/v02/linux/" : "data/v02/";
  const key = v.series + "-" + v.lag;
  const entry = all[key];
  const hs = entry.uncertainty.map((u) => u.h);
  const h = hs[["Nearest", "Middle", "Farthest"].indexOf(v.distance)];
  const u = entry.uncertainty.find((row) => row.h === h);
  const scores = entry.scores.filter((row) => row.h === h);
  const unit = v.series === "US-equity" ? "annual observations" : "ECB fixings";
  let html =
    '<p class="eyebrow">Frozen historical evaluation · v0.2</p><h3>' +
    entry.name +
    " · horizon " +
    h +
    "</h3><p>" +
    scores[0].n +
    " matched origin–target pairs. Horizon and trailing sign window use " +
    unit +
    ". Training, validation and test blocks contain " +
    [entry.train, entry.validation, entry.test].join(" / ") +
    " labels.</p>";
  if (v.lag === "5")
    html +=
      "<p>The five-return target overlaps information available at the forecast origin when the horizon is below five.</p>";
  if (id === "forecast") {
    html += table(
      ["Model", "Log loss (nats)", "Brier"],
      scores.map((r) => [r.model, fixed(r.logloss), fixed(r.brier)]),
    );
    html +=
      '<details id="origin-record" data-folder="' +
      folder +
      '" data-key="' +
      key +
      '" data-h="' +
      h +
      '"><summary>Inspect an individual forecast</summary><div></div></details>';
    html +=
      "<p>The fair coin assigns each sign 50%. A deterministic miss has infinite log loss.</p>";
  } else {
    html +=
      '<div class="plot">' +
      intervals(u) +
      "</div>" +
      table(
        ["Block", "Mean Δ", "95% limits", "Multiplicity sensitivity*"],
        u.intervals.map((r) => [
          r.block,
          fixed(u.delta),
          [r.lo, r.hi].map(fixed).join(" to "),
          [r.family_lo, r.family_hi].map(fixed).join(" to "),
        ]),
      );
    html +=
      "<p>Instrument minus HMM log loss in nats per target. Each interval uses 1,000 paired moving-block draws. *The adjusted percentiles address the three primary one-step comparisons only. Other settings are exploratory.</p>";
  }
  if (key === "GBP-1" && h === 1)
    html +=
      "<p>On GBP, the adjusted interval for instrument minus HMM includes zero on macOS and falls below zero on Linux. The fair coin scores best on both platforms.</p>";
  return (
    html +
    "<details><summary>Inspect optimizer starts</summary>" +
    table(
      ["Family", "Start", "Converged", "Validation log loss"],
      Object.entries(entry.fits).flatMap(([name, fit]) =>
        fit.runs.map((r, i) => [
          name,
          i + 1 + (fit.winner === i ? " · selected" : ""),
          r.converged ? "Yes" : "No",
          fixed(r.validation),
        ]),
      ),
    ) +
    '</details><p><a href="' +
    folder +
    "predictions-" +
    key +
    '.csv">Matched predictions (CSV)</a> · <a href="data/v02/protocol.md">Frozen protocol</a> · <a href="data/v02/sources/README.md">ECB and JST sources and reuse terms</a></p><p><a href="#' +
    id +
    '?edition=archive">Open the v0.1 study</a></p>'
  );
}
