# What one day of transitions can identify

At TJ Quantum Lab, Medhansh Verma asked whether a two-level oscillation model could reproduce transitions between positive and negative SPY return days. The original notebook searched 170,100 parameter settings. It recorded a small fitting error, and an even smaller one-step test matrix error for a model trained on matrix powers than for the original Markov baseline.

The follow-up audit started with the integer counts. Subtracting the two off-diagonal transition probabilities identifies the directional damping probability. Dividing the smaller transition probability by the surviving mass identifies a unitary flip probability. Dephasing remains invisible. The exact inverse explains the favorable in-sample fit and supplies a direct way to challenge its interpretation.

In the Split Experiment, a user can dial dephasing from zero to one. Every value gives the same one-step transition matrix. The two-step population changes from 13.36% to 55.37%. A projective readout at every step erases this difference in observed population probabilities.

Predicting a sequence requires a specified observation process. The extended project fits a partial-readout instrument and a classical HMM by sequential likelihood. With the same held-out ECB targets the HMM scored slightly better. The difference was small relative to block-resampled uncertainty. Synthetic data from a partially measured generator gave a different ordering.

The original question and school project are Medhansh's. The mathematical audit, extended numerical and statistical work, interface and working paper were AI-assisted. The release documents how to reproduce and challenge each result.

[Original project](https://qlab.sites.tjhsst.edu/projects/detail/135/) · [Working paper](../paper/main.pdf) · [Forecast protocol](../RESEARCH_PROTOCOL.md)
