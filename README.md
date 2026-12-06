# superposition.

**Between two states.** An interactive investigation of quantum measurement, statistical identifiability and financial direction. The original *Quantum Two-Level Oscillation Model of Bull–Bear Market Regimes* was developed by Medhansh Verma at TJ Quantum Lab. The audit, extended research, software and manuscript were developed with AI assistance. [Original laboratory listing](https://qlab.sites.tjhsst.edu/projects/detail/135/).

From 5,340 saved SPY transitions, two observable quantities determine the fitted chain. Channels with different dephasing all fit the same one-step matrix exactly, yet give 13.36%, 28.07% and 55.37% Bull population after two unmeasured steps. The last result also equals the measured Markov chain. These are channel implications. Held-out ECB fixing directions gave log losses of 0.694225 for the instrument and 0.693857 for the HMM, with the paired interval spanning zero.

[Interactive laboratory](https://medhanshxverma.github.io/superposition/) · [Working paper PDF](paper/main.pdf) · [Source ledger](archive/ledger.json) · [Protocol](RESEARCH_PROTOCOL.md) · [Acceptance matrix](ACCEPTANCE.md)

## v0.4 model equivalence and fair optimization

A QR factor filter recovers the finite likelihood and preserves an exactly impossible outcome. Direct-gradient HMM fits reached stationarity more readily than ordinary EM on the development histories. On the strong instrument, fitted two-, three- and four-state HMMs had eight-symbol total variation errors of 0.2953, 0.1198 and 0.0362. The 50% baseline beat every fitted model on 180 fresh ETH directions. The adjusted instrument–HMM interval crossed zero.

[27-page paper](paper/main.pdf) · [Two-page mentor brief](paper/mentor-v04.pdf) · [Replication guide](docs/REPLICATION-V04.md) · [Evidence index](evidence/v04/README.md) · [Frozen design](PROTOCOL-V04.md)

## v0.3 numerical reproducibility

The 21-page working paper tracks a feasible history from the first rounded nonphysical state to the negative weight at observation 193. Direct population coordinates recover NLL 284.7109966913. The project reproduces the archived GBP optimization paths, compares gradient and finite-difference methods, and retains the effects of platform, parameterization and budget. Two new 2025 holdouts give adjusted intervals spanning zero. [v0.3 working paper](paper/v0.3.0.pdf) · [Mentor brief](docs/MENTOR-REVIEW-V03.md) · [Frozen design and dates](PROTOCOL-V03.md) · [Reproduce v0.3](evidence/v03/README.md) · [v0.2 paper](paper/v0.2.0.pdf) · [v0.1 paper](paper/v0.1.0.pdf).

## v0.2 scientific validation

The revised 16-page working paper compares nine models on two ECB fixing series and an annual US equity alternative. All three adjusted primary intervals include zero on macOS. On Linux the GBP interval favors the instrument over the HMM, while the fair coin beats both. At one partial-measurement setting the instrument won all six longer synthetic runs. Repeating the full grid on Linux changed six of 108 synthetic winners. The independent calculations reproduce the original split witness.

[Read the v0.2 paper](paper/v0.2.0.pdf) · [Eight-page v0.1 paper](paper/v0.1.0.pdf) · [Frozen design](PROTOCOL-V02.md) · [Raw data, rights and attribution](datasets/v02/README.md) · [Full v0.2 evidence and reproduction](evidence/v02/README.md)

## Reproduction

Use Python 3.10 and Node 26. Run commands from the repository root.

~~~sh
python3.10 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-lock.txt
python -m experiments.audit
python -m experiments.study
python -m experiments.advanced
python -m experiments.diagnostics
python -m pytest
node tests/browser-parity.mjs
python scripts/figures.py
python scripts/paper_tables.py
(cd paper && latexmk -pdf main.tex)
python scripts/paper_web.py
python scripts/build.py dist
python -m http.server 8080 -d dist
~~~

The static site can be built with standard-library Python alone using the committed evidence and paper. The laboratory computes lightweight experiments in browser JavaScript. Native Python fits run offline. The PDF build needs LaTeX and BibTeX. The deployment workflow checks the built site on a Linux runner before publishing. The independently usable quantum module requires only NumPy and SciPy.

## Research materials

- **archive** contains public-safe original notebook derivatives, their embedded figures, the rolling data and file hashes. The original vendor price snapshot is unavailable.
- **quantum** implements density matrices, analytical unitaries, Kraus sums, measurement, state metrics and continuous-time Lindblad evolution.
- **experiments** fits classical context chains, logistic regression, a two-state HMM and a five-parameter quantum instrument. A three-state study and rolling/expanding evaluations provide exploratory extensions.
- **evidence** includes per-origin forecasts, paired resampling draws, optimization traces, independent library fixtures and original-grid timing. Repeated data drawn from one seed provide limited evidence about other generators.
- **web** contains the static scientific instruments, local experiment notebook, two display themes and the interactive paper.
- **paper** contains the complete LaTeX manuscript, bibliography, data-driven tables and figures.

See DATA_MANIFEST.md and THIRD_PARTY_NOTICES.md for source terms and transformations. Project rights are described in LICENSE. Review the training exercises in STUDY_GUIDE.md before interpreting the figures as evidence about market prediction.

## Supplementary results

The short-pipeline notebook separately records 5,315 observations. The Colab counts supply the analytical reconstruction. Secondary seed replications on a partial generator favored the instrument on eight of eight seeds. On a classical HMM generator it scored better on two of eight. A post-protocol switching autoregression using past return magnitudes obtained an ECB one-step log loss of 0.692071. These experiments are exploratory. Run the following after the primary fit.

~~~sh
python -m experiments.robustness
python -m experiments.timeline
python -m experiments.performance
~~~

## Interface

![The Obsidian desktop laboratory](evidence/browser/home-1440-obsidian.png)

Open the instrument menu or press Ctrl/Cmd+K. Each laboratory has numeric controls and a numerical result. Save an experiment to compare configurations in the local notebook. The Split Experiment exposes the common one-step probabilities and different unobserved trajectories. The Observation Lab updates a posterior after each symbol. The Degeneracy Map evaluates the actual fitting loss. Financial instruments display recorded forecast scores, timeline filters, state definitions and paired uncertainty.

The supplementary three-level trajectories and classification summaries can be regenerated with `python -m experiments.qutrit_states` and `python scripts/metric_tables.py`. The independent ridge-solver check uses `PYTHONPATH=. python scripts/science_crosscheck.py`.

The 756-observation ECB rolling study can be regenerated with `python -m scripts.historical_windows`. Its forward-test periods and signed-damping block intervals are available in the Market Time Machine.
