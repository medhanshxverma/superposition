import itertools
import numpy as np
import pytest
from scipy.linalg import expm
from scipy.integrate import solve_ivp
import quantum as q
from experiments.models import instrument, filtering, latent_forecast


@pytest.mark.parametrize(
    "g,p,rev", list(itertools.product([0, 0.4, 1], [0, 0.2, 1], [False, True]))
)
def test_channel(g, p, rev):
    ops = q.operators(0.7, -0.3, g, p, 0.6, rev)
    assert np.allclose(sum(k.conj().T @ k for k in ops), q.I)
    vecs = [k.ravel(order="F") for k in ops]
    assert np.linalg.eigvalsh(sum(np.outer(v, v.conj()) for v in vecs)).min() > -1e-12
    m = np.array([np.diag(q.validate(q.apply(q.basis(i), ops))).real for i in (0, 1)])
    assert np.allclose(m, q.transition(q.flip(0.7, -0.3, 0.6), p, rev))
    assert np.allclose(m.sum(axis=1), 1)
    r = q.basis(1)
    for _ in range(7):
        r = np.diag(np.diag(q.apply(r, ops)))
    assert np.allclose(np.diag(r), np.linalg.matrix_power(m, 7)[1])


@pytest.mark.parametrize(
    "a,b",
    [
        (0, 1),
        (1, 0),
        (1, 1),
        (0, 0),
        (0.7, 0.4),
        (0.2, 0.8),
        (0.3, 0.3),
        (0.2, 1),
        (1, 0.2),
        (1e-12, 1),
    ],
)
def test_inverse(a, b):
    v = q.construct(a, b, 0.7)
    assert np.allclose(
        q.transition(q.flip(v["omega"], 0, 0.7), v["p"], v["reverse"]),
        [[1 - a, a], [b, 1 - b]],
    )


def test_unitary():
    for o, d, t in [(0, 0, 1), (0.8, -0.7, 1), (0.2, 0, 3)]:
        u = q.unitary(o, d, t)
        assert np.allclose(u, expm(-1j * q.hamiltonian(o, d) * t))
        assert np.isclose(q.purity(u @ q.basis(0) @ u.conj().T), 1)
        assert q.flip(o, d) == q.flip(-o, -d)
    assert np.isclose(q.flip(0.8, 0, 2), np.sin(1.6) ** 2)
    assert np.isclose(q.entropy(q.I / 2), 1)
    assert np.isclose(q.fidelity(q.I / 2, q.basis(0)), 0.5)
    assert np.isclose(q.distance(q.basis(0), q.basis(1)), 1)
    with pytest.raises(ValueError):
        q.validate(np.diag([2, -1]))
    with pytest.raises(ValueError):
        q.observe(q.basis(0), 1, 1)


@pytest.mark.parametrize("eta", [0, 0.001, 0.6, 1])
def test_instrument(eta):
    assert np.allclose(sum(m.T @ m for m in q.meter(eta)), q.I)
    v = [0.7, 0.2, 0.3, 0.1, eta]
    ops = q.operators(*v[:4])
    model = instrument(v)
    y = np.array([1, 0, 1, 1, 0])
    r = q.I / 2
    likelihood = 0
    for i, j in enumerate(y):
        prob, r = q.observe(q.apply(r, ops), j, eta)
        likelihood += np.log(prob)
        for h in (1, 5, 20):
            assert np.isclose(
                q.forecast(r, ops, eta, h), latent_forecast(y[: i + 1], model, h)[-1]
            )
    assert np.isclose(-likelihood, filtering(y, *model)[0])
    if eta == 0:
        assert np.isclose(likelihood, len(y) * np.log(0.5))


def test_lindblad():
    L = q.generator(0.7, -0.3, 0.25, 0.1, 0.03)
    r = q.mixed([0.1, 0.4, 0.3])
    ode = solve_ivp(
        lambda t, x: L @ x, (0, 1), r.ravel(order="F"), rtol=1e-10, atol=1e-12
    )
    assert np.allclose(ode.y[:, -1], q.continuous(r, L, 1).ravel(order="F"), atol=1e-9)
    assert np.allclose(
        q.continuous(r, q.generator(0, 0, 0.4), 1)[0, 1], r[0, 1] * np.exp(-0.4)
    )
    assert np.allclose(
        q.continuous(r, q.generator(0, 0, 0, 0.2, 0.1), 400), np.diag([2 / 3, 1 / 3])
    )


def test_labels_and_split():
    r = np.r_[np.linspace(-1, 1, 1001), [-0.005, 0, 0.005]]
    assert np.array_equal(
        np.where(r > 0.005, 0, np.where(r < -0.005, 1, np.where(r >= 0, 0, 1))),
        np.where(r >= 0, 0, 1),
    )
    fit = q.construct(1346 / 2956, 1346 / 2384)
    vals = []
    for g in (0, 0.35, 1):
        ops = q.operators(fit["omega"], 0, g, fit["p"])
        vals.append(q.apply(q.apply(q.basis(0), ops), ops)[0, 0].real)
    assert np.allclose(vals, [0.133604955, 0.280650681, 0.553735602], atol=1e-9)
