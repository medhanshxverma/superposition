"""Independent path enumeration, operator checks and floating-point warning controls."""

import argparse
from collections import Counter
from itertools import product
import json
import math
from pathlib import Path
import platform
import warnings
import numpy as np
import scipy
from scipy.linalg import expm
from qiskit.quantum_info import DensityMatrix, Kraus, Operator
import qiskit
import qutip as qt
import quantum as q
from .models import legacy_instrument as instrument, filtering, latent_forecast
from .validation_v02 import datasets, sequential_nll
from scripts.science_crosscheck import check


def child(r, j, v):
    omega, delta, g, p, eta = v
    h = np.array([[delta / 2, omega], [omega, -delta / 2]])
    u = expm(-1j * h)
    r = u @ r @ u.conj().T
    r[0, 1] *= 1 - g
    r[1, 0] *= 1 - g
    # Written entry by entry for a subnormalized branch, including its mass.
    s = np.array(
        [
            [r[0, 0] + p * r[1, 1], np.sqrt(1 - p) * r[0, 1]],
            [np.sqrt(1 - p) * r[1, 0], (1 - p) * r[1, 1]],
        ]
    )
    sign = 1 - 2 * j
    weights = np.sqrt([(1 + sign * eta) / 2, (1 - sign * eta) / 2])
    return weights[:, None] * s * weights[None, :]


def branch(word, v, r=None):
    r = np.eye(2) / 2 if r is None else r
    for j in word:
        r = child(r, j, v)
    return r


def math_review():
    errors = Counter()
    calc = 0
    mass_error = 0.0
    for eta, g, p in [
        (0, 0, 0),
        (0.35, 0.73, 0.28),
        (0.7, 0, 0.1),
        (1, 0.8, 0.1),
        (0.7, 1, 0.13),
    ]:
        v = [0.71, -0.41, g, p, eta]
        model = instrument(v)
        for word in product((0, 1), repeat=4):
            y = np.array(word)
            r = branch(word, v)
            prob = r.trace().real
            nll, pred, _ = filtering(y, *model)
            errors["word_probability"] = max(
                errors["word_probability"], abs(prob - np.exp(-nll))
            )
            errors["fast_nll"] = max(
                errors["fast_nll"], abs(nll - sequential_nll(y, *model))
            )
            for h in (1, 2, 4):
                p0 = (
                    sum(
                        branch(mid + (0,), v, r).trace().real
                        for mid in product((0, 1), repeat=h - 1)
                    )
                    / prob
                )
                errors["forecast"] = max(
                    errors["forecast"], abs(p0 - latent_forecast(y, model, h)[-1])
                )
                calc += 1
            reflected = [v[0], -v[1], *v[2:]]
            errors["detuning_reflection"] = max(
                errors["detuning_reflection"],
                abs(branch(word, reflected).trace().real - prob),
            )
        mass_error = max(
            mass_error,
            abs(sum(branch(w, v).trace().real for w in product((0, 1), repeat=4)) - 1),
        )
    # Independent Qiskit channel implementation using phase-flip mixture and matrix exponential.
    v = [0.71, -0.41, 0.73, 0.28, 0.35]
    o, d, g, p, eta = v
    h = o * qt.sigmax() + d * qt.sigmaz() / 2
    rho = np.array([[0.6, 0.1 + 0.2j], [0.1 - 0.2j, 0.4]])
    unit = (-1j * h).expm().full()
    dephase = Kraus(
        [np.sqrt(1 - g / 2) * np.eye(2), np.sqrt(g / 2) * np.diag([1.0, -1])]
    )
    damp = Kraus([np.diag([1, np.sqrt(1 - p)]), np.array([[0, np.sqrt(p)], [0, 0]])])
    direct = q.apply(rho, q.operators(o, d, g, p))
    ibm = DensityMatrix(rho).evolve(Operator(unit)).evolve(dephase).evolve(damp).data
    # Qutip independent continuous master equation.
    rates = (0.31, 0.17, 0.06)
    ref = (
        qt.mesolve(
            h,
            qt.Qobj(rho),
            [0, 1],
            c_ops=[
                np.sqrt(rates[0] / 2) * qt.sigmaz(),
                np.sqrt(rates[1]) * qt.destroy(2),
                np.sqrt(rates[2]) * qt.create(2),
            ],
            options={"atol": 1e-12, "rtol": 1e-12},
        )
        .states[-1]
        .full()
    )
    errors["continuous_qutip"] = float(
        np.max(abs(ref - q.continuous(rho, q.generator(o, d, *rates), 1)))
    )
    errors["qiskit_discrete"] = float(np.max(abs(ibm - direct)))
    count = np.array([[1610, 1346], [1346, 1038]])
    matrix = count / count.sum(axis=1)[:, None]
    fit = q.construct(matrix[0, 1], matrix[1, 0])
    split = []
    for g in (0, 0.35, 1):
        evo = q.operators(fit["omega"], 0, g, fit["p"])
        r = q.basis(0)
        for _ in range(2):
            r = q.apply(r, evo)
        split.append(r[0, 0].real)
    # Exhaustively sum projective paths starting from either observed basis state.
    obs = np.zeros((2, 2))
    for i, j in product((0, 1), repeat=2):
        obs[i, j] = sum(
            branch(mid + (j,), [fit["omega"], 0, 0.35, fit["p"], 1], q.basis(i))
            .trace()
            .real
            for mid in product((0, 1), repeat=3)
        )
    errors["projective_four_steps"] = float(
        np.max(abs(obs - np.linalg.matrix_power(matrix, 4)))
    )
    assert max(errors.values()) < 1e-8 and mass_error < 1e-12
    return dict(
        cases=calc,
        errors=dict(errors),
        mass_error=mass_error,
        split=split,
        one_step_residual=np.max(abs(matrix - q.transition(fit["s"], fit["p"]))),
    )


