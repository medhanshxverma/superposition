"""Exploratory analyses specified after the primary design. Never pool these with the primary test."""

import csv, json
from pathlib import Path
import numpy as np
from scipy.linalg import expm
from scipy.optimize import minimize
from .models import (
    context_probs,
    context_forecast,
    latent,
    latent_forecast,
    hidden,
    legacy_instrument as instrument,
    logloss,
    filtering,
)


def stochastic(v):
    scores = np.column_stack([np.array(v).reshape(3, 2), np.zeros(3)])
    weights = np.exp(scores - scores.max(axis=1)[:, None])
    return weights / weights.sum(axis=1)[:, None]


def qutrit(v):
    """Real symmetric nearest-neighbor coupling; directed relaxation into neutral after the unitary."""
    o1, o2, d, p = v
    h = np.array([[d, o1, 0], [o1, 0, o2], [0, o2, -d]])
    u = expm(-1j * h)
    # Conditional on basis i, populations of j are |U_ji|², with each extreme leaking into neutral.
    noise = np.array([[1 - p, p, 0], [0, 1, 0], [0, p, 1 - p]])
    return (abs(u.T) ** 2) @ noise


def tri_hidden(v):
    t = stochastic(v[:6])
    emission = stochastic(v[6:])
    return np.array([np.diag(e) @ t.T for e in emission.T]), np.ones(3), np.ones(3) / 3


def main():
    rows = list(csv.DictReader(open("datasets/ecb-usd-eur.csv")))
    price = np.array([float(r["usd_per_eur"]) for r in rows])
    y = (np.diff(price) < 0).astype(int)
    n = len(y)
    folds = []
    for start in (n // 2, 13 * n // 20, 4 * n // 5):
        for window in ("expanding", "rolling"):
            lo = 0 if window == "expanding" else start - n // 2
            data = y[lo : min(n, start + n // 7)]
            stop = start - lo
            train = stop * 4 // 5
            for name, factory in [("HMM", hidden), ("Instrument", instrument)]:
                model, runs = latent(data, train, stop, factory)
                pred = latent_forecast(data, model, 1)[stop:-1]
                folds.append(
                    dict(
                        window=window,
                        fit_start=lo,
                        fit_stop=lo + train,
                        test_origin=start,
                        test_stop=lo + len(data),
                        model=name,
                        logloss=logloss(pred, data[stop + 1 :]).mean(),
                    )
                )
    paths = []
    returns = np.diff(np.log(price))
    tri = np.where(returns > 0.002, 0, np.where(returns < -0.002, 2, 1))
    train = 3 * n // 5
    test = 4 * n // 5
    c = np.full((3, 3), 0.5)
    np.add.at(c, (tri[: train - 1], tri[1:train]), 1)
    chain = c / c.sum(axis=1)[:, None]
    models = {"Markov 3": chain}

    def nll_q(v):
        return -np.log(
            np.maximum(qutrit(v)[tri[: train - 1], tri[1:train]], 1e-300)
        ).mean()

    candidates = []
    for x in ([0.6, 0.8, 0.1, 0.2], [1.4, 0.9, -0.4, 0.1]):
        opt = minimize(nll_q, x, bounds=[(0.001, 2), (0.001, 2), (-1, 1), (0, 0.999)])
        mat = qutrit(opt.x)
        score = -np.log(mat[tri[train : test - 1], tri[train + 1 : test]]).mean()
        candidates.append((score, mat))
        paths.append(
            dict(
                model="qutrit",
                params=opt.x.tolist(),
                validation=score,
                success=bool(opt.success),
            )
        )
    models["Projective qutrit"] = min(candidates, key=lambda x: x[0])[1]
    result = {
        k: float(-np.log(t[tri[test:-1], tri[test + 1 :]]).mean())
        for k, t in models.items()
    }
    best = None
    rng = np.random.default_rng(731)
    for _ in range(2):
        opt = minimize(
            lambda v: filtering(tri[:train], *tri_hidden(v))[0] / train,
            rng.normal(0, 0.6, 12),
            bounds=[(-5, 5)] * 12,
            options={"maxiter": 100},
        )
        m = tri_hidden(opt.x)
        score = (filtering(tri[:test], *m)[0] - filtering(tri[:train], *m)[0]) / (
            test - train
        )
        paths.append(
            dict(
                model="HMM 3",
                params=opt.x.tolist(),
                validation=score,
                success=bool(opt.success),
            )
        )
        if best is None or score < best[0]:
            best = score, m
    m = best[1]
    result["HMM 3"] = (filtering(tri, *m)[0] - filtering(tri[: test + 1], *m)[0]) / (
        n - test - 1
    )
    Path("evidence/advanced.json").write_text(
        json.dumps(
            dict(
                folds=folds,
                qutrit=dict(
                    threshold=0.002,
                    states=["up", "neutral", "down"],
                    test_n=n - test - 1,
                    scores=result,
                    matrices={k: v.tolist() for k, v in models.items()},
                    fits=paths,
                ),
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
