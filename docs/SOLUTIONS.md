# Worked solutions

Numbers refer to the independent assignments in STUDY_GUIDE.md. Inspect the implementation only after trying each derivation.

1. Add one count to C[i,j] for each adjacent pair. Divide each row by its sum. The recorded outgoing row totals are 2,956 and 2,384. One terminal Bear observation has no successor. A zero-count row has an undefined empirical distribution; a half-count prior gives an explicitly smoothed estimate.
2. Setting πB=πB(1−a)+(1−πB)b gives πB=b/(a+b) for a+b>0. If a=b=0 every mixture is stationary. If only one off-diagonal is zero the corresponding closed state attracts trajectories from the other. When a=b=1, a stationary distribution still exists despite period two.
3. Square H to get k²I, with k²=Ω²+Δ²/4. Even and odd terms give U=cos(kt)I−it sinc(kt)H. Square its off-diagonal amplitude. NumPy's sinc normalizes by π. See flip and unitary.
4. Mix a pure state 60:40 with its orthogonal complement to get length .2 in its direction. For |+y〉, ρ₀₁=−.1i. Eigenvalues are .6 and .4. A positive imaginary off-diagonal would reverse the y component.
5. At Δ=0 and zero noise the state from Bull is (cos Ωt,−i sin Ωt). Its Bull probability is cos²Ωt. Test Ωt=π/4 and π/2 before testing a whole sweep.
6. Taking a mixture of IρI and ZρZ with weights 1−γ/2 and γ/2 leaves each diagonal unchanged and multiplies off-diagonals by 1−γ.
7. K₀ attenuates the Bear amplitude by √(1−p); K₁ moves population pρDD into Bull. Their squared effects sum to I. For p=1 every normalized input returns |B〉〈B|. Exchange basis labels to reverse the damping.
8. The unitary creates Bear population s from Bull and 1−s from Bear. Multiply these populations by 1−p and complement for the Bull column. For b≥a use p=b−a and s=a/(1−p). At full damping every s fits. From the original counts p≈.109252255 and s≈.511194177.
9. The unitary acts before dephasing. The final relaxation only acts on diagonal entries when computing populations. Thus ∂Q/∂γ=0 and any one-step likelihood depending only on Q is constant along γ. See diagnostics.json for an actual flat profile.
10. A rank-one observation resets the state to its basis projector. The next transition depends only on that projector and the fixed channel. Summing Q[i,j]Q[j,k] over j gives (Q²)[i,k]. Removing the intermediate measurement lets the next unitary act on off-diagonal entries.
11. Sum the two squared diagonal measurement operators. The result is I. At η=0 each outcome has probability 1/2 and the posterior equals the evolved state. At η=1 an allowed outcome prepares its corresponding projector.
12. Compute σ=E(ρ), τ=M_jσM_j†, w=Tr τ. Add log w and set ρ=τ/w. If w=0 the history has zero probability and lacks a posterior. For η=0 a length-n sequence has log likelihood −n log 2. The reference filter is tested against an independent real-state implementation.
13. Frequency uses (nBull+.5)/(n+1). An order-two fit counts outcomes by four possible contexts and adds .5 to each outcome cell. Forecast deeper horizons by moving mass from (a,b) into (b,c) for both possible c.
14. For zero-indexed test start k and length N, score origins t=k,…,N−h−1. Targets run from k+h through N−1. Fit using labels strictly before the validation boundary. In the ECB study the one-step targets span 2023-03-14 through 2024-12-31.
15. Encode Bull as an indicator, then average (p−indicator)². Assign loss −log p on Bull and −log(1−p) on Bear. On the ECB test, the frequency Brier score is approximately .250207. A deterministic miss incurs Brier 1 and infinite log loss.
16. Starting with ρ=|B〉〈B|, apply the same fitted channel repeatedly for each γ. Do not discard off-diagonals between steps. At n=2 the resulting Bull probabilities are .133605, .280651 and .553736. To reverse damping swap both basis labels or explicitly identify the changed target. See scripts/figures.py and quantum.operators.

The tensor-product identity in Unit 1 follows by writing (AρB)ᵢⱼ=Σₖₗ AᵢₖρₖₗBₗⱼ and stacking columns. This explains the transpose on B in the continuous generator. The trace norm in distance equals the sum of absolute eigenvalues for a Hermitian difference. For any two qubit Bloch vectors this gives half their Euclidean separation.
