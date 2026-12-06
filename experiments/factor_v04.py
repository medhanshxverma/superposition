"""Thin QR compression of Kraus-updated qubit factors and independent diagnostics."""

from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter
import numpy as np
from scipy.linalg import expm
from .models import filtering
from .population import instrument, objective
from .boundary_review import direct
from .validation_v02 import generate
from .validation_v03 import dump


def operators(v):
    o, d, g, p, eta = v
    U = expm(-1j * np.array([[d / 2, o], [o, -d / 2]]))
    dephase = [np.sqrt(1 - g / 2) * np.eye(2), np.sqrt(g / 2) * np.diag([1, -1])]
    damp = [np.diag([1, np.sqrt(1 - p)]), np.array([[0, np.sqrt(p)], [0, 0]])]
    read = np.sqrt(np.array([(1 + eta) / 2, (1 - eta) / 2]))
    return np.array(
        [
            [np.diag(w) @ a @ b @ U for a in damp for b in dephase]
            for w in (read, read[::-1])
        ]
    )


def factor(y, v):
    ops = operators(v)
    F = np.eye(2, dtype=complex) / np.sqrt(2)
    probabilities = []
    smallest = 1.0
    loss = 0.0
    trace_error = 0.0
    for j in y:
        columns = ops @ F
        up = np.linalg.norm(columns[0]) ** 2
        probabilities.append(float(up))
        B = columns[j].transpose(1, 0, 2).reshape(2, -1)
        scale = np.max(abs(B))
        if scale == 0:
            return np.inf, np.array(probabilities), smallest, trace_error
        B = B / scale
        norm = np.linalg.norm(B)
        loss -= 2 * (np.log(scale) + np.log(norm))
        R = np.linalg.qr(B.conj().T, mode="r")
        F = R.conj().T / norm
        rho = F @ F.conj().T
        smallest = min(smallest, np.linalg.eigvalsh(rho)[0])
        trace_error = max(trace_error, abs(rho.trace() - 1))
    return loss, np.array(probabilities), smallest, float(trace_error)


def benchmark(y, v):
    start = perf_counter()
    f, p, low, trace = factor(y, v)
    t1 = perf_counter() - start
    start = perf_counter()
    pop, pp, states = filtering(y, *instrument(v))
    t2 = perf_counter() - start
    start = perf_counter()
    try:
        dense, pd = direct(y, v)
    except (ZeroDivisionError, np.linalg.LinAlgError):
        dense, pd = None, None
    t3 = perf_counter() - start
    ok = np.isfinite(f) and np.isfinite(pop)
    mineig = (
        np.min(
            (
                states[:, 0]
                + states[:, 1]
                - np.sqrt(
                    (states[:, 0] - states[:, 1]) ** 2
                    + 4 * (states[:, 2] ** 2 + states[:, 3] ** 2)
                )
            )
            / 2
        )
        if ok
        else None
    )
    return dict(
        n=len(y),
        parameters=list(v),
        factor_nll=float(f) if np.isfinite(f) else "Infinity",
        population_nll=float(pop) if np.isfinite(pop) else "Infinity",
        density_nll=float(dense) if dense is not None and np.isfinite(dense) else None,
        population_prediction_error=float(max(abs(p - pp))) if ok else None,
        density_prediction_error=(
            float(max(abs(p - pd))) if ok and pd is not None else None
        ),
        factor_min_eigenvalue=low,
        population_min_eigenvalue=mineig,
        trace_error=trace,
        seconds=dict(factor=t1, population=t2, density=t3),
    )


def run(out):
    rng = np.random.default_rng(40404)
    bits = rng.integers(0, 2, 8192)
    defect = [
        0.0,
        0.12823433710539933,
        0.25180636589115085,
        0.16433045211029387,
        0.8807023077639682,
    ]
    old, _ = generate("Markov", 400, 2102)
    cases = {
        "legacy prefix": (old[:240], defect),
        "long weak coherent": (bits, [0.79, 0.02, 0.0, 0.0, 0.003]),
        "near pure": (
            np.r_[np.zeros(1500, dtype=int), 1, 1],
            [1e-8, 0.32, 0.0, 1e-7, 0.999999999999],
        ),
        "strong coherent": (bits[:2048], [0.499, 0.02, 0.0, 0.0, 0.99999999]),
        "full dephasing": (bits[:2048], [0.58, 0.2, 1.0, 0.1, 0.78]),
        "rare after reset": (
            np.array([0, 1, 0]),
            [0.0, 0.0, 0.0, 1.0, np.nextafter(1.0, 0.0)],
        ),
        "impossible after reset": (np.array([0, 1]), [0.0, 0.0, 0.0, 1.0, 1.0]),
    }
    benchmark(bits[:4], [0.4, 0.1, 0.1, 0.1, 0.7])
    results = {name: benchmark(y, np.array(v)) for name, (y, v) in cases.items()}
    v = np.array([0.63, 0.25, 0.12, 0.09, 0.68])
    y = bits[:127]
    rows = []
    for h in [1e-4, 1e-5, 1e-6]:
        fd = np.array(
            [
                (factor(y, v + d)[0] - factor(y, v - d)[0]) / (2 * h * len(y))
                for d in np.eye(5) * h
            ]
        )
        g = objective(y, v)[1]
        rows.append(
            dict(
                step=h,
                finite_difference=fd.tolist(),
                analytic=g.tolist(),
                max_error=float(max(abs(fd - g))),
            )
        )
    dump(out / "factor.json", dict(cases=results, gradient=rows))


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("out", type=Path)
    run(p.parse_args().out)
