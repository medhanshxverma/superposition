# Acceptance matrix • Superposition v0.4

| Check | Recorded result |
| --- | --- |
| Historical design and rights | Protocol e4547e2 preceded acquisition. Source response and 3,103 daily ETH observations are archived with attribution and checksums. Official C Fund access returned 403. |
| Optimization | EM, safeguarded SQUAREM and bounded gradient likelihood share two literal starts and a pass-count cap per start. Two elapsed-time checkpoints, gradients, expected occupancy and label reversal are retained. Four-state ordinary EM used the entire larger budget on both development sequences and starts. |
| Numerical positivity | Seven histories, 8,192-step coherent case, exact impossibility and finite rare event. The QR factor and direct populations reproduce 284.7109966913. Dense reference cannot normalize a zero-weight outcome. |
| Observable laws | Exact six-symbol population targets, disjoint longer word lengths, a conditional-history diagnostic, singular values, exact projective and symmetry tests. Finite-horizon errors are conditional on the realized fits. |
| Controlled recovery | 32 new streams with known oracles, chronological holdouts, actual stop reasons, sample-size and start sensitivity. |
| Historical result | 180 matched targets. Coin baseline best. HMM 2 selected by validation. Adjusted block-20 interval includes zero. |
| Platform and browser checks | 62 tests passed on each platform. macOS reported 23 warnings in older tests. Linux reran all v0.4 experiments and QuTiP/Qiskit checks. Chromium, Firefox and WebKit exercised the new controls at 390 and 1280 px. |
| Review package | Revised paper, two-page mentor brief, replication guide, source, dated historical derivative and per-fit evidence. Historical tagged releases and manuscripts retained. |

[Evidence and execution records](evidence/v04/README.md) · [Independent replication guide](docs/REPLICATION-V04.md).

# Acceptance matrix • Superposition v0.3

| Check | Observed result and limit |
| --- | --- |
| Numerical defect | Red-to-green test reproduces the 240-symbol boundary input. Both native and uncompiled old loops reach infinity. Observations 43 and 193 distinguish the first unphysical state from its eventual negative weight. |
| Numerical correction | Explicit two-population map, zero arbitrary probability floors. Randomized and physical-boundary comparisons use an independent complex density reference. Exact impossible histories retain infinite loss. |
| Likelihood derivative | Scaled reverse recursion with complex-step map derivatives. Centered and inward density differences checked, including a large finite-step error independently resolved at 75 digits. |
| Optimization | Four starts, fixed matrices, identical parameter vectors, two bounded solvers, shorter budgets and logit coordinates. Recorded gradients, termination, validation scores, evaluations and accepted iterates in each review.json. |
| Classical comparison | Orders 1/3/5 with validation-selected smoothing, binary HMMs with 2/3/4 hidden states, fair coin and frequency. Extensive EM iteration-cap hits are preserved. Larger-budget study uses training and validation only. |
| Synthetic evidence | 216 distinct streams, three sample lengths, nine generators, oracle probability and parameter errors. The matched-start runs differ in one winner label. |
| Fresh historical evidence | Protocol frozen at a366a27 before acquisition. 248 Treasury and 364 BTC matched 2025 targets. Adjusted intervals span zero on both platforms. |
| Interface and review | Observable GBP optimization paths, conditional likelihood profiles, numerical failure replay, and cross-platform fresh model comparisons. The review brief identifies limitations of the positivity argument, parameter recovery and computational budgets. |
| Preservation | v0.1 and v0.2 evidence, release tags and paper PDFs retained. Legacy likelihood explicitly available for historical replay. |

[Raw results and replay instructions](evidence/v03/README.md) · [Mentor review brief](docs/MENTOR-REVIEW-V03.md).

## Acceptance matrix • Superposition v0.2

