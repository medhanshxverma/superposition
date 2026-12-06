# v0.4 evidence index

Each platform directory contains the same experiments with independently recomputed fits. Raw probabilities are stored at full precision. The Linux run includes the older QuTiP, Qiskit and JavaScript parity suite. The branch protocol commit is e4547e2. [Frozen design](../../PROTOCOL-V04.md) · [Independent replication guide](../../docs/REPLICATION-V04.md).

| File | Inspect |
| --- | --- |
| ETH.json and predictions-ETH.csv | Validation ranking, every fitted candidate, common target dates, all nine forecasts, Brier/log loss and all paired bootstrap intervals |
| development.json | Additional BTC and Treasury training/validation runs up to 4,096 passes per start. Each accepted curve contains at most 32 sampled points including both endpoints. Checkpoints were computed before decimation. |
| factor.json | Seven specified histories, finite and impossible branch results, numerical eigenvalues, elapsed times and interior derivative checks |
| recovery.json | Independent 40404 seed streams, both sample sizes, all starts, predictive and parameter dispersion, and oracle comparisons |
| projection.json | Exploratory fits to exact six-symbol distributions, including solver messages, all starts and eight-horizon TV errors, conditional spread, and singular values |
| comparison.json | Recomputed score consistency, selection changes and numerical discrepancies across systems |
| browsers.json | Chromium, Firefox and WebKit at 390 and 1280 px on Linux, including the four new evidence views |

A finite word comparison uses the uniform initial condition specific to its model. Geometric proximity between fitted hidden parameters does not define predictive equivalence. The test retains an exact classical projective representation with the correct first-symbol distribution.

The first Linux CI attempt exposed an indexing mistake in the new projective **test fixture**. Correcting the outcome-map indexing made the independently constructed classical chain test pass. The numerical kernels and frozen historical specification were unchanged by this fix. macOS emitted 23 warnings in the full legacy regression suite. The v0.4 finite-sample study completed with runtime warnings treated as errors after replacing a BLAS word-tree reduction. Comparing both reductions across all 32 saved runs and their five laws changed four-symbol probabilities by at most 1.11e-16. Direct-gradient fits can reach different stationary points across platforms. On the short persistent-HMM stream, replicate 3, the four-state HMM test NLL differed by 0.01985.

[Linux numerical execution](https://github.com/medhanshxverma/superposition/actions/runs/47586868632) · [Cross-browser execution](https://github.com/medhanshxverma/superposition/actions/runs/47586959964)
