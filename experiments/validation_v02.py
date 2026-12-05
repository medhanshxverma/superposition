"""Prespecified v0.2 study. All paths are relative to the repository root."""

import argparse
import csv
import json
from pathlib import Path
import numpy as np
from numba import njit
from scipy.optimize import minimize
from .models import (
    hidden,
    legacy_instrument as instrument,
    context_probs,
    context_forecast,
    filtering,
    latent_forecast,
    logloss,
)

OUT = Path("evidence/v02")
FACTORIES = {"HMM": hidden, "Instrument": instrument}
BOUNDS = {
    "HMM": [(0.001, 0.999)] * 4,
    "Instrument": [(0, 1.57), (-1, 1), (0, 1), (0, 0.999), (0.001, 0.999)],
}
STARTS = {
    "HMM": [(0.1, 0.15, 0.8, 0.2), (0.35, 0.25, 0.3, 0.7)],
    "Instrument": [(0.4, 0.1, 0.12, 0.1, 0.7), (0.85, -0.3, 0.4, 0.2, 0.4)],
}
GENERATORS = [
    "IID",
    "Markov",
    "persistent-HMM",
    "fast-HMM",
    "eta-0",
    "eta-0.35",
    "eta-0.70",
    "eta-1",
    "alternating",
]


@njit(cache=True)
def sequential_nll(y, maps, mass, initial):
    state = initial.copy()
    new = np.empty_like(state)
    nll = 0.0
    for symbol in y:
        total = 0.0
        for i in range(len(state)):
            x = 0.0
            for j in range(len(state)):
                x += maps[symbol, i, j] * state[j]
            new[i] = x
            total += mass[i] * x
        if total <= 0 or not np.isfinite(total):
            return np.inf
        nll -= np.log(total)
        for i in range(len(state)):
            state[i] = new[i] / total
    return nll


def starts(key):
    rng = np.random.default_rng(20202)
    return list(STARTS[key]) + [
        tuple(
            rng.uniform(l + 0.05 * (u - l), u - 0.05 * (u - l)) for l, u in BOUNDS[key]
        )
        for _ in range(2)
    ]


def fit_family(y, tr, va, key):
    family = FACTORIES[key]
    runs = []
    for x in starts(key):
        opt = minimize(
            lambda v: sequential_nll(y[:tr], *family(v)) / tr,
            x,
            bounds=BOUNDS[key],
            method="L-BFGS-B",
            options={"maxiter": 150},
        )
        model = family(opt.x)
        nll, pred, _ = filtering(y[:va], *model)
        score = (
            float(logloss(pred[tr + 1 :], y[tr + 1 : va]).mean())
            if np.isfinite(nll)
            else None
        )
        runs.append(
            dict(
                start=x,
                parameters=opt.x.tolist(),
                converged=bool(opt.success),
                message=str(opt.message),
                nfev=opt.nfev,
                iterations=opt.nit,
                train_nll=float(opt.fun * tr),
                validation=score,
            )
        )
    usable = [
        i
        for i, r in enumerate(runs)
        if r["validation"] is not None and np.isfinite(r["validation"])
    ]
    converged = [i for i in usable if runs[i]["converged"]]
    winner = min(converged or usable, key=lambda i: runs[i]["validation"])
    return family(runs[winner]["parameters"]), dict(
        runs=runs, winner=winner, fallback=not bool(converged)
    )


def datasets(name, lag):
    with open(f"datasets/v02/{name}.csv") as f:
        rows = list(csv.reader(f))[1:]
    dates = np.array([r[0] for r in rows])
    v = np.array([float(r[1]) for r in rows])
    if name == "US-equity":
        ret = np.log1p(v)
        bounds = (1959, 1985)
    else:
        ret = np.diff(np.log(v))
        dates = dates[1:]
        bounds = (2016, 2020)
    summed = np.convolve(ret, np.ones(lag), "valid")
    dates = dates[lag - 1 :]
    y = (summed < 0).astype(int)
    tr, va = [
        int(np.searchsorted(dates, str(b) + "-12-31", side="right")) for b in bounds
    ]
    return dates, y, tr, va


def block_ci(diff, block):
    rng = np.random.default_rng(20202)
    n = len(diff)
    start = rng.integers(0, n - block + 1, size=(1000, int(np.ceil(n / block))))
    idx = (start[:, :, None] + np.arange(block)).reshape(1000, -1)[:, :n]
    draws = diff[idx].mean(axis=1)
    q = np.quantile(draws, [0.025, 0.975, 0.05 / 6, 1 - 0.05 / 6])
    return dict(block=block, lo=q[0], hi=q[1], family_lo=q[2], family_hi=q[3])


