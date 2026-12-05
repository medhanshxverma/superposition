"""Secondary analyses, designed after opening the primary results."""

import csv, json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, ndtr
from numba import njit
from .models import legacy_instrument as instrument, hidden, latent, latent_forecast, logloss


@njit
def switch_filter(ret, v):
    a, b, mu0, mu1, ar0, ar1, s0, s1 = v
    state = 0.5
    ll = 0.0
    out = np.empty(len(ret))
    last = 0.0
    for i, r in enumerate(ret):
        prior = state * (1 - a) + (1 - state) * b
        m0 = mu0 + ar0 * last
        m1 = mu1 + ar1 * last
        l0 = np.log(prior) - np.log(s0) - 0.5 * ((r - m0) / s0) ** 2
        l1 = np.log1p(-prior) - np.log(s1) - 0.5 * ((r - m1) / s1) ** 2
        norm = np.logaddexp(l0, l1)
        ll += norm - 0.5 * np.log(2 * np.pi)
        state = np.exp(l0 - norm)
        out[i] = state
        last = r
    return ll, out


def switching(r, tr, val):
    rows = []
    choices = []
    for start in [
        [0.1, 0.1, 0, 0, 0.05, -0.05, 0.55, 1.5],
        [0.2, 0.15, 0.15, -0.1, -0.15, 0.1, 1.4, 0.65],
    ]:
        fit = minimize(
            lambda v: -switch_filter(r[:tr], v)[0] / tr,
            start,
            bounds=[(0.001, 0.999)] * 2
            + [(-2, 2)] * 2
            + [(-0.99, 0.99)] * 2
            + [(0.04, 6)] * 2,
        )
        a, b, m0, m1, ar0, ar1, s0, s1 = fit.x
        _, state = switch_filter(r, fit.x)
        prior = state * (1 - a) + (1 - state) * b
        pred = prior * ndtr((m0 + ar0 * r) / s0) + (1 - prior) * ndtr(
            (m1 + ar1 * r) / s1
        )
        score = logloss(pred[tr : val - 1], (r[tr + 1 : val] < 0).astype(int)).mean()
        rows.append(
            dict(
                params=fit.x.tolist(),
                validation_logloss=score,
                converged=bool(fit.success),
                message=str(fit.message),
            )
        )
        choices.append((score, pred))
    return min(choices, key=lambda x: x[0])[1], rows


def main():
    prices = [
        float(r["usd_per_eur"])
        for r in csv.DictReader(open("datasets/ecb-usd-eur.csv"))
    ]
    ret = np.diff(np.log(prices))
    n = len(ret)
    tr = 3 * n // 5
    val = 4 * n // 5
    scale = np.std(ret[:tr])
    r = ret / scale
    y = (r < 0).astype(int)
    pred, rows = switching(r, tr, val)
    target = y[val + 1 :]
    # Rolling Markov baseline with train-independent half counts. Window chosen on validation.
    opts = []
    for window in (63, 126, 252):
        forecast = []
        for i in range(n):
            seg = y[max(0, i - window + 1) : i + 1]
            matched = seg[1:][seg[:-1] == seg[-1]]
            forecast.append(((matched == 0).sum() + 0.5) / (len(matched) + 1))
        f = np.array(forecast)
        opts.append((logloss(f[tr : val - 1], y[tr + 1 : val]).mean(), window, f))
    _, w, f = min(opts, key=lambda x: x[0])
    reps = []
    for mechanism in ("hidden", "partial"):
        for seed in range(801, 809):
            rng = np.random.default_rng(seed)
            mp, mass, state = (
                hidden([0.08, 0.13, 0.83, 0.19])
                if mechanism == "hidden"
                else instrument([0.73, -0.24, 0.13, 0.12, 0.68])
            )
            truth = []
            seq = []
            for i in range(1200):
                prob = mass @ (mp[0] @ state)
                j = int(rng.random() >= prob)
                truth.append(prob)
                seq.append(j)
                state = mp[j] @ state
                state /= mass @ state
            seq = np.array(seq)
            for k, factory in [("HMM", hidden), ("Instrument", instrument)]:
                m, runs = latent(seq, 720, 960, factory)
                fitted = latent_forecast(seq, m, 1)[960:-1]
                reps.append(
                    dict(
                        mechanism=mechanism,
                        seed=seed,
                        model=k,
                        logloss=logloss(fitted, seq[961:]).mean(),
                        oracle_mae=np.abs(fitted - np.array(truth)[961:]).mean(),
                        converged=[r["success"] for r in runs],
                    )
                )
    result = dict(
        secondary=True,
        switching=dict(
            logloss=logloss(pred[val:-1], target).mean(), fits=rows, scale=scale
        ),
        rollingMarkov=dict(logloss=logloss(f[val:-1], target).mean(), window=w),
        replicates=reps,
    )
    Path("evidence/robustness.json").write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