| Requested check | Verified evidence and remaining limits |
| --- | --- |
| Original release | Git tag v0.1.0, archived working paper and source ledger. The reconstruction still uses the original counts. |
| Historical design | Frozen commit e10db84 precedes acquisition and scoring. Two ECB series and one JST annual total-return series have dated, hashed extracts. Daily ETF redistribution rights and original SPY vintage remain unresolved. |
| Matched evaluation | Nine models including a fair coin. Six target configurations and three horizons per configuration. The 55-test suite passed on both platforms, including replay of every score and interval from stored matched rows. |
| Uncertainty | Three block lengths per task, 1,000 draws per length and Bonferroni-adjusted percentile endpoints for the three primary contrasts. All adjusted primary intervals span zero on macOS. The Linux GBP interval falls below zero. |
| Synthetic recovery | Nine mechanisms, six seeds and two sample lengths. Oracle errors, all four optimizer starts, success flags and an independent Linux rerun are retained. Six winner reversals across operating systems. |
| Mathematical audit | 240 conditional forecasts from explicit complex-matrix branches. Projective powers, detuning reflection, mass conservation, QuTiP and Qiskit checks. |
| Numerical warnings | Bounded matmul reproduced macOS warnings at two matrix sizes, agreeing exactly with the scalar reference. OpenBLAS did not reproduce those warnings. BLAS root cause remains open. A separate finite-difference failure was traced to a feasible zero-coupling trial. All final instrument fits were checked in density coordinates on both platforms. |
| Research interface | Split step table, exact resonant companion, observation horizon and matched historical/uncertainty selectors. Linux Chromium, Firefox and WebKit on phone and desktop viewport sizes. |
| Manuscript and credit | 16-page mentor-review paper, HTML MathML edition and original eight-page PDF. Established theory, project-specific calculations and AI-assisted follow-up identified separately. |

[Raw evidence and platforms](evidence/v02/README.md) · [Frozen protocol](PROTOCOL-V02.md) · [Working paper](paper/main.pdf)

## Acceptance matrix • Superposition 0.1

Verified means an artifact or behavior was inspected or executed. Implemented identifies an available function with a narrower verification scope. Partial flags a limitation in the requested coverage. Deployment/release state can be checked from the repository's Pages workflow and release assets.