def probabilities(p):
    if not np.isfinite(p).all() or p.min() < -1e-10 or p.max() > 1 + 1e-10:
        raise ValueError("Invalid probability")
    return np.clip(p, 0, 1)


def historical(out):
    result = {}
    for name in ["GBP", "JPY", "US-equity"]:
        for lag in [1, 5]:
            dates, y, tr, va = datasets(name, lag)
            key = f"{name}-{lag}"
            models = {}
            fits = {}
            for k in FACTORIES:
                models[k], fits[k] = fit_family(y, tr, va, k)
            contexts = {"Constant 50%": np.full(4, 0.5), **context_probs(y, tr)}
            rows = []
            score = []
            unc = []
            for h in ([1, 2, 5] if name == "US-equity" else [1, 5, 20]):
                ix = np.arange(va, len(y) - h)
                target = y[ix + h]
                predictions = {
                    k: probabilities(context_forecast(v, y, h)[ix])
                    for k, v in contexts.items()
                }
                predictions.update(
                    {
                        k: probabilities(latent_forecast(y, v, h)[ix])
                        for k, v in models.items()
                    }
                )
                for k, p in predictions.items():
                    loss = logloss(p, target).mean()
                    score.append(
                        dict(
                            h=h,
                            model=k,
                            n=len(ix),
                            logloss=loss if np.isfinite(loss) else "Infinity",
                            brier=np.mean((p - (target == 0)) ** 2),
                        )
                    )
                diff = logloss(predictions["Instrument"], target) - logloss(
                    predictions["HMM"], target
                )
                unc.append(
                    dict(
                        h=h,
                        delta=diff.mean(),
                        intervals=[
                            block_ci(diff, b)
                            for b in ((2, 4, 8) if name == "US-equity" else (5, 20, 60))
                        ],
                    )
                )
                for i, t in enumerate(ix):
                    rows.append(
                        [
                            dates[t],
                            dates[t + h],
                            h,
                            int(target[i]),
                            *[p[i] for p in predictions.values()],
                        ]
                    )
            with (out / f"predictions-{key}.csv").open("w") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(["origin", "target", "h", "symbol", *predictions])
                w.writerows(rows)
            result[key] = dict(
                name=name,
                lag=lag,
                train=tr,
                validation=va - tr,
                test=len(y) - va,
                first_target=dates[va + 1],
                last_target=dates[-1],
                fits=fits,
                scores=score,
                uncertainty=unc,
            )
    (out / "historical.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


def generate(name, n, seed):
    rng = np.random.default_rng(seed)
    labels = []
    truth = []
    model = None
    if name.endswith("HMM"):
        model = hidden(
            [0.06, 0.11, 0.83, 0.2]
            if name.startswith("persistent")
            else [0.43, 0.48, 0.83, 0.2]
        )
    elif name.startswith("eta-"):
        model = instrument([0.73, -0.24, 0.13, 0.12, float(name[4:])])
    if model is not None:
        maps, mass, state = model
    for i in range(n):
        if model is not None:
            p = float(mass @ (maps[0] @ state))
        elif name == "Markov":
            p = 0.5 if not i else [0.73, 0.34][labels[-1]]
        elif name == "alternating":
            p = [0.3, 0.7][(i // 100) % 2]
        else:
            p = 0.5
        outcome = int(rng.random() >= p)
        truth.append(p)
        labels.append(outcome)
        if model is not None:
            state = maps[outcome] @ state
            state /= mass @ state
    return np.array(labels), np.array(truth)


def recovery(out):
    records = []
    for name in GENERATORS:
        for n in (400, 1200):
            for seed in range(2101, 2107):
                y, truth = generate(name, n, seed)
                tr = 3 * n // 5
                va = 4 * n // 5
                pred = {}
                fits = {}
                for key in FACTORIES:
                    model, fits[key] = fit_family(y, tr, va, key)
                    pred[key] = probabilities(latent_forecast(y, model, 1)[va:-1])
                target = y[va + 1 :]
                oracle = truth[va + 1 :]
                loss = {k: float(logloss(p, target).mean()) for k, p in pred.items()}
                records.append(
                    dict(
                        generator=name,
                        n=n,
                        seed=seed,
                        origins=len(target),
                        fits=fits,
                        loss=loss,
                        delta=loss["Instrument"] - loss["HMM"],
                        oracle_mae={
                            k: np.mean(abs(p - oracle)) for k, p in pred.items()
                        },
                        oracle_logloss=logloss(oracle, target).mean(),
                        coin=np.log(2),
                    )
                )
    (out / "recovery.json").write_text(json.dumps(records, allow_nan=False) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("study", choices=["historical", "recovery"])
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    (historical if args.study == "historical" else recovery)(args.out)