def run_record(fn):
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always", RuntimeWarning)
        stats = fn()
    return dict(result=stats, warnings=dict(Counter(str(w.message) for w in seen)))


def warning_probe():
    rng = np.random.default_rng(7002)
    cases = {}
    for rows in (2, 7, 2048, 3320):
        a = rng.integers(0, 2, (rows, 2)).astype(float)
        v = np.array([0.037, -0.086])
        target = np.array([math.fsum(x * y for x, y in zip(row, v)) for row in a])
        for name, op in [
            ("matmul", lambda: a @ v),
            ("einsum", lambda: np.einsum("ij,j->i", a, v)),
        ]:

            def trial():
                err = 0.0
                for _ in range(50):
                    err = max(err, float(np.max(abs(op() - target))))
                return err

            cases[f"{rows}-{name}"] = run_record(trial)

    def gram():
        err = 0.0
        for eta in (0, 0.001, 0.6, 1):
            for m in q.meter(eta):
                reference = np.diag(np.diag(m) ** 2)
                err = max(err, float(np.max(abs(m.T @ m - reference))))
        return err

    cases["meter-gram"] = run_record(gram)
    # v0.1 diagnostic uses a 60% train split; match that diagnostic exactly.
    for k in ("GBP", "JPY", "US-equity"):
        cases[k + "-grouped-ridge"] = run_record(lambda: check(datasets(k, 1)[1]))
    return cases


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    dep = np.__config__.CONFIG["Build Dependencies"]["blas"]
    result = dict(
        os=platform.system(),
        arch=platform.machine(),
        python=platform.python_version(),
        numpy=np.__version__,
        scipy=scipy.__version__,
        qutip=qt.__version__,
        qiskit=qiskit.__version__,
        blas=dep["name"],
        math=math_review(),
        probes=warning_probe(),
    )
    args.output.write_text(json.dumps(result, indent=2) + "\n")
