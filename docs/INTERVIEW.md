# Technical interview guide

## v0.4 mentor questions

- Why did four-state EM stop? Demonstrate a cap hit and compare its gradient, occupancy and validation with the direct optimizer on the same start.
- How can an exact-law HMM fit and a sampled-sequence fit answer different questions? Use the strong-generator eight-symbol probabilities and the finite-sample oracle MAE.
- What did the fresh financial test show? Compute the 50% score, the selected HMM loss and the sign of the paired instrument difference from the ETH file.

## Questions from the v0.2 evaluation

| Question | Evidence to demonstrate |
| --- | --- |
| Why use annual US returns? | The original SPY vintage was missing. JST R6 provided explicit academic sharing terms. Describe what is lost when the horizon changes from a trading day to a year. |
| Can you reproduce a matched comparison? | Use one CSV row to compute a log loss, verify the common target and show how the 50% baseline gives 0.693147 nats. |
| What happened on actual markets? | The GBP fair coin beat every fitted model. JPY latent scores were nearly tied. Equity favored the HMM over the instrument by 0.02409 nats, with only 29 targets. All three adjusted intervals included zero on macOS. Linux favored the instrument over the HMM on GBP, where the coin still won. |
| What did Linux change? | The exact split witness agreed. Six of 108 synthetic winners changed, including the alternating generator at length 400 and seed 2105. Explain the distinction between an operator identity and a fitted optimum. |
| Which result is specific to this work? | Use the archived transition counts to reconstruct the split. Credit the instrument and hidden quantum Markov model literature for the general framework. Describe the original school work and later AI assistance in your own words. |

| Discussion | An answer you can demonstrate |
| --- | --- |
| What was yours? | Show the Q Lab listing, original notebooks and recorded integer counts. Describe your original question, then identify the AI-assisted implementation and later extensions. Explain which exercises you personally completed. |
| What does a mixed state change? | A pure qubit has unit Bloch length. A mixed state's eigenvalues are (1±length)/2. Show how stored coherence changes after dephasing. |
| Why is a fitted γ meaningless here? | Differentiate the measured one-step matrix with respect to γ. Its derivative vanishes identically. Demonstrate that no increase in one-step data removes this degeneracy. |
| Why can different Hamiltonians fit? | Construct detunings and couplings with the same s. At resonance, periodicity alone supplies infinitely many representatives unless parameter bounds select one. |
| When does a classical chain suffice? | Specify fixed channel, fixed rank-one basis, and complete measurement. Prove the posterior reset and then sum over intermediate observations. |
| How do you check a channel? | Test Kraus completeness, Choi positivity, and density invariants, then compare independent implementations. Passing a finite fixture set cannot prove every code path. |
| How does a weak observation carry memory? | Work through MⱼρMⱼ†/Tr(…). At η between zero and one the posterior can retain transverse components. Demonstrate histories ending in the same symbol with different posteriors. |
| What is the h-step forecast? | Apply the sum of outcome maps h−1 times before applying the terminal outcome map. Explain the difference between marginalization and skipping measurement. |
| How did you handle leakage? | Show a specific origin in the prediction CSV. Identify the last visible symbol, the target index and when the parameters froze. Sum per-origin scores independently. |
| Which baseline matters? | Compare the instrument with HMM, order-two chain and regularized logistic regression on identical origins. HMM label permutations alter latent names while leaving forecasts unchanged. |
| Why did the higher-dimensional model lose? | Discuss nonidentifiability, limited data, calibration and model misspecification. Numerical convergence does not remove statistical uncertainty. |
| What did the performance comparison establish? | The original grid executes 170,100 objective calls. Two identified combinations admit an analytical inverse. Timings describe one measured implementation on one machine. |
| What was the strongest result? | Derive the two-step split from identical one-step statistics. Distinguish evidence about model structure from the inconclusive ECB forecast evaluation. |
| How would you test generalization? | Freeze a second instrument, comparison, horizon, block rule and time period before evaluation. Use repeated seeds for synthetic recovery, and track the full distribution of paired scores. |

Quantitative research interviews can start with scoring and identification; scientific computing interviews with parity and tolerances; quantum software interviews with Kraus completeness and readout. For software engineering, explain how a static frontend shares numerical fixtures with a separately executable reference engine.