| No. | Deliverable | State and evidence |
| ---: | --- | --- |
| 1 | Cleaned original archive | Verified. Both notebooks, 13-row CSV, blank standalone PNGs and extracted embedded plots under archive/recorded. Private full inputs held separately. |
| 2 | Original provenance | Verified. SHA-256 ledger, cell-level evidence and distinct 5,315 / 5,341 samples. |
| 3 | Mathematical audit | Verified against source cells. Threshold, split overlap, data vintage, objective and propagation in paper/main.tex and archive/README.md. |
| 4 | Analytical construction | Verified forward, reverse and full-reset branches. |
| 5 | Identifiability | Verified inverse, equivalent Hamiltonian families, numerical rank and flat dephasing profile. Finite-sample intervals for unidentifiable coordinates are undefined. |
| 6 | Classical equivalence | Verified rank-one reset proof, matrix powers and counterexample at step two. |
| 7 | Two-level library | Verified with independent SciPy, Bloch, Qiskit and QuTiP fixtures. |
| 8 | Noise channels | Verified Kraus completeness, positivity and measured probabilities. |
| 9 | Continuous-time model | Verified Lindblad generator, exponentiation, independent ODE, stationary solution and QuTiP integration. |
| 10 | Partial observation | Verified normalized posterior, zero-probability outcome, partial-strength histories, trace likelihood and h-step marginalization. |
| 11 | Classical Markov | Verified order-one and two, contextual horizon propagation and frequency/majority/persistence/logistic baselines. |
| 12 | Hidden classical models | Executed two-state and three-state HMM fits and a secondary switching autoregression. |
| 13 | Synthetic datasets | Verified eight primary mechanisms and per-symbol oracle probabilities. |
| 14 | Synthetic recovery | Executed primary comparison plus eight seeds each for partial and HMM mechanisms. |
| 15 | Historical evidence | Verified ECB direction study. Exact original SPY raw vintage blocked by absent input. No additional equity series claimed. |
| 16 | Chronological pipeline | Verified disjoint periods, prefix filtering, purged test origins, rolling/expanding folds and frozen configurations. |
| 17 | Statistical uncertainty | Executed paired moving-block resampling and length sensitivity. Generalization across instruments is unverified. |
| 18 | QuTiP | Verified simultaneous continuous dynamics and separate matched discrete channel fixture. |
| 19 | Qiskit | Verified density matrix, rotations, noise and eight gate fixtures on a simulator. |
| 20 | Three-state extension | Executed matched Markov, HMM and constrained qutrit fits. Separate valid three-level trajectory fixtures. |
| 21 | OrderFlow adapter | Verified pinned headless run, scenario, seed, intervention event and execution-price sequence. Causal detection accuracy is unestablished. |
| 22 | Branding | Implemented original mark, favicon, local fonts, theme variants and social image. |
| 23 | Obsidian and Quartz | Verified by real Chromium screenshots in both themes. |
| 24 | Typography | Verified WOFF2 font identities and bundled OFL notices. |
| 25 | Homepage | Verified interactive sphere, slider, play/pause, reset, provenance and research links. |
| 26 | Quantum State Lab | Verified route, Bloch engine, pure/mixed preparation, drive, damping, numerical density and entropy readouts. |
| 27 | Split Experiment | Verified two spheres, common Q, measurement mode, time scrubber, exact analytical counts fixture. |
| 28 | Observation Lab | Verified editable binary observations, append, normalized prior/evolved/posterior and likelihood. |
| 29 | Phase Chamber | Implemented relative-phase preparations and numerical trajectories. |
| 30 | Decoherence Chamber | Implemented relaxation, dephasing, readout spacing and continuous/discrete comparison. |
| 31 | Degeneracy Map | Implemented loss surface, exact-fit contour points, flat likelihood values, point selection and transfer to Split. |
| 32 | Optimizer Observatory | Verified recorded bounded search trace and original-grid/runtime table. |
| 33 | Probability Ensemble | Implemented structural family envelope over dephasing. |
| 34 | Tomography | Implemented seeded X/Y/Z sampling, projected least squares and Z-only completion. |
| 35 | Circuit Foundry | Implemented eight gates, seeded shots and Qiskit cross-runtime fixtures. |
| 36 | Regime Engine | Implemented ECB and simulator price views, state definitions, empirical transitions and filters. |
| 37 | Regime Timeline | Implemented selectable time, filtered historical states, signed changes and split labels. |
| 38 | Forecast Observatory | Verified eight models on matched targets and horizons, calibration counts, confusion matrices and forecast downloads. |
| 39 | Uncertainty Microscope | Implemented paired block-length comparison and ordered bootstrap draws. |
| 40 | Beyond Two States | Implemented three-state transition matrices, scores, three-level populations and density matrix. |
| 41 | Market Time Machine | Implemented saved SPY rolling fits and selectable corrected ECB/OrderFlow windows. Historical SPY forecast path unavailable. |
| 42 | Numerical Engine Room | Implemented recorded fits, scientific library errors and five timing batches per method. |
| 43 | Research Archive | Verified downloadable original derivatives, surviving figure and ledger. |
| 44 | Research Notebook | Verified local save/restore and JSON, CSV, SVG and Markdown downloads. Comparison available when at least two records exist. |
| 45 | Working paper PDF | Compiled and visually inspected. |
| 46 | LaTeX source | Verified compilation with included figures, tables and bibliography. |
| 47 | Interactive paper | Generated full HTML with MathML, contents, linked instruments and PDF. |
| 48 | Bibliography | Verified primary research metadata and official numerical/data sources. |
| 49 | Figures | Verified data-driven Python figures and notebook originals. |
| 50 | Raw permitted evidence | Verified synthetic sequences, ECB extract, simulator trade ticks and per-origin predictions. |
| 51 | Mathematical test report | Verified tests/test_quantum.py, tests/test_advanced.py, evidence/tests.txt. |
| 52 | Statistical validation report | Verified primary results, supplementary tables, boundary test and solver cross-check. |
| 53 | Performance | Executed native timing and repeated mobile Lighthouse runs. Timing claims limited to measured environments. |
| 54 | Browser report | Verified Linux Chromium interactions, exports, navigation, widths and direct assets; see evidence/browser. |
| 55 | Accessibility | Partial coverage. Automated WCAG-related checks, keyboard controls, focus and numerical alternatives. Full assistive-technology conformance unverified. |
| 56 | Desktop screenshots | Verified actual Linux browser captures. |
| 57 | Mobile screenshots | Verified narrow viewport emulation. No physical handset test claimed. |
| 58 | Developer study guide | Implemented six topic units plus uncertainty, with derivations and debugging prompts. |
| 59 | Independent exercises | Provided sixteen assignments; learner completion unverified. |
| 60 | Worked solutions | Available separately in docs/SOLUTIONS.md. |
| 61 | Interview guide | Available in docs/INTERVIEW.md with contribution boundaries. |
| 62 | README | Implemented setup, reproduction, evidence, screenshot, results and limitations. |
| 63 | Public repository | Verified medhanshxverma/superposition. |
| 64 | Public deployment | Verified GitHub Pages and Linux deployment workflow. |
| 65 | Versioned source archive | Produced from tagged Git tree in the public release. |
| 66 | Versioned site archive | Built with scripts/build.py and packaged separately. |
| 67 | Checksums | SHA256SUMS.txt accompanies the versioned release assets. |
| 68 | Portfolio integration | Tracked separately in the portfolio repository and release handoff. |
| 69 | Résumé suggestions | Provided for review in docs/RESUME-SUGGESTIONS.md. |
| 70 | Final acceptance and limitations | This matrix, docs/VALIDATION.md and docs/DATA-AND-MODEL-LIMITATIONS.md. |
