"""Hold rounded map inputs fixed to separate construction from scalar accumulation."""

import argparse, json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from .models import legacy_instrument, instrument, filtering, logloss
from .validation_v02 import starts, datasets, sequential_nll
from .validation_v03 import BOUNDS, fit_instrument, dump
from .population import objective

FIXTURE = Path("tests/fixtures/gbp-rounded-maps.json")


def make_fixture():
    fixed = []
    for x in starts("Instrument"):
        x = np.array(x)
        maps = []
        for d in [np.zeros(5), *np.eye(5) * 1e-8]:
            maps.append(legacy_instrument(x + d)[0].tolist())
        fixed.append(dict(parameters=x.tolist(), maps=maps))
    FIXTURE.parent.mkdir(exist_ok=True)
    dump(FIXTURE, fixed)


def run(out):
    _, y, tr, va = datasets("GBP", 1)
    matched = []
    for case in json.loads(FIXTURE.read_text()):
        v = np.array(case["parameters"])
        _, mass, s = legacy_instrument(v)
        local = []
        frozen = []
        map_errors = []
        for i, raw in enumerate(case["maps"]):
            d = np.zeros(5) if i == 0 else np.eye(5)[i - 1] * 1e-8
            maps = legacy_instrument(v + d)[0]
            map_errors.append(float(np.max(np.abs(maps - raw))))
            local.append(sequential_nll(y[:tr], maps, mass, s) / tr)
            frozen.append(sequential_nll(y[:tr], np.array(raw), mass, s) / tr)
        matched.append(
            dict(
                local=local,
                frozen=frozen,
                map_errors=map_errors,
                local_fd=((np.array(local[1:]) - local[0]) / 1e-8).tolist(),
                frozen_fd=((np.array(frozen[1:]) - frozen[0]) / 1e-8).tolist(),
            )
        )
    profile = []
    for g in np.linspace(0, 1, 11):
        rows = []
        for x in starts("Instrument")[:2]:
            idx = [0, 1, 3, 4]

            def expand(w):
                return np.array([w[0], w[1], g, w[2], w[3]])

            def f(w):
                cost, deriv = objective(y[:tr], expand(w))
                return cost, deriv[idx]

            opt = minimize(
                f,
                np.abs(x)[idx],
                jac=True,
                bounds=[BOUNDS[i] for i in idx],
                method="L-BFGS-B",
                options={"maxiter": 150, "ftol": 1e-12, "gtol": 1e-7},
            )
            v = expand(opt.x)
            pred = filtering(y, *instrument(v))[1]
            rows.append(
                dict(
                    train=opt.fun,
                    validation=logloss(pred[tr + 1 : va], y[tr + 1 : va]).mean(),
                    parameters=v.tolist(),
                    converged=bool(opt.success),
                    evaluations=int(opt.nfev),
                )
            )
        profile.append(
            dict(
                gamma=g,
                candidates=rows,
                selected=int(np.argmin([r["train"] for r in rows])),
            )
        )
    dump(out / "controls.json", dict(shared=matched, profile=profile))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--make-fixture", action="store_true")
    p.add_argument("out", type=Path)
    a = p.parse_args()
    if a.make_fixture:
        make_fixture()
    run(a.out)
