# Evidence ledger

## v0.4 model-equivalence study

The two platforms agree on the selected historical comparator and primary contrast to 2.3e-8 nats per sign. A synthetic four-state fit differed by 0.01985. Both platforms retain all optimizer outcomes, QR stress tests, word-law fits and 180 paired historical rows. [Evidence index](evidence/v04/README.md) · [Comparison](evidence/v04/comparison.json).

## v0.3 numerical release

The two-platform evidence includes accepted optimizer iterates, fixed-input and high-precision checks, 216 independently seeded cases and a fresh historical holdout. [Evidence index](evidence/v03/README.md) · [Paired summary](evidence/v03/summary.json).

## Frozen extension

Start with the [v0.2 evidence index](evidence/v02/README.md). It maps each historical score to matched observations, each synthetic result to a seed and fitted starts, and each platform discrepancy to retained raw outputs. The archived USD/EUR evidence remains available below.

| Question | Evidence | Repeat |
| --- | --- | --- |
| Did the original notebook contain the reported counts and errors? | archive/ledger.json, archive/README.md, sanitized notebooks | python scripts/check_archive.py |
| Do the one-step inverse and Split Experiment agree with direct evolution? | evidence/audit.json, paper/figures/split.png | python -m experiments.audit |
| Are the continuous solver and discrete dynamics independently checked? | evidence/audit.json, evidence/diagnostics.json, tests/test_quantum.py | python -m experiments.diagnostics and python -m pytest |
| How closely does the JS engine match Python? | evidence/js-parity.json, independent Qiskit rotation/gate fixtures | node tests/browser-parity.mjs |
| Which models predicted the next observation? | evidence/study.json and evidence/predictions-*.csv, for h=1,5,10,20 | python -m experiments.study |
| How uncertain are comparisons? | study.json → dataset → uncertainty → horizon → paired intervals and all 500 draws | python -m experiments.study |
| How sensitive are model fit and measurement assumptions? | study.json runs (both starts, convergence, time, train and validation likelihoods), diagnostics.json (eta, gamma, damping and initial states) | python -m experiments.diagnostics |
| Do extra states help? | evidence/advanced.json (three-state Markov, qutrit and HMM on identical targets) | python -m experiments.advanced |
| How do folds vary? | advanced.json folds, rolling and expanding window results | python -m experiments.advanced |
| Where did the simulated prices come from? | datasets/orderflow-config.json, evidence/orderflow-run.json, evidence/interventions.json and datasets/orderflow.csv | See DATA_MANIFEST.md |
| How were browser layouts checked? | Linux Chromium report and screenshots under evidence/browser after release verification | npm ci, npx playwright install chromium, run tests/site.mjs against a built site |

Data provenance, ownership and limitations travel with every release. Original recorded transition-matrix errors use a different objective from held-out forecast log loss.

Additional files: evidence/timeline.json records frozen trained filters only at final test origins, with periods and forecast alignment. evidence/robustness.json records 16 new seed replications, a return-based switching autoregression and a validation-selected rolling estimator. evidence/performance.json records five batches per computational method and machine information.
