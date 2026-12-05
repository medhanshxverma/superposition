"""Audit selected instrument fits and optimizer boundary proposals in density coordinates."""

import json
from argparse import ArgumentParser
from pathlib import Path

import numpy as np
from numba import njit
from scipy.linalg import expm
from scipy.optimize import minimize
from .models import legacy_instrument as instrument, filtering, logloss
from .validation_v02 import datasets, generate, sequential_nll, BOUNDS, starts


@njit(cache=True)
def density_filter(y, u, g, p, eta):
    rho = np.eye(2, dtype=np.complex128) / 2
    adj = np.ascontiguousarray(u.conj().T)
    probability = np.empty(len(y))
    likelihood = 0.0
    for i, j in enumerate(y):
        r = u @ rho @ adj
        a = r[0, 0].real + p * r[1, 1].real
        b = (1 - p) * r[1, 1].real
        off = (1 - g) * np.sqrt(1 - p) * r[0, 1]
        hi, lo = (1 + eta) / 2, (1 - eta) / 2
        probability[i] = hi * a + lo * b
        if j == 1:
            hi, lo = lo, hi
        weight = hi * a + lo * b
        likelihood -= np.log(weight)
        rho[0, 0] = hi * a / weight
        rho[1, 1] = lo * b / weight
        rho[0, 1] = np.sqrt(hi * lo) * off / weight
        rho[1, 0] = rho[0, 1].conjugate()
    return likelihood, probability


def direct(y, v):
    o, d, g, p, eta = v
    u = expm(-1j * np.array([[d / 2, o], [o, -d / 2]]))
    return density_filter(y, np.ascontiguousarray(u), g, p, eta)


def review(root):
    worst = {
        "train_nll": 0.0,
        "validation_loss": 0.0,
        "selected_probability": 0.0,
        "selected_test_loss": 0.0,
    }
    largest = {}

    def record(k, x, case):
        if x > worst[k]:
            worst[k] = float(x)
            largest[k] = case

    def check(y, tr, va, fit, key):
        for i, r in enumerate(fit["runs"]):
            v = r["parameters"]
            _, p = direct(y, v)
            train = -np.log(np.where(y[:tr] == 0, p[:tr], 1 - p[:tr])).sum()
            validate = logloss(p[tr + 1 : va], y[tr + 1 : va]).mean()
            record("train_nll", abs(train - r["train_nll"]), key + [i])
            record("validation_loss", abs(validate - r["validation"]), key + [i])
            if i == fit["winner"]:
                _, other, _ = filtering(y, *instrument(v))
                ix = slice(va + 1, None)
                record("selected_probability", max(abs(p[ix] - other[ix])), key + [i])
                record(
                    "selected_test_loss",
                    abs(
                        logloss(p[ix], y[ix]).mean() - logloss(other[ix], y[ix]).mean()
                    ),
                    key + [i],
                )

    for r in json.loads((root / "historical.json").read_text()).values():
        _, y, tr, va = datasets(r["name"], r["lag"])
        check(y, tr, va, r["fits"]["Instrument"], [r["name"], r["lag"]])
    for r in json.loads((root / "recovery.json").read_text()):
        key = [r["generator"], r["n"], r["seed"]]
        y, _ = generate(*key)
        check(y, 3 * len(y) // 5, 4 * len(y) // 5, r["fits"]["Instrument"], key)
    v = [
        0.0,
        0.12823433710539933,
        0.25180636589115085,
        0.16433045211029387,
        0.8807023077639682,
    ]
    y, _ = generate("Markov", 400, 2102)
    val = sequential_nll(y[:240], *instrument(v))
    trials = []
    for x in starts("Instrument"):
        opt = minimize(
            lambda par: direct(y[:240], par)[0] / 240,
            x,
            bounds=BOUNDS["Instrument"],
            method="L-BFGS-B",
            options={"maxiter": 150},
        )
        _, p = direct(y, opt.x)
        trials.append(
            dict(
                start=x,
                parameters=opt.x.tolist(),
                success=bool(opt.success),
                message=str(opt.message),
                validation=float(logloss(p[241:320], y[241:320]).mean()),
                test=float(logloss(p[321:], y[321:]).mean()),
            )
        )
    winner = min(
        (i for i, r in enumerate(trials) if r["success"]),
        key=lambda i: trials[i]["validation"],
    )
    return dict(
        max_errors=worst,
        cases=largest,
        posthoc_refit=dict(
            generator="Markov", n=400, seed=2102, runs=trials, winner=winner
        ),
        boundary=dict(
            generator="Markov",
            n=400,
            seed=2102,
            training=240,
            parameters=v,
            trace_bloch=str(val),
            density=float(direct(y[:240], v)[0]),
        ),
    )


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(review(args.root), indent=2) + "\n")
