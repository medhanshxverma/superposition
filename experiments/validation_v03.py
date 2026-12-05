"""Execute the frozen v0.3 protocol from committed historical extracts."""

import argparse, csv, json, hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from .classical_v03 import hmm_candidates, markov, START_VECTORS
from .models import instrument, filtering, logloss
from .population import objective
from .validation_v02 import starts

BOUNDS = [(0, 1.57), (0, 1), (0, 1), (0, 0.999), (0.001, 0.999)]
GENERATORS = [
    "IID",
    "Markov",
    "persistent HMM",
    "fast HMM",
    "weak",
    "moderate",
    "strong",
    "projective",
    "alternating",
]
TRUE = {
    "weak": [0.47, 0.44, 0.35, 0.18, 0.25],
    "moderate": [0.73, 0.24, 0.13, 0.12, 0.58],
    "strong": [0.88, 0.18, 0.09, 0.08, 0.82],
    "projective": [0.73, 0.24, 0.13, 0.12, 1.0],
}


def dump(path, data):
    path.write_text(json.dumps(data, allow_nan=False, separators=(",", ":")) + "\n")


def projected(v, g, bounds):
    return float(np.max(np.abs(v - np.clip(v - g, *np.array(bounds).T))))


def fit_instrument(y, tr, x, method="L-BFGS-B", keep_trace=False, cap=150):
    def evaluate(v):
        return objective(y[:tr], v)

    trace = []

    def point(v):
        cost, grad = evaluate(v)
        trace.append(
            dict(parameters=list(v), train=cost, gradient_norm=float(np.max(abs(grad))))
        )

    if keep_trace:
        point(x)
    options = dict(maxiter=cap, ftol=1e-12)
    if method == "L-BFGS-B":
        options["gtol"] = 1e-7
    fit = minimize(
        evaluate,
        x,
        method=method,
        jac=True,
        bounds=BOUNDS,
        options=options,
        callback=point if keep_trace else None,
    )
    cost, g = evaluate(fit.x)
    pred = filtering(y, *instrument(fit.x))[1]
    return pred, dict(
        start=list(x),
        parameters=list(fit.x),
        train=cost,
        converged=bool(fit.success),
        message=str(fit.message),
        iterations=int(fit.nit),
        evaluations=int(fit.nfev),
        gradient_norm=float(np.max(abs(g))),
        projected_norm=projected(fit.x, g, BOUNDS),
        trace=trace,
    )


def analyze(y, tr, va, oracle=None):
    vs = slice(tr + 1, va)
    ts = slice(va + 1, None)
    candidates = {}

    def add(name, rows, require_success=False):
        records = []
        ps = []
        for p, rec in rows:
            if np.any(~np.isfinite(p)) or np.any((p < 0) | (p > 1)):
                raise ValueError("Invalid model probabilities: " + name)
            rec["validation"] = float(logloss(p[vs], y[vs]).mean())
            records.append(rec)
            ps.append(p)
        eligible = [
            i
            for i, r in enumerate(records)
            if np.isfinite(r["validation"]) and (not require_success or r["converged"])
        ]
        fallback = not eligible
        if fallback:
            eligible = [
                i for i, r in enumerate(records) if np.isfinite(r["validation"])
            ]
        idx = min(eligible, key=lambda i: records[i]["validation"])
        candidates[name] = (records, idx, ps[idx][ts], fallback)

    add("Fair coin", [(np.full(len(y), 0.5), {})])
    add("Frequency", [(np.full(len(y), (np.sum(y[:tr] == 0) + 0.5) / (tr + 1)), {})])
    for order in [1, 3, 5]:
        add(
            f"Markov {order}",
            [(markov(y, tr, order, a), dict(alpha=a)) for a in [0.5, 2, 8]],
        )
    for k in [2, 3, 4]:
        add(f"HMM {k}", hmm_candidates(y, tr, k))
    classical = min(
        candidates, key=lambda k: candidates[k][0][candidates[k][1]]["validation"]
    )
    add(
        "Instrument",
        (fit_instrument(y, tr, np.abs(x)) for x in START_VECTORS["instrument"]),
        True,
    )
    scores = {}
    probs = {}
    fits = {}
    for name, (records, idx, p, fallback) in candidates.items():
        loss = logloss(p, y[ts])
        probs[name] = p
        scores[name] = dict(logloss=loss.mean(), brier=np.mean((p - (y[ts] == 0)) ** 2))
        if oracle is not None:
            scores[name]["oracle_mae"] = np.mean(abs(p - oracle[ts]))
        fits[name] = dict(selected=idx, fallback=fallback, runs=records)
    return (
        dict(
            train=tr,
            validation=va - tr,
            test_origins=len(y) - va - 1,
            classical=classical,
            scores=scores,
            fits=fits,
        ),
        probs,
    )


