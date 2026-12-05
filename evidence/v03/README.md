# v0.3 reproducible evidence

The original Q Lab and v0.1/v0.2 evidence remain in their historical locations. All earlier holdouts are development data for this release. [Frozen design](../../PROTOCOL-V03.md) · [Data, permissions and transformations](../../datasets/v03/README.md).

| File on each platform | What it contains |
| --- | --- |
| review.json | Full 240-symbol fixture, step-by-step failure replay, numerical and high-precision gradient checks, twelve identical fixed-vector probes, all accepted GBP iterations, final fits and validation choices. The metadata field llvm identifies the installed llvmlite package version. |
| controls.json | Comparison with byte-identical binary64 branch matrices and two local nuisance optimizations per fixed dephasing value. |
| historical.json and the two series CSVs | Every frozen start, all validation selections, one-step test predictions and matched moving-block intervals. Raw gradient maxima are in native fitted coordinates. Projected gradient norms for the instrument use physical bounds. HMM norms use the penalized logit score. |
| recovery.json | 216 independently seeded histories with SHA-256 checks on realized signs, all fits, oracle probability errors, test scores and generator parameters. |
| hmm-budget.json | Post-protocol sensitivity using only training and validation data and EM caps of 120, 600 and 2,400. |
| js.json and library-checks.json or linux.json | Browser-engine fixtures under Node and independent QuTiP/Qiskit checks. |

[Compared platform summaries](summary.json) · [macOS arm64](macos/) · [Linux x86-64](linux/) · [Earlier native-start Linux run](linux-native-starts/). The third directory preserves the run that exposed differences of up to 1.11e−16 in the two RNG-generated instrument starts. The common-start rerun uses literal values from the same declared seed and distribution. The archived GBP reproduction still regenerates the native starts to reproduce v0.2 exactly. The initial run predates symbol digest recording and the additional identical-start control. The [second common-start Linux run](linux-repeat/) used the expanded budget diagnostic. It selected the second native finite-difference GBP start, while the first common-start Linux run reproduced the original fourth start. All 216 synthetic winner labels and both fresh interval conclusions agreed between the two Linux executions. The Linux hmm-budget.json in the primary directory is copied from this later run. No CPU-model metadata was collected for the two original runner jobs.

[First common-start Linux run](https://github.com/medhanshxverma/superposition/actions/runs/47584448203) · [Repeated Linux run and budget check](https://github.com/medhanshxverma/superposition/actions/runs/47584658219) · [Linux browser runs](https://github.com/medhanshxverma/superposition/actions/runs/47584707861).

## Reproduction

Run from the repository root with Python 3.10 and the pinned requirements. The scripts use the committed extracts and initializations. Each platform run should write to a new directory.

~~~sh
python -m pip install -r requirements-lock.txt
python -m experiments.review_v03 replication/v03
python -m experiments.controls_v03 replication/v03
python -m experiments.validation_v03 historical replication/v03
python -m experiments.validation_v03 recovery replication/v03
python -m experiments.hmm_budget_v03 replication/v03
python -m experiments.review_v02 replication/v03/library-checks.json
python -m pytest -q
node tests/browser-parity.mjs
~~~

For a source-vintage check, run `python scripts/acquire_v03.py replication/sources`. To rebuild the comparisons from both released platform outputs, run `PYTHONPATH=. python scripts/report_v03.py`, then `python scripts/paper_v03.py` and `(cd paper && latexmk -pdf main.tex)`. The report builder checks origin alignment, recalculates every primary-model score and interval, verifies the classical selection and compares realized synthetic histories before comparing results.

Fresh BTC observations and their derived historical bundle are supplied under CC BY-NC 4.0, with attribution to Coin Metrics Community Data. The yield series comes from the US Treasury. The compiled website includes dated source extracts, original hashes and terms. [Source notice](../../datasets/v03/README.md).
