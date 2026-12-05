# Scientific validation evidence

| Question | Files and interpretation |
| --- | --- |
| Which data and forecast pairs? | The [source manifest](../../datasets/v02/manifest.json) freezes source and extract hashes. Six predictions CSVs in this directory contain all nine probabilities on each matched origin, target and horizon. Symbol 0 is Bull and 1 is Bear. |
| What was selected? | [Historical results](historical.json) records all four starts for each latent family, optimizer messages, selected indices, scores and intervals. The frozen design predates acquisition and evaluation. [Protocol commit](https://github.com/medhanshxverma/superposition/commit/e10db84). |
| Can simulation recover predictive structure? | [Recovery records](recovery.json) contain the generating parameter setting by name, length, seed, oracle errors, held-out scores and eight optimizer runs for each configuration. The generator code gives the parameter vectors. Shared seeds and nested sample lengths induce dependence. |
| Do the calculations agree across platforms? | [macOS probes](macos.json), [Linux probes](linux/linux.json), [Linux predictions and fits](linux/) and the [paired comparison](summary.json) retain numerical differences and changes in selected starts. [Independent Linux run](https://github.com/medhanshxverma/superposition/actions/runs/47568345603) · [Release score and interval replay](https://github.com/medhanshxverma/superposition/actions/runs/47569831141). |
| What was checked in the interface? | [Browser evidence](browsers.json) records the three Linux Playwright engines, five routes and two viewports. [Final cross-browser execution](https://github.com/medhanshxverma/superposition/actions/runs/47569831144). The main Pages workflow additionally checks archived instruments, accessibility and screenshots. |

On GBP, the adjusted instrument-minus-HMM interval includes zero on macOS but falls below zero on Linux. The coin still achieves the lowest GBP loss on both. The platform selector in both forecast views exposes all recorded scores and intervals.

The [boundary review](boundary-review.json) replays all final instrument fits in independent normalized density coordinates and records a feasible zero-coupling trial where the trace/Bloch training objective produced infinity. The targeted four-start post-hoc refit is retained separately from the frozen results. The [Linux density replay](linux/boundary-review.json) reproduced the same boundary discrepancy, and the largest selected one-step probability differences were below 6.9e-14 on both systems.

## Reproduce from the frozen data

Install the pinned Python dependencies from the repository root. The committed extracts suffice for all scoring and do not need credentials. Use a fresh replication directory for new runs.

~~~sh
python -m pip install -r requirements-lock.txt
python -m experiments.validation_v02 historical --out replication
python -m experiments.validation_v02 recovery --out replication
python -m experiments.review_v02 replication/platform.json
python -m experiments.boundary_review replication replication/boundary-review.json
python -m pytest -q
node tests/browser-parity.mjs
~~~

For a new upstream provenance check, use pandas 2.3.3 and run `python scripts/acquire_v02.py replication/new-extracts`. A later upstream download may have a different raw digest. Compare the per-extract digests as well as source dates.

With committed platform evidence, `python scripts/summarize_v02.py` regenerates the cross-platform report. Run `python scripts/paper_v02.py` and `python scripts/figures_v02.py` before typesetting in the paper directory with `latexmk -pdf main.tex`. The browser review workflow runs the same instruments on Linux using Chromium, Firefox and WebKit.

## Reuse and attribution

The US extract and its adapted historical results are shared under CC BY-NC-SA 4.0. The combined v0.2 historical bundle is offered under those terms, with ECB source attribution applying to its fixing series. This includes the historical CSVs and JSON on both platforms. The figures, study and downloadable site credit the underlying JST authors and distinguish the annual series from the missing SPY vintage. [Dataset attribution, author citations and transformations](../../datasets/v02/README.md) · [JST reuse conditions](https://www.macrohistory.net/database/) · [License](https://creativecommons.org/licenses/by-nc-sa/4.0/).
