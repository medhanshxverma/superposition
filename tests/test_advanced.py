import numpy as np
from experiments.advanced import qutrit, tri_hidden
from experiments.models import hidden, filtering
from experiments.study import synth
import quantum as q


def test_three_state_maps():
    m = qutrit([0.7, -0.3, -1, 0.4])
    assert m.shape == (3, 3) and m.min() >= 0 and np.allclose(m.sum(axis=1), 1)
    ops, mass, state = tri_hidden(np.linspace(-0.5, 0.5, 12))
    assert np.allclose(mass @ ops.sum(axis=0), mass)
    assert np.isfinite(filtering(np.array([0, 1, 1, 2]), ops, mass, state)[0])


def test_marginalization_with_explicit_history():
    r = q.mixed([0.3, -0.4, 0.5])
    eta = 0.65
    ops = q.operators(0.7, 0.2, 0.35, 0.1)
    probs = [(1.0, r)]
    for _ in range(3):
        branches = []
        for w, s in probs:
            for j in (0, 1):
                p, post = q.observe(q.apply(s, ops), j, eta)
                branches.append((w * p, post))
        probs = branches
    assert np.isclose(sum(w for w, _ in probs), 1)
    assert np.isclose(
        sum(w * q.forecast(s, ops, eta) for w, s in probs), q.forecast(r, ops, eta, 4)
    )


def test_hidden_likelihood_small_history():
    m, mass, state = hidden([0.1, 0.15, 0.8, 0.2])
    p = mass @ m[0] @ m[1] @ m[0] @ state
    nll, _, _ = filtering(np.array([0, 1, 0]), m, mass, state)
    assert np.isclose(p, np.exp(-nll))
