# Validation scope

The density-matrix library uses binary64 complex arithmetic. The affine filter and browser engine carry real Pauli coordinates. Numerical fixtures compare the entire state, including the sign of its imaginary off-diagonal. QuTiP integrates matched simultaneous Lindblad rates. Qiskit constructs a unitary as basis rotations and a Z rotation followed by explicit channel operations. Eight circuit-gate fixtures check axes and sign against Qiskit.

The mathematical tests exercise trace, Hermiticity, positivity, purity, Born normalization, Kraus completeness, Choi spectra, forward and reverse damping, zero Hamiltonian, projective reset, partial measurement, likelihood and multiple horizon forecasts. Validation rejects impossible outcomes and invalid states. Small negative eigenvalues at floating-point tolerance are treated as numerical zeros when evaluating the entropy. Discrete and continuous solvers have different error tolerances (typically 1e-12 and 1e-8 respectively). Detailed maxima appear in evidence/audit.json.

A test perturbing future observations exposed wraparound at the very first context index of the two-lag forecast vector. Replacing the rolled value with a fixed initial symbol removed it. No reported held-out origin used index zero. The fixture remains in tests/test_study.py. All scores can be reconstructed from published per-origin files.

The first Linux browser run passed the instrument and export checks, then stopped because axe required an explicit browser context. The harness now creates that context. Browser evidence is from a real Linux Chromium runner. Desktop and mobile screenshots use viewport emulation, without representing physical device testing.

Repeated unitary timing includes five batches of 300 calls per implementation on an Apple M5. See evidence/performance.json for every observation and the warmup policy. The original exhaustive-grid benchmark reports its entire per-process RSS high-water mark in bytes on Darwin; RSS is shared across methods in that run and cannot be allocated to a particular fit.

A second provenance check found 5,315 signed observations in the short pipeline versus 5,341 in Colab. The research archive distinguishes their different count matrices, losses and notebook cells. The test of the analytical inverse uses the latter count matrix.

On this arm64 NumPy installation some BLAS-backed multiplications emitted overflow/invalid/divide status warnings even for bounded inputs and finite outputs. A separate grouped binomial ridge objective evaluated using scalar context counts and explicit derivatives reproduced the four fitted context probabilities to within 0.00035 on every dataset (ECB maximum 0.0000074). evidence/solver-check.json retains the discrepancies. The warning-bearing run is identified in evidence/tests.txt. The synthetic mechanism and the numerical tests also check the output probabilities and normalization.

The one-step inverse uses min(a,b) + (1−max(a,b)) as the numerically stable form of 1−p. This prevents an admissible corner such as a=.2,b=1 from producing an arcsine argument just above one. Forward, reversed and nearly fully damped boundary fixtures are retained.

The historical rolling-window supplement fits 756 ECB return labels and tests the frozen matrix on the next nonoverlapping block of up to 126 labels. The first forecast conditions on the final known training label. A length-20 moving-block bootstrap resamples transition pairs, avoiding fabricated transitions at resampled block boundaries. Its percentile intervals describe signed b−a and retain uncertainty about direction. Run python -m scripts.historical_windows for evidence/historical-windows.json.

The release UI was also exercised at 320, 390, 768, 1280, 1440 and 1920 pixels in both themes. The evidence artifact preserves the axes, menus, notebook export behavior and any accessibility findings from the tested routes. The compiled paper and its MathML version are independently downloadable.
