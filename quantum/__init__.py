"""Two-level states, observed instruments and discrete/continuous evolution. ℏ=1."""

import numpy as np
from scipy.linalg import expm
from scipy.special import xlogy

I = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], complex)
Y = np.array([[0, -1j], [1j, 0]], complex)
Z = np.diag([1.0, -1.0])
PAULI = (X, Y, Z)


def probability(x):
    if not 0 <= x <= 1:
        raise ValueError("Probability outside [0, 1]")
    return x


def validate(rho, tol=1e-10):
    r = np.asarray(rho, complex)
    if (
        r.shape != (2, 2)
        or not np.isfinite(r).all()
        or not np.allclose(r, r.conj().T, atol=tol, rtol=0)
        or abs(np.trace(r) - 1) > tol
        or np.linalg.eigvalsh(r)[0] < -tol
    ):
        raise ValueError("Invalid density operator")
    return r


def pure(psi):
    psi = np.asarray(psi, complex)
    if psi.shape != (2,) or not np.isclose(np.vdot(psi, psi), 1, atol=1e-12, rtol=0):
        raise ValueError("Expected normalized two-component ket")
    return np.outer(psi, psi.conj())


def basis(i):
    if i not in (0, 1):
        raise ValueError("Unknown basis index")
    return pure(I[:, i])


def mixed(v):
    if np.shape(v) != (3,) or np.iscomplexobj(v):
        raise ValueError("Expected real Bloch vector")
    return validate((I + sum(x * a for x, a in zip(v, PAULI))) / 2)


def bloch(r):
    return np.array([np.trace(validate(r) @ a).real for a in PAULI])


def purity(r):
    return np.trace(validate(r) @ r).real


def entropy(r):
    eig = np.maximum(np.linalg.eigvalsh(validate(r)), 0)
    return -sum(xlogy(eig, eig)) / np.log(2)


def distance(r, q):
    return np.abs(np.linalg.eigvalsh(validate(r) - validate(q))).sum() / 2


def fidelity(r, q):
    """Squared Uhlmann fidelity for qubits."""
    validate(r)
    validate(q)
    return np.trace(r @ q).real + 2 * np.sqrt(
        max(0, np.linalg.det(r).real) * max(0, np.linalg.det(q).real)
    )


def hamiltonian(omega, delta):
    return omega * X + delta * Z / 2


def unitary(omega, delta, dt=1):
    k = np.hypot(omega, delta / 2)
    return np.cos(k * dt) * I - 1j * dt * np.sinc(k * dt / np.pi) * hamiltonian(
        omega, delta
    )


def flip(omega, delta, dt=1):
    return (omega * dt * np.sinc(dt * np.hypot(omega, delta / 2) / np.pi)) ** 2


def operators(omega, delta, gamma, p, dt=1, reverse=False):
    probability(gamma)
    probability(p)
    u = unitary(omega, delta, dt)
    damping = [np.diag([1, np.sqrt(1 - p)]), np.array([[0, np.sqrt(p)], [0, 0]])]
    if reverse:
        damping = [X @ d @ X for d in damping]
    return [
        d @ z @ u
        for d in damping
        for z in (np.sqrt(1 - gamma / 2) * I, np.sqrt(gamma / 2) * Z)
    ]


def apply(r, ops):
    return sum(k @ r @ k.conj().T for k in ops)


def transition(s, p, reverse=False):
    probability(s)
    probability(p)
    a = (1 - p) * s
    q = np.array([[1 - a, a], [p + a, 1 - p - a]])
    return q[::-1, ::-1] if reverse else q


def construct(a, b, dt=1):
    probability(a)
    probability(b)
    if not np.isfinite(dt) or dt <= 0:
        raise ValueError("Expected positive dt")
    p = abs(b - a)
    # Compute 1-p without cancellation when one transition probability is near one.
    survival = min(a, b) + (1 - max(a, b))
    s = min(a, b) / survival if survival else 0.0
    return dict(omega=np.arcsin(np.sqrt(s)) / dt, delta=0.0, p=p, reverse=b < a, s=s)


def meter(eta):
    probability(eta)
    m = np.sqrt([(1 + eta) / 2, (1 - eta) / 2])
    return (np.diag(m), np.diag(m[::-1]))


def observe(r, j, eta):
    if j not in (0, 1):
        raise ValueError("Unknown outcome")
    m = meter(eta)[j]
    weighted = m @ validate(r) @ m
    mass = np.trace(weighted).real
    if mass <= 0:
        raise ValueError("Impossible observation")
    return mass, validate(weighted / mass)


def sample(r, eta, rng):
    m = meter(eta)[0]
    j = int(rng.random() >= np.trace(m @ validate(r) @ m).real)
    return (j, *observe(r, j, eta))


def forecast(r, ops, eta, h=1):
    """Start immediately after an observation, marginalize h-1 intermediate outcomes."""
    if not isinstance(h, int) or h < 1:
        raise ValueError("Expected positive integer horizon")
    m = meter(eta)
    for _ in range(h - 1):
        r = apply(apply(r, ops), m)
    return np.trace(m[0] @ apply(r, ops) @ m[0]).real


def generator(omega, delta, dephase=0, down=0, up=0):
    """Column-vectorized Lindblad generator. dephase is the coherence decay rate."""
    rates = np.asarray([dephase, down, up])
    if not np.isfinite(rates).all() or min(rates) < 0:
        raise ValueError("Invalid Lindblad rates")
    h = hamiltonian(omega, delta)
    L = -1j * (np.kron(I, h) - np.kron(h.T, I))
    lower = np.array([[0.0, 1.0], [0.0, 0.0]])
    for k in [np.sqrt(dephase / 2) * Z, np.sqrt(down) * lower, np.sqrt(up) * lower.T]:
        a = k.conj().T @ k
        L += np.kron(k.conj(), k) - (np.kron(I, a) + np.kron(a.T, I)) / 2
    return L


def continuous(r, L, t):
    if t < 0:
        raise ValueError("Negative time")
    return validate(
        (expm(t * L) @ validate(r).ravel(order="F")).reshape((2, 2), order="F")
    )
