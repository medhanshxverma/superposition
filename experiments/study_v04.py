"""Execute the frozen v0.4 protocol. The historical extract is never used for tuning."""

import argparse, csv, json, platform
from pathlib import Path
import numpy as np
from .optimize_v04 import fit, predict, decode
from .classical_v03 import markov
from .models import logloss
from .population import instrument
from .validation_v03 import dump
from .validation_v02 import datasets

GENERATORS = ["fair", "weak", "strong", "persistent"]
PARAM = {
    "weak": [0.43, 0.37, 0.21, 0.13, 0.17],
    "strong": [0.79, 0.41, 0.06, 0.07, 0.86],
}


def generator(g):
    if g in PARAM:
        return instrument(PARAM[g])
    A = np.array([[0.96, 0.04], [0.09, 0.91]])
    e = np.array([0.83, 0.18]) if g == "persistent" else np.array([0.5, 0.5])
    return hmm_maps(A, e)


def hmm_maps(A, e):
    return (
        np.array([A.T * z for z in (e, 1 - e)]),
        np.ones(len(e)),
        np.ones(len(e)) / len(e),
    )


def generate(g, n, i):
    rng = np.random.default_rng([40404, GENERATORS.index(g), [320, 960].index(n), i])
    maps, mass, state = generator(g)
    y = []
    truth = []
    for _ in range(n):
        p = mass @ (maps[0] @ state)
        j = int(rng.random() >= p)
        truth.append(p)
        y.append(j)
        state = maps[j] @ state
        state /= mass @ state
    return np.array(y), np.array(truth)


def words(model, depth=8):
    maps, mass, state = model
    states = state[None, :]
    levels = []
    for _ in range(depth):
        states = np.stack(
            [np.einsum("ij,kj->ik", states, op) for op in maps], axis=1
        ).reshape(-1, len(state))
        levels.append(np.sum(states * mass, axis=1))
    return levels


def compare_words(model, oracle):
    a, b = words(model), words(oracle)

    # Conditional P(0 | history) for six-symbol histories sharing a two-bit suffix.
    def condition(levels):
        return levels[6][::2] / levels[5]

    ca, cb = condition(a), condition(b)
    return dict(
        tv=[float(np.abs(v - w).sum() / 2) for v, w in zip(a, b)],
        max_word_error=float(np.max(abs(a[-1] - b[-1]))),
        conditional_mae=float(b[5] @ abs(ca - cb)),
        matched_suffix_range=float(max(np.ptp(ca[i::4]) for i in range(4))),
        depth4=a[3].tolist(),
        hankel=np.linalg.svd(a[5].reshape(8, 8), compute_uv=False).tolist(),
    )


def bootstrap(diff):
    result = []
    for b in (5, 20, 40):
        rng = np.random.default_rng(40404)
        starts = rng.integers(
            len(diff) - b + 1, size=(2000, int(np.ceil(len(diff) / b)))
        )
        indices = (starts[:, :, None] + np.arange(b)).reshape(2000, -1)[:, : len(diff)]
        result.append(
            dict(
                length=b,
                limits=np.quantile(
                    diff[indices].mean(axis=1), [0.0125, 0.025, 0.975, 0.9875]
                ).tolist(),
            )
        )
    return result


