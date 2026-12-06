"""Paired likelihood/reverse-pass budgets. Timing excludes validation and warm-up."""

from time import perf_counter
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, softmax
from .classical_v03 import START_VECTORS, pass_hmm
from .population import objective, instrument
from .models import filtering, logloss
from .validation_v03 import BOUNDS, projected


def encode(A, e):
    return np.r_[np.log(A[:, :-1] / A[:, -1:]).ravel(), np.log(e / (1 - e))]


def decode(x, k):
    return softmax(np.c_[x[:-k].reshape(k, k - 1), np.zeros(k)], axis=1), expit(x[-k:])


def hmm_objective(y, x, k):
    A, e = decode(x, k)
    _, nll, T, E = pass_hmm(y, A, e, True)
    cost = (
        nll - 0.01 * (np.log(A).sum() + np.log(e).sum() + np.log1p(-e).sum())
    ) / len(y)
    T += 0.01
    E += 0.01
    ts, es = T.sum(axis=1, keepdims=True), E.sum(axis=1)
    grad = np.r_[((ts * A - T)[:, :-1]).ravel(), es * e - E[:, 0]] / len(y)
    return cost, grad, encode(T / ts, E[:, 0] / es)


def predict(y, x, k):
    if k:
        return pass_hmm(y, *decode(x, k), False)[0]
    return filtering(y, *instrument(x))[1]


class BudgetReached(Exception):
    pass


def fit(y, tr, va, k, method, start, cap=1024):
    if k:
        x = encode(*map(np.array, START_VECTORS["hmm"][str(k)][start]))
        bounds = [(-20, 20)] * len(x)
    else:
        x = np.abs(START_VECTORS["instrument"][start])
        bounds = BOUNDS
    records = []
    evaluations = 0
    cached = None

    def evaluate(v):
        nonlocal evaluations, cached
        if cached is not None and np.array_equal(v, cached[0]):
            return cached[1]
        if 2 * evaluations + 2 > cap:
            raise BudgetReached
        evaluations += 1
        result = hmm_objective(y[:tr], v, k) if k else (*objective(y[:tr], v), None)
        cached = (v.copy(), result)
        return result

    def accept(v):
        cost, grad, _ = evaluate(v)
        records.append(
            (
                evaluations * 2,
                perf_counter() - tic,
                float(cost),
                v.copy(),
                float(np.max(abs(grad))),
                projected(v, grad, bounds),
            )
        )

    tic = perf_counter()
    accept(x)
    reason = "pass budget"
    try:
        if method == "L-BFGS-B":
            opt = minimize(
                lambda v: evaluate(v)[:2],
                x,
                jac=True,
                method=method,
                bounds=bounds,
                callback=accept,
                options=dict(maxiter=cap, ftol=1e-13, gtol=1e-7, maxls=30),
            )
            reason = str(opt.message)
        else:
            while True:
                current, grad, x1 = evaluate(x)
                if np.max(abs(grad)) <= 1e-7:
                    reason = "gradient tolerance"
                    break
                accept(x1)
                xnew = x1
                if method == "SQUAREM":
                    x2 = evaluate(x1)[2]
                    accept(x2)
                    r, v = x1 - x, x2 - 2 * x1 + x
                    scale = min(
                        64.0,
                        max(1.0, np.linalg.norm(r) / max(np.linalg.norm(v), 1e-30)),
                    )
                    trial = x + 2 * scale * r + scale**2 * v
                    xnew = x2
                    base = records[-1][2]
                    if np.max(abs(trial)) <= 20 and evaluate(trial)[0] <= base:
                        accept(trial)
                        xnew = trial
                    else:
                        # Rejected trials still consume work. Restore the last accepted map on demand.
                        pass
                x = xnew
                if abs(current - records[-1][2]) < 1e-13:
                    reason = "objective tolerance"
                    break
    except BudgetReached:
        pass
    elapsed = perf_counter() - tic

    def describe(r):
        passes, sec, cost, v, grad, pg = r
        pr = predict(y[:va], v, k)
        return dict(
            passes=passes,
            seconds=sec,
            objective=cost,
            gradient=grad,
            projected=pg,
            validation=float(logloss(pr[tr + 1 :], y[tr + 1 : va]).mean()),
        )

    checks = {}
    for label, idx, limit in [(f"p{n}", 0, n) for n in [64, 256, 1024]] + [
        (f"ms{n}", 1, n / 1000) for n in [10, 100]
    ]:
        eligible = [r for r in records if r[idx] <= limit]
        checks[label] = describe(eligible[-1]) if eligible else None
    last = records[-1]
    out = dict(
        method=method,
        start=start,
        stop=reason,
        evaluations=evaluations,
        seconds=elapsed,
        accepted=len(records) - 1,
        parameters=last[3].tolist(),
        checkpoints=checks,
        **{key: val for key, val in describe(last).items() if key != "seconds"},
    )
    # Preserve endpoints and representative accepted iterates; full checkpoints computed above.
    out["curve"] = [
        [r[0], r[1], r[2]]
        for r in [
            records[i]
            for i in np.unique(
                np.linspace(0, len(records) - 1, min(32, len(records)), dtype=int)
            )
        ]
    ]
    if k:
        A, e = decode(last[3], k)
        _, _, _, em = pass_hmm(y[:tr], A, e, True)
        out.update(
            transition=A.tolist(),
            emission=e.tolist(),
            occupancy=(em.sum(axis=1) / tr).tolist(),
            permutation_error=float(
                np.max(
                    abs(
                        predict(y[:va], last[3], k)
                        - pass_hmm(y[:va], A[::-1, ::-1].copy(), e[::-1].copy(), False)[
                            0
                        ]
                    )
                )
            ),
        )
    return out
