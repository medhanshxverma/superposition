# superposition.

**Between two states.** An interactive investigation of quantum measurement, statistical identifiability and financial direction. The original *Quantum Two-Level Oscillation Model of Bull–Bear Market Regimes* was developed by Medhansh Verma at TJ Quantum Lab. The audit, extended research, software and manuscript were developed with AI assistance. [Original laboratory listing](https://qlab.sites.tjhsst.edu/projects/detail/135/).

From 5,340 saved SPY transitions, two observable quantities determine the fitted chain. Channels with different dephasing all fit the same one-step matrix exactly, yet give 13.36%, 28.07% and 55.37% Bull population after two unmeasured steps. The last result also equals the measured Markov chain. These are channel implications. Held-out ECB fixing directions gave log losses of 0.694225 for the instrument and 0.693857 for the HMM, with the paired interval spanning zero.

[Interactive laboratory](https://medhanshxverma.github.io/superposition/) · [Working paper PDF](paper/main.pdf) · [Source ledger](archive/ledger.json) · [Protocol](RESEARCH_PROTOCOL.md) · [Acceptance matrix](ACCEPTANCE.md)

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
