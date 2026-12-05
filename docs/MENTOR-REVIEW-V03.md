# Superposition • academic mentor review brief

Medhansh Verma developed the original two-level financial direction project at TJ Quantum Lab. The later numerical audit, source code, comparative experiments and manuscript were developed with AI assistance. The 21-page working paper is a draft for academic review. Sections 15–19 contain the v0.3 work.

**What reproduces.** On a physically feasible 240-symbol sequence, a rounded trace/Bloch state crossed the positive-state boundary at observation 43. Its first negative branch weight appeared at step 193. Carrying both populations directly gave training NLL 284.7109966913. Density matrices, high-precision arithmetic and a second execution environment agree. The underlying physical model and measurement probabilities did not change.

**What remains sensitive.** We reproduced the macOS and Linux GBP fits. On matched input matrices the finite-difference scores agreed. Locally reconstituting matrices changed the scores and the search path. Tight L-BFGS-B using a differentiated likelihood chose the same GBP start, yet one of 216 synthetic winner labels still reversed across systems. The new 2025 BTC and Treasury contrasts both have adjusted intervals spanning zero. The 120-iteration cap constrained every four-state HMM, with consequences for comparisons of model flexibility.

**Three questions for review**

1. Is a population-coordinate density update sufficient near pure coherent states over long sequences, or would a square-root filter provide a stronger all-path positivity guarantee? The current proof and fixture isolate a diagonal boundary.
2. Which invariant of the predictive law would make parameter recovery meaningful after quotienting the detuning symmetry and handling approximate equivalence near weak and projective measurements?
3. How should the computational budget for EM and bounded gradient methods be matched in a future independently frozen study? Training and validation budget diagnostics are available separately from held-out losses.

[Revised paper](../paper/main.pdf) · [Prespecified protocol](../PROTOCOL-V03.md) · [Raw numerical evidence](../evidence/v03/README.md)
