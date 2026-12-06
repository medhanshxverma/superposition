# Rebuilding the research independently

## Rebuild the v0.4 arguments

1. Write out the six-symbol word matrix indexed by three-symbol prefixes and suffixes. Factor it through the internal predictive state. Explain why an upper bound on rank is insufficient to construct a nonnegative HMM.
2. Derive the zero-weight branch rule for a block of Kraus-updated factors. Use the rare and impossible reset cases to distinguish a tiny positive mass from a mathematically zero event.
3. Select BTC, four states and the second initialization in the budget comparison. Relate the minimum transition and emission probabilities to expected transition counts. Compare validation after 64 passes with validation after the final accepted step.
4. Take the first ETH prediction row. Compute both proper scores and repeat for all 180 observations. Explain why block 20 yields different sign conclusions at 95% and 97.5%.
5. Compare the short and long weak-generator fits. Use the variation in measurement strength and the variation in oracle MAE to distinguish parameter recovery from predictive recovery.

[Replication guide](docs/REPLICATION-V04.md) · [Mentor brief](paper/mentor-v04.pdf).

## Developer study guide for v0.3

1. Replay the failing 240-symbol word with legacy_instrument and sequential_nll. Explain why the coordinate z may exceed one even while every outcome has positive theoretical probability. Compare observations 43 and 193 in the Numerical Engine Room.
2. Trace one step through outcome_maps in experiments/population.py. Row 0 and row 1 store actual weighted populations. Show that their sum is the branch mass and recover the scalar update at zero coupling.
3. Differentiate the product of four unnormalized branch maps on paper. Compare the result with forward_backward and the complex-step derivatives of the two small maps. Use the archived finite-step failure to explain why inward finite differences need a step-size check.
4. Compare Archived FD and FD identical start in Optimizer Observatory. Inspect both the gradient norm at the solution and the validation score. Explain how an identical objective at the start can coexist with different local search trajectories.
5. Run the forward/backward HMM path-enumeration test. Count free transition and emission parameters. Inspect how many fits reached the cap and compare validation-only budget results before interpreting synthetic winner counts.
6. Choose one 2025 forecast row on each instrument. Reconstruct log loss from the recorded symbol and probability. Run the report script to replay the complete paired bootstrap. Discuss why results on these two series alone cannot establish profitable forecasts.

[Reproduction commands](evidence/v03/README.md) · [Review questions](docs/MENTOR-REVIEW-V03.md).

## Exercises for the mentor review

1. Begin with the split witness. Set intermediate readout to every step. Explain why the posterior after an observed symbol removes the previous transverse history and the population paths agree.
2. On the Degeneracy Map, choose nonzero detuning. Compare the selected point to its zero-detuning companion. Derive the common flip probability and say which information a one-step count discards.
3. In the Observation Lab, set strength to zero and change the history. Then choose partial strength and horizon four. Compare readings when intermediate outcomes are summed and when only the last step is measured.
4. Open Forecast Observatory, select annual equity, first horizon and sign window one. Recompute the coin's scores and check whether frequency beats either latent family on the 29 targets.
5. Open the equity primary task in Uncertainty Microscope. Explain how block lengths two and four give different ordinary inferences, then read the adjusted interval. Explain which three comparisons it covers.
6. In the seed figure, follow the six long paths at strength 0.70 and the six projective paths. Describe recovery against the oracle, then compare the alternating seed 2105 across operating systems. Explain the limitations of counting wins.

[Paper](paper/main.pdf) · [Machine-readable results](evidence/v02/README.md)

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