def study(y, tr, va, oracle=None, source=None):
    ps = {}
    fits = {}
    val = {}
    models = {}

    def add(name, candidates):
        winner = min(
            range(len(candidates)), key=lambda i: candidates[i][0]["validation"]
        )
        rec, p = candidates[winner]
        ps[name] = p
        val[name] = rec["validation"]
        fits[name] = dict(selected=winner, runs=[r for r, _ in candidates])
        return rec

    def simple(p, **info):
        return (
            dict(
                validation=float(logloss(p[tr + 1 : va], y[tr + 1 : va]).mean()), **info
            ),
            p,
        )

    add("Fair coin", [simple(np.full(len(y), 0.5))])
    add("Frequency", [simple(np.full(len(y), ((y[:tr] == 0).sum() + 0.5) / (tr + 1)))])
    for order in (1, 3, 5):
        add(
            f"Markov {order}",
            [simple(markov(y, tr, order, a), alpha=a) for a in (0.5, 2, 8)],
        )
    for k in (2, 3, 4, 0):
        group = []
        for method in (["EM", "SQUAREM", "L-BFGS-B"] if k else ["L-BFGS-B"]):
            for start in range(2):
                rec = fit(y, tr, va, k, method, start)
                group.append((rec, predict(y, np.array(rec["parameters"]), k)))
        name = f"HMM {k}" if k else "Instrument"
        rec = add(name, group)
        v = np.array(rec["parameters"])
        models[name] = hmm_maps(*decode(v, k)) if k else instrument(v)
    classical = min((k for k in val if k != "Instrument"), key=val.get)
    ts = slice(va + 1, None)
    scores = {}
    for name, p in ps.items():
        assert np.isfinite(p).all() and np.all((p >= 0) & (p <= 1))
        scores[name] = dict(
            nll=float(logloss(p[ts], y[ts]).mean()),
            brier=float(np.mean((p[ts] - (y[ts] == 0)) ** 2)),
        )
        if oracle is not None:
            scores[name]["oracle_mae"] = float(np.mean(abs(p[ts] - oracle[ts])))
    row = dict(
        train=tr,
        validation=va - tr - 1,
        test=len(y) - va - 1,
        classical=classical,
        fits=fits,
        scores=scores,
    )
    if source:
        row["words"] = {
            name: compare_words(m, generator(source)) for name, m in models.items()
        }
        row["words"]["Oracle"] = compare_words(generator(source), generator(source))
    else:
        diff = logloss(ps["Instrument"][ts], y[ts]) - logloss(ps[classical][ts], y[ts])
        row.update(delta=diff.mean(), bootstrap=bootstrap(diff))
    return row, {name: p[ts] for name, p in ps.items()}


def run(out):
    out.mkdir(parents=True, exist_ok=True)
    y, _ = generate("weak", 320, 0)
    for k in [2, 0]:
        fit(y, 160, 240, k, "L-BFGS-B", 0, 8)
    with open("datasets/v04/ETH.csv") as f:
        rows = list(csv.reader(f))[1:]
    days = np.array([r[0] for r in rows[1:]])
    y = (np.diff([float(r[1]) for r in rows]) < 0).astype(int)
    tr, va = np.searchsorted(days, ["2023", "2026"])
    record, ps = study(y, int(tr), int(va))
    dump(out / "ETH.json", record)
    with (out / "predictions-ETH.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["origin", "target", "symbol", *ps])
        w.writerows(zip(days[va:-1], days[va + 1 :], y[va + 1 :], *ps.values()))
    recovery = []
    for g in GENERATORS:
        for n in (320, 960):
            for i in range(4):
                y, oracle = generate(g, n, i)
                r, _ = study(y, 3 * n // 5, 4 * n // 5, oracle, g)
                r.update(generator=g, n=n, rep=i)
                recovery.append(r)
    dump(out / "recovery.json", recovery)
    diagnostic = {}
    for series in ["BTC", "Treasury10"]:
        rows = list(csv.reader(open(f"datasets/v03/{series}.csv")))[1:]
        rows = [r for r in rows if r[0] < "2025"]
        y = (np.diff([float(r[1]) for r in rows]) < 0).astype(int)
        tr = sum(r[0] < "2023" for r in rows[1:])
        diagnostic[series] = {}
        for k in (2, 3, 4, 0):
            diagnostic[series][str(k)] = [
                fit(y, tr, len(y), k, m, i, 4096)
                for m in (["EM", "SQUAREM", "L-BFGS-B"] if k else ["L-BFGS-B"])
                for i in range(2)
            ]
    dump(out / "development.json", diagnostic)
    dump(
        out / "platform.json",
        dict(
            system=platform.system(),
            arch=platform.machine(),
            python=platform.python_version(),
            numpy=np.__version__,
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    run(p.parse_args().out)
