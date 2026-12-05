"""Independently check the ridge solver's four context probabilities using a grouped likelihood."""

import json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from experiments.models import context_probs


def check(y):
    train = 3 * len(y) // 5
    contexts = np.array([[1, 0, 0], [1, 0, 1], [1, 1, 0], [1, 1, 1]])
    counts = np.zeros((4, 2))
    np.add.at(counts, (2 * y[: train - 2] + y[1 : train - 1], y[2:train]), 1)

    def objective(beta):
        logits = np.einsum("ij,j->i", contexts, beta)
        cost = (
            counts.sum(axis=1) * np.logaddexp(0, logits) - counts[:, 1] * logits
        ).sum() + sum(beta[1:] ** 2) / 2
        res = counts.sum(axis=1) * expit(logits) - counts[:, 1]
        return cost, np.einsum("i,ij->j", res, contexts) + np.r_[0.0, beta[1:]]

    opt = minimize(objective, [0.0, 0.0, 0.0], jac=True, tol=1e-10)
    ref = 1 - expit(np.einsum("ij,j->i", contexts, opt.x))
    return float(np.abs(ref - context_probs(y, train)["Ridge logistic"]).max())


if __name__ == "__main__":
    import csv

    studies = json.loads(Path("evidence/study.json").read_text())
    errors = {}
    for name in studies:
        if name in ("OrderFlow", "ECB"):
            is_ecb = name == "ECB"
            source = "ecb-usd-eur" if is_ecb else "orderflow"
            key = "usd_per_eur" if is_ecb else "price_ticks"
            y = (
                np.diff(
                    [
                        float(r[key])
                        for r in csv.DictReader(open(f"datasets/{source}.csv"))
                    ]
                )
                < 0
            ).astype(int)
        else:
            y = np.loadtxt(f"datasets/{name}.csv", delimiter=",", skiprows=1)[
                :, 0
            ].astype(int)
        errors[name] = check(y)
    assert max(errors.values()) < 0.001
    Path("evidence/solver-check.json").write_text(json.dumps(errors, indent=2))
