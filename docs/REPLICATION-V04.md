# Replicating Superposition v0.4.0

The release contains a 27-page working paper and a two-page mentor brief. This guide covers a fresh numerical run, a check using a different representation, and a browser check. It assumes access to the public release, Python 3.10 and a Unix shell. Use a new directory for computed evidence. Network access is needed to install dependencies. The numerical study itself runs offline.

## 1. Authenticate the inputs

Download the assets and SHA256SUMS.txt from the [v0.4.0 release](https://github.com/medhanshxverma/superposition/releases/tag/v0.4.0). Run `sha256sum -c SHA256SUMS.txt` in the download directory (on macOS use `shasum -a 256 -c SHA256SUMS.txt`). Extract the source zip and enter its top-level directory. A Git alternative is `git clone --branch v0.4.0 https://github.com/medhanshxverma/superposition.git`. Check that protocol commit e4547e2 precedes the commit introducing datasets/v04.

```sh
python3.10 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-lock.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p replication/v04
python scripts/check_archive.py
python -m scripts.acquire_v04 replication/v04/sources
cmp replication/v04/sources/ETH.csv datasets/v04/ETH.csv
cmp replication/v04/sources/manifest.json datasets/v04/manifest.json
```

The source is the archived Coin Metrics Community API response. Rebuilding the derivative checks all 3,103 UTC dates and positive prices. Its SHA-256 is 5756e90d4cbd549e43f0938c7dcd05fd377f65b1d9ef58f1405bd582185161f1. A new API download may have a different vintage. Preserve it separately if comparing revisions. The planned equity slot has no observations.

## 2. Run the numerical experiments

```sh
python -m pytest -q
python -m experiments.review_v02 replication/v04/parity.json
python -m experiments.factor_v04 replication/v04
python -m experiments.study_v04 replication/v04
python -m experiments.word_projection replication/v04
python -m scripts.report_v04
```

The last command independently rebuilds the release scores from both archived platforms' target-level predictions and writes the platform comparison. To apply the same checks to your own predictions without altering the archive:

```sh
python - <<'PY'
from pathlib import Path
from scripts import report_v04
report_v04.ROOT = Path("replication")
record = report_v04.verify("v04")
print(record["classical"], record["delta"], record["bootstrap"])
PY
```

**Mathematics.** In parity.json inspect the split populations and independent QuTiP/Qiskit checks. Evaluate a word independently by multiplying outcome maps from right to left into the uniform initial state and taking its trace. Probabilities over equal-length words must sum to one. At full readout, initialize the observed Markov chain from the first-symbol distribution and compare every word through length eight. The test suite checks these identities, two Hamiltonian sign symmetries, the penalized HMM score and the word-tree gradient by centered differences.

**Stability.** In factor.json, all three finite values for the legacy prefix should agree with 284.7109966913 within 1e-9. The exact full-reset down event has infinite NLL for both supported filters. The prior dense diagnostic reports an undefined update. The adjacent near-boundary case has a finite NLL of 37.4299477502. Inspect each running minimum eigenvalue, maximum probability error, trace error and the finite-difference step sweep. Wall times include different diagnostics and vary by machine.

**Fitting.** The fixed starts are in experiments/initializations_v03.json. ETH.json and development.json retain every attempted start, termination reason, total evaluations, accepted iterate count, representative convergence curve, checkpoint losses, HMM transitions/emissions and expected state occupancy. Parameters for an HMM are row reference logits followed by emission logits. The first two starts and printed solver settings define the search. The curves are decimated for display. Checkpoints use the complete sequence of accepted iterates. A missing time checkpoint means that the first accepted iterate took longer than its budget.

**Statistics.** Read predictions-ETH.csv as origin, target, observed symbol, then the nine model forecasts of symbol zero. Compute log loss as minus the natural log of the assigned outcome probability. Compute Brier against the indicator of symbol zero. There should be 180 rows beginning January 2. Choose HMM 2 from validation, subtract its loss per row from the instrument's, and average. The two reference systems give +0.00445844 and +0.00445847. For the block bootstrap, draw contiguous overlapping blocks with replacement from the difference vector, concatenate to 180 entries, truncate the last block, and repeat 2,000 times with seed 40404. Use block 20 for the primary interval. The 97.5% interval crosses zero. Refit uncertainty is outside its scope.

**Synthetic and population experiments.** recovery.json contains 32 independent realizations. Compare oracle MAE within each generator and size and retain all four seeds. For projection.json select each HMM start by the six-symbol cross-entropy. Recompute the eight-symbol distance as half the sum of absolute probability differences. Tolerances for fixed word algebra are 1e-12. For fitted models compare the range of the archived platform results and report any divergence, including which start, stop and model changed. Nonconvex optima and machine timings are unsuitable for bitwise matching.

## 3. Browser and paper checks

Use Linux for the headless browser matrix. Node 26 and npm are required. The two shell blocks below use separate terminals in the source root.

```sh
npm ci
npx playwright install --with-deps chromium firefox webkit
python scripts/build.py preview/superposition
python -m http.server 8080 -d preview
```

```sh
node tests/browser-parity.mjs
node tests/validation-browser.mjs
```

Inspect browser-review.json for each engine and both widths. The controls check the recorded word probability, impossible event, resource axis and ETH target count. To rebuild the PDFs with TeX Live, run `latexmk -pdf main.tex` and `latexmk -pdf mentor-v04.tex` from paper/. Build the HTML manuscript from the source root with `python scripts/paper_web.py`. Compiler timestamps and font installations can change PDF bytes. The release checksums authenticate the supplied PDFs.

## 4. Record a discrepancy

Report the release SHA, package versions, CPU architecture, BLAS, thread limits, dataset hash, model and literal start, generator/size/replicate if applicable, and the first discrepant probability or accepted objective. Compare probability laws before interpreting a change in hidden coordinates. The Linux workflow uses a different OS and numerical backend with the same study code; an independent implementation by a new investigator would provide a stronger replication.
