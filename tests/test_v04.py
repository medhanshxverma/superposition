import json
from pathlib import Path
import numpy as np
import pytest
from experiments.classical_v03 import START_VECTORS
from experiments.optimize_v04 import encode, hmm_objective, fit
from experiments.factor_v04 import factor
from experiments.study_v04 import words, generate, generator, hmm_maps
from experiments.population import instrument


def test_analytic_penalized_hmm_gradient_and_budget():
    y, _ = generate("strong", 320, 2)
    x = encode(*map(np.array, START_VECTORS["hmm"]["3"][0]))
    f, g, _ = hmm_objective(y, x, 3)
    fd = [
        (hmm_objective(y, x + d, 3)[0] - hmm_objective(y, x - d, 3)[0]) / 2e-5
        for d in np.eye(len(x)) * 1e-5
    ]
    np.testing.assert_allclose(g, fd, atol=3e-9)
    for method in ["EM", "SQUAREM", "L-BFGS-B"]:
        r = fit(y, 180, 260, 3, method, 0, 64)
        assert 2 * r["evaluations"] <= 64 and r["objective"] <= r["curve"][0][2] + 1e-12
        assert max(np.diff(np.array(r["curve"])[:, 2]), default=0) < 1e-10
        assert r["permutation_error"] < 2e-14


def test_word_marginals_symmetry_and_exact_projective_realization():
    v = np.array([0.79, 0.41, 0.06, 0.07, 1.0])
    model = instrument(v)
    levels = words(model)
    for a, b in zip(levels, levels[1:]):
        np.testing.assert_allclose(a, b.reshape(-1, 2).sum(axis=1), atol=1e-14)
    A = np.array(
        [[model[1] @ model[0][0, :, i], model[1] @ model[0][1, :, i]] for i in [0, 1]]
    )
    maps, mass, _ = hmm_maps(A, np.array([1.0, 0.0]))
    np.testing.assert_allclose(
        levels[-1], words((maps, mass, levels[0]))[-1], atol=1e-14
    )
    v[-1] = 0.82
    for j in (0, 1):
        z = v.copy()
        z[j] *= -1
        np.testing.assert_allclose(
            words(instrument(v))[-1], words(instrument(z))[-1], atol=1e-14
        )


def test_exact_impossibility_distinguished_from_rare():
    y = np.array([0, 1])
    assert np.isinf(factor(y, [0, 0, 0, 1, 1])[0])
    eta = np.nextafter(1.0, 0.0)
    assert factor(y, [0, 0, 0, 1, eta])[0] == pytest.approx(
        -np.log((1 + eta) / 2) - np.log((1 - eta) / 2)
    )


def test_word_projection_gradient():
    from experiments.word_projection import cross_entropy

    x = encode(*map(np.array, START_VECTORS["hmm"]["4"][0]))
    target = words(generator("strong"), 6)[-1]
    _, g = cross_entropy(x, 4, target)
    fd = [
        (cross_entropy(x + d, 4, target)[0] - cross_entropy(x - d, 4, target)[0]) / 2e-5
        for d in np.eye(len(x)) * 1e-5
    ]
    np.testing.assert_allclose(g, fd, atol=2e-9)
