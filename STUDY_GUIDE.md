# Rebuilding the research independently

Complete these exercises in a fresh directory. The references point to the released implementation for comparison after your own attempt. The assignments are open for Medhansh to complete. Worked results and interview prompts are in docs/SOLUTIONS.md and docs/INTERVIEW.md.

| Unit | Principle and derivation | Debugging exercise | Independent implementation |
| --- | --- | --- | --- |
| Complex linear algebra | The inner product conjugates the first ket. A pure density operator is ψψ†. Eigenvalues of a Hermitian density matrix are real and sum to one. Pauli matrices span all two-by-two Hermitian operators. Column-vectorizing AρB gives (Bᵀ⊗A)vec(ρ). | Replace conjugate transpose by transpose on (1,i)/√2. Which invariant fails? | Prepare that state, derive its Bloch vector, and rebuild the Lindblad superoperator with Kronecker products. See quantum/__init__.py. |
| Dynamics and phase | H²=k²I lets even and odd powers sum to cosine and sine. Unitarity preserves inner products. Relative phase changes the transverse Bloch vector. | Apply a Z-axis phase to a basis state and to a superposition. Which measurement reveals the change? | Implement both matrix exponential and closed-form propagation. Compare evolving |+y〉 with evolving |−y〉. |
| Open quantum systems | Kraus completeness preserves trace under cyclic permutation. Positive mixtures may lie inside the Bloch sphere. At zero coupling, relaxation obeys dz/dt=−(up+down)z+down−up. | Dephase both off-diagonal entries, then deliberately dephase only one. Check Hermiticity. | Implement both relaxation directions, test Choi positivity, and derive the stationary population. |
| Conditional probability | A two-state chain obeys π=πP. Filtering multiplies a prior by observation likelihood before normalization. The likelihood of a history is a product of these normalizers. | Sum the likelihood over all length-three histories. Check it equals one, including zero-probability branches. | Write a two-state HMM filter and a partial quantum instrument. Compare their four-step marginals against explicit enumeration. |
| Financial econometrics | Log changes telescope. A final fixing supplies one label, while a trailing trend uses a past window. A latent economic regime is a separate hypothesis. | Reverse the data order, then verify the chronological-boundary test detects it. | Fit training-only cutoffs and compare expanding with fixed-window validation. Publish the exact dates at which targets become observable. |
| Scientific computing | Roundoff accumulates across operations. A flat likelihood can have many minimizers. Independent formulations can share conventions yet expose indexing errors. | Reverse the operation order and locate the first parity fixture that fails. | Repeat the grid, analytical fit and numerical optimizer with recorded objective calls, CPU and wall time. |
| Uncertainty | Brier loss averages squared probability errors. Log loss averages negative log probability of the realized outcomes. Overlapping targets induce dependence. | Independently shuffle two loss series and explain why the paired interval changes. | Compare block lengths and run several independent generator seeds before generalizing recovery results. |

## Sixteen assignments

1. Count adjacent transitions and normalize rows. Decide how to handle a row with no outgoing observations.
2. Derive the stationary distribution, including the absorbing-chain boundaries.
3. Implement s(Ω,Δ,t) and test the removable singularity.
4. Construct a mixed density matrix with specified Bloch length and direction.
5. Simulate unitary evolution and compare with Rabi oscillations.
6. Implement the original dephasing map and derive its phase-flip mixture.
7. Implement both Kraus operators for Bear-to-Bull damping.
8. Derive Q from two basis inputs and invert the two off-diagonal entries.
9. Prove why the one-step objective is constant across γ. Compute a profile plot.
10. Prove observed Markov equivalence. Enumerate a three-observation history as a check.
11. Implement the binary measurement operators and test η=0 and η=1.
12. Filter an editable history and accumulate its log likelihood, including an impossible history.
13. Fit a frequency and order-two classical model with train-only smoothing.
14. Run chronological evaluation with horizons 1 and 5. Give the first and last evaluated target explicitly.
15. Recalculate Brier and log loss from the saved per-origin CSV. Explain how deterministic misses are scored.
16. Reproduce Figure 1 from the saved counts and generate a second version for reverse damping. Explain what can and cannot be compared across the two.

Start with archive/README.md. Work through quantum/__init__.py, experiments/models.py, experiments/study.py and scripts/figures.py in that order. Use tests/test_quantum.py and tests/test_study.py as assertions for your independent implementation.
