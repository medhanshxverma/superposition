import json
from pathlib import Path

import numpy as np
import pytest

from experiments.models import instrument
from experiments.validation_v02 import generate, sequential_nll


def test_reproduces_finite_boundary_likelihood():
    case = json.loads(Path("evidence/v02/boundary-review.json").read_text())["boundary"]
    y, _ = generate(case["generator"], case["n"], case["seed"])
    assert sequential_nll(
        y[: case["training"]], *instrument(case["parameters"])
    ) == pytest.approx(case["density"], abs=1e-10)


def test_scaled_adjoint_and_boundary_value():
    from experiments.population import objective
    from experiments.review_v03 import finite_gradient, precision_gradient
    from experiments.validation_v03 import BOUNDS
    from experiments.boundary_review import direct

    rng = np.random.default_rng(512)
    for v in (
        [0.7, 0.22, 0.3, 0.19, 0.72],
        [0.0, 0.25, 0.5, 0.3, 0.5],
        [0.8, 0.0, 0.0, 0.0, 0.55],
    ):
        y = rng.integers(2, size=55)
        value, g = objective(y, v)
        assert value == pytest.approx(direct(y, v)[0] / len(y), abs=1e-12)
        reference = (
            precision_gradient(y, v, BOUNDS)
            if min(v) == 0
            else finite_gradient(y, v, BOUNDS)
        )
        np.testing.assert_allclose(g, reference, atol=1e-8)
    assert np.isinf(
        sequential_nll(np.array([0, 1]), *instrument([0.0, 0.0, 0.0, 0.0, 1.0]))
    )
    assert sequential_nll(
        np.array([0, 0]), *instrument([0.0, 0.0, 0.0, 0.0, 1.0])
    ) == pytest.approx(np.log(2))


def test_hmm_exact_marginalization():
    from itertools import product
    from experiments.classical_v03 import pass_hmm

    rng = np.random.default_rng(321)
    for k in [2, 3, 4]:
        A = rng.dirichlet(np.ones(k), size=k)
        e = rng.uniform(0.05, 0.95, k)
        y = np.array([1, 0, 1, 0])

        def prob(path):
            weights = [e[s] if j == 0 else 1 - e[s] for s, j in zip(path, y)]
            return (
                np.prod(weights)
                * np.prod([A[i, j] for i, j in zip(path, path[1:])])
                / k
            )

        exact = sum(prob(s) for s in product(range(k), repeat=4))
        _, ll, trans, em = pass_hmm(y, A, e, True)
        assert np.exp(-ll) == pytest.approx(exact)
        assert trans.sum() == pytest.approx(3) and em.sum() == pytest.approx(4)
