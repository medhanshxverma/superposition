# Scoring and model complexity

All prediction files have origin index, horizon, actual symbol and the probability of symbol zero under every model. The test target index is origin plus horizon. Brier score averages squared error against the indicator of zero. Log loss uses the natural log of the probability assigned to the observed symbol. A deterministic incorrect prediction has infinite log loss. The transition objective instead sums squared residuals over four cells, with equal weight per cell.

The confusion matrix orders actual then predicted symbols (0,1). Threshold at P(0)≥.5. Reliability bins are ten equal-width intervals; the final interval includes 1. Empty bins are omitted. Balanced accuracy takes the mean of the two row recalls when both exist. Macro F1 takes the mean of classwise harmonic precision/recall. These discrete summaries discard probabilistic calibration.

| Model | Nominal learned parameters | Training and identification |
| --- | ---: | --- |
| Frequency | 1 | Symmetric half-count smoothing; one observed probability. |
| Majority | 1 learned decision | Threshold training counts; predictive rule has one bit, deterministic. |
| Persistence | 0 | Last observed symbol. |
| Markov 1 / 2 | 2 / 4 | One conditional probability per context, half-count smoothing. No data in a context leaves the prior estimate. |
| Logistic | 3 | Intercept and two lag coefficients; L2 penalty C=1. Four context probabilities obey an additive logit relation. |
| Binary HMM | 4 | Two hidden transition and two emission probabilities; initial distribution fixed. Hidden labels may exchange, boundary degeneracy remains. |
| Instrument | 5 | Ω, Δ, γ, p, η with mixed initial state. Signs and singular measurement limits limit identifiability. |
| Updated rolling Markov | 2 per window | Window selected on validation in a supplemental analysis. |
| Switching autoregression | 8 | Two transition probabilities, two AR coefficients, means and scales. Uses the richer information in observed return magnitudes. |
| Ternary Markov / HMM | 6 / 12 | Two free probabilities per row in each stochastic matrix, uniform HMM initialization. |
| Projective qutrit | 4 | Two real couplings, symmetric detuning and one relaxation parameter. Its measured transition matrix has symmetries and constrained entries. |

Runs, parameters, convergence, train negative log likelihood, validation score and timing for both numerical starts are in evidence/study.json. Bounded optimization does not certify global identification. A subsequent stationary bootstrap or repeated-instrument study would address different uncertainty than the displayed moving-block intervals.