def intervals(diff):
    result = []
    for b in [5, 20, 40]:
        rng = np.random.default_rng(30303)
        idx = rng.integers(
            0, len(diff) - b + 1, size=(2000, int(np.ceil(len(diff) / b)))
        )
        indices = (idx[:, :, None] + np.arange(b)).reshape(2000, -1)[:, : len(diff)]
        means = diff[indices].mean(axis=1)
        result.append(
            dict(
                block=b,
                ordinary=np.quantile(means, [0.025, 0.975]).tolist(),
                adjusted=np.quantile(means, [0.0125, 0.9875]).tolist(),
            )
        )
    return result


def historical(out):
    result = {}
    for name in ["Treasury10", "BTC"]:
        with open(f"datasets/v03/{name}.csv") as f:
            rows = list(csv.reader(f))[1:]
        days = np.array([r[0] for r in rows])[1:]
        y = (np.diff([float(r[1]) for r in rows]) < 0).astype(int)
        tr, va = [
            int(np.searchsorted(days, date, side="right"))
            for date in ["2022-12-31", "2024-12-31"]
        ]
        r, ps = analyze(y, tr, va)
        target = y[va + 1 :]
        diff = logloss(ps["Instrument"], target) - logloss(ps[r["classical"]], target)
        r.update(
            delta=diff.mean(),
            intervals=intervals(diff),
            first_target=days[va + 1],
            last_target=days[-1],
        )
        result[name] = r
        with (out / (name + ".csv")).open("w") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["origin", "target", "symbol", *ps])
            w.writerows(zip(days[va:-1], days[va + 1 :], target, *ps.values()))
    dump(out / "historical.json", result)


def synth(g, n, rep):
    seq = [30303, GENERATORS.index(g), [300, 900, 1800].index(n), rep]
    rng = np.random.default_rng(np.random.SeedSequence(seq))
    y = np.empty(n, dtype=int)
    truth = np.empty(n)
    if g in TRUE:
        maps, mass, s = instrument(TRUE[g])
    hidden = 0.5
    for t in range(n):
        if g in TRUE:
            p = mass @ (maps[0] @ s)
        elif g in ["persistent HMM", "fast HMM"]:
            a, b = (0.03, 0.08) if g.startswith("persistent") else (0.41, 0.48)
            hidden = hidden * (1 - a) + (1 - hidden) * b
            p = 0.84 * hidden + 0.17 * (1 - hidden)
        elif g == "Markov":
            p = 0.5 if t == 0 else [0.76, 0.32][y[t - 1]]
        elif g == "alternating":
            p = [0.28, 0.72][(t // 70) % 2]
        else:
            p = 0.5
        truth[t] = p
        y[t] = int(rng.random() >= p)
        if g in TRUE:
            s = maps[y[t]] @ s
            s /= mass @ s
        elif g.endswith("HMM"):
            hidden *= (0.84 if y[t] == 0 else 0.16) / (p if y[t] == 0 else 1 - p)
    return y, truth, seq


def recovery(out):
    records = []
    for g in GENERATORS:
        for n in [300, 900, 1800]:
            for i in range(8):
                y, oracle, stream = synth(g, n, i)
                r, _ = analyze(y, 3 * n // 5, 4 * n // 5, oracle)
                records.append(
                    dict(
                        generator=g,
                        n=n,
                        stream=stream,
                        true_parameters=TRUE.get(g),
                        symbols_sha256=hashlib.sha256(
                            y.astype("uint8").tobytes()
                        ).hexdigest(),
                        **r,
                    )
                )
    dump(out / "recovery.json", records)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("job", choices=["historical", "recovery"])
    p.add_argument("out", type=Path)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    (historical if a.job == "historical" else recovery)(a.out)
