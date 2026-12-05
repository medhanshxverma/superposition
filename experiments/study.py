import csv, json, hashlib
from pathlib import Path
import numpy as np
from .models import *
from .models import legacy_instrument as instrument
from sklearn.metrics import confusion_matrix

N = 1200


def synth(index):
    rng = np.random.default_rng(731 + index)
    model = instrument([0.73, -0.24, 0.13, 0.12, 1 if index == 4 else 0.68])
    maps, mass, state = model
    labels = []
    truth = []
    z = 0
    for t in range(N):
        last = labels[-1] if labels else 0
        prev = labels[-2] if len(labels) > 1 else 0
        if index == 0:
            p = 0.55
        if index == 1:
            p = [0.73, 0.34][last]
        if index == 2:
            p = [0.87, 0.25, 0.18, 0.79][2 * prev + last]
        if index == 3:
            if t == 0:
                belief = np.array([0.5, 0.5])
                hm, hv, _ = hidden([0.08, 0.13, 0.83, 0.19])
            p = hv @ (hm[0] @ belief)
        if index in (4, 5):
            p = mass @ (maps[0] @ state)
        if index == 6:
            p = 0.5 + 0.3 * np.sin(t / 70)
        if index == 7:
            p = [0.75, 0.28, 0.61][min(2, 3 * t // N)]
        j = int(rng.random() >= p)
        labels.append(j)
        truth.append(p)
        if index == 3:
            belief = hm[j] @ belief
            belief /= sum(belief)
        if index in (4, 5):
            state = maps[j] @ state
            state /= mass @ state
    return np.array(labels), np.array(truth)


def intervals(diff, block):
    rng = np.random.default_rng(731)
    n = len(diff)
    length = min(n, block)
    starts = rng.integers(0, n - length + 1, (500, int(np.ceil(n / length))))
    indices = (starts[:, :, None] + np.arange(length)).reshape(500, -1)[:, :n]
    values = diff[indices].mean(axis=1)
    return dict(
        block=length,
        lo=float(np.quantile(values, 0.025)),
        hi=float(np.quantile(values, 0.975)),
        draws=values.tolist(),
    )


def evaluate(name, y, truth=None, fold=None):
    n = len(y)
    train = 3 * n // 5
    val = 4 * n // 5
    simple = context_probs(y, train)
    runs = {}
    models = {}
    for key, factory in [("HMM", hidden), ("Instrument", instrument)]:
        models[key], runs[key] = latent(y, train, val, factory)
    results = []
    path = []
    uncertainty = []
    for h in (1, 5, 10, 20):
        idx = np.arange(val, n - h)
        if len(idx) == 0:
            continue
        target = y[idx + h]
        forecasts = {k: context_forecast(v, y, h)[idx] for k, v in simple.items()}
        forecasts.update({k: latent_forecast(y, v, h)[idx] for k, v in models.items()})
        for k, p in forecasts.items():
            assert np.all((p >= -1e-12) & (p <= 1 + 1e-12))
            p = np.clip(p, 0, 1)
            loss = logloss(p, target)
            bins = []
            for b in range(10):
                take = np.minimum((10 * p).astype(int), 9) == b
                if take.any():
                    bins.append(
                        [
                            int(take.sum()),
                            float(p[take].mean()),
                            float((target[take] == 0).mean()),
                        ]
                    )
            results.append(
                dict(
                    model=k,
                    h=h,
                    n=len(idx),
                    logloss=(
                        float(loss.mean()) if np.isfinite(loss).all() else "Infinity"
                    ),
                    brier=float(((p - (target == 0)) ** 2).mean()),
                    confusion=confusion_matrix(
                        target, (p < 0.5).astype(int), labels=[0, 1]
                    ).tolist(),
                    bins=bins,
                    oracle_mae=(
                        float(abs(p - truth[idx + 1]).mean())
                        if truth is not None and h == 1
                        else None
                    ),
                )
            )
        diff = logloss(forecasts["Instrument"], target) - logloss(
            forecasts["HMM"], target
        )
        uncertainty.append(
            dict(
                h=h,
                mean=float(diff.mean()),
                intervals=[intervals(diff, b) for b in (20, 40)],
            )
        )
        for i, t in enumerate(idx):
            path.append(
                [int(t), h, int(target[i]), *[float(p[i]) for p in forecasts.values()]]
            )
    with open("evidence/predictions-" + name + ".csv", "w") as f:
        out = csv.writer(f)
        out.writerow(["origin", "h", "observed", *forecasts])
        out.writerows(path)
    return dict(
        n=n,
        train_stop=train,
        test_start=val,
        results=results,
        runs=runs,
        uncertainty=uncertainty,
    )


def main():
    results = {}
    for i, name in enumerate(
        [
            "iid",
            "markov",
            "order2",
            "hidden",
            "projective",
            "partial",
            "periodic",
            "breaks",
        ]
    ):
        y, truth = synth(i)
        np.savetxt(
            "datasets/" + name + ".csv",
            np.column_stack([y, truth]),
            delimiter=",",
            fmt=["%d", "%.17g"],
            header="symbol,oracle_p0",
            comments="",
        )
        results[name] = evaluate(name, y, truth)
    for name, file, key in [
        ("ECB", "ecb-usd-eur", "usd_per_eur"),
        ("OrderFlow", "orderflow", "price_ticks"),
    ]:
        data = list(csv.DictReader(open("datasets/" + file + ".csv")))
        y = (np.diff([float(r[key]) for r in data]) < 0).astype(int)
        results[name] = evaluate(name, y)
    Path("evidence/study.json").write_text(
        json.dumps(results, default=lambda x: x.item(), allow_nan=False)
    )


if __name__ == "__main__":
    main()
