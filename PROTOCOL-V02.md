# Frozen evaluation design • version 0.2

Frozen before downloading new observations or scoring a new holdout. This is a retrospective exploratory study. The public commit records the order of operations.

## Inputs and date boundaries

- ECB GBP and JPY per EUR reference fixings, 2004-01-01 through 2024-12-31. Use the first fixing for context. Training ends 2016-12-31, validation ends 2020-12-31, test ends 2024-12-31. No interpolation.
- US broad equity alternative: JST R6 United States nominal annual total equity returns (equity_tr), 1872–2015 inclusive. Training ends 1959, validation ends 1985, test ends 2015. Retain native annual frequency. Missing data cause a series to be reported separately or curtailed to a contiguous segment, never joined across an interior gap.
- SPY, QQQ and IWM daily adjusted observations require a documented research/release grant for the chosen source. Do not substitute downloaded ETF prices for the v0.1 archive. Preserve the prior USD/EUR study untouched.

Primary observable is the sign of the return (zero belongs to up). Secondary definition is sign of the accumulated last five log changes (five years for annual observations, five fixings for FX). Use log(1+total return) for equity. Exclude incomplete trailing labels. Forecast the future label, holding the definition fixed across competitors. The overlapping trailing target at short horizons contains information known at the origin; interpret such scores separately.

## Scoring

One primary comparison per series: instrument minus binary HMM mean one-step natural log loss on the sign task. Secondary horizons 5 and 20 observations for FX, 2 and 5 for equity. Report Brier and log loss for a fixed 50%, historical frequency, majority, persistence, first- and second-order Markov, ridge logistic, HMM and instrument. All nine consume the same binary history and are scored on exactly the same origin/target pairs within each task. No lookahead or refitting on the final block. Both origin and target must be in the test period. Preserve infinite losses for deterministic misses. Do not pool currencies or mix years and fixings.

For each latent family use the two v0.1 starts plus two interior draws from a deterministic RNG (seed 20202). Use v0.1 parameter bounds and L-BFGS-B with up to 150 iterations. Select the finite fit with the lowest validation NLL among converged candidates; if none converged, disclose fallback to the best finite candidate. Record all starts, failure messages, training and validation loss, counts and parameter vectors. Identical final states may have very different parameter representatives.

Use paired moving-block resampling over chronological per-origin instrument/HMM loss differences, 1000 draws, seed 20202. FX block sizes 5, 20, 60; annual 2, 4, 8. Primary descriptive intervals use 20 and 4 respectively. Display 95% intervals plus Bonferroni percentile sensitivity for the three primary comparisons. Bootstrap inference assumes approximate local stationarity; overlapping targets, common EUR exposure and the small annual test reduce interpretability. No formal dominance declaration from the secondary grid.

## Controlled recovery

Cross sample lengths 400 and 1200 with six seeds (2101–2106) for each generator: fair IID; asymmetric first-order Markov; classical two-state HMM with persistent versus rapidly mixing hidden states; quantum instrument at η=0, .35, .70 and 1 (Ω=.73, Δ=−.24, γ=.13, p=.12); and alternating 100-observation blocks of up probabilities .3/.7. Use chronological 60/20/20 splits, the same four starts and matched origins. Report both paired model scores and conditional-probability errors versus the true one-step oracle. Distinguish statistical discrimination on finite realizations from structural differences. Record signs, ranges and seed-level results; six draws do not establish power. No adaptive seed selection.

## Verification

Use explicitly enumerated history probabilities and separate density-matrix implementations. Isolate warning-triggering operations on macOS and Linux, compare finite outputs to scalar references, and retain actual discrepancies. Run QuTiP, Qiskit, numerical fixtures and browser parity. Verify the five research views on Linux Chromium, Firefox and WebKit. Preserve v0.1 evidence, paper and Git tag. Report all departures from this plan.
