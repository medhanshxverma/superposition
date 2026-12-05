"""Forensic replay and matched optimizer controls on archived development data."""

import argparse, json, platform
from decimal import Decimal, localcontext
from pathlib import Path
import numpy as np
import scipy, numba, llvmlite
import mpmath as mp
from scipy.optimize import minimize
from scipy.special import expit, logit
from .models import legacy_instrument, instrument, filtering, logloss
from .population import objective
from .boundary_review import direct
from .validation_v02 import (
    sequential_nll,
    datasets,
    generate,
    starts,
    BOUNDS as OLD_BOUNDS,
)
from .validation_v03 import BOUNDS, dump, fit_instrument, projected, START_VECTORS


def defect():
    case = json.loads(Path("evidence/v02/boundary-review.json").read_text())["boundary"]
    y = generate("Markov", 400, 2102)[0][:240]
    v = case["parameters"]
    maps, _, s = legacy_instrument(v)
    p, eta = v[3:]
    a = b = 0.5
    trace = []
    first = None
    for i, j in enumerate(y, 1):
        aa = (a + p * b) * (1 + (1 - 2 * j) * eta) / 2
        bb = b * (1 - p) * (1 - (1 - 2 * j) * eta) / 2
        true = aa + bb
        a, b = aa / true, bb / true
        old_z = s[3]
        u = np.array([sum(row[k] * s[k] for k in range(4)) for row in maps[j]])
        q = u[0]
        trace.append(
            dict(
                step=i,
                symbol=int(j),
                prior_z=old_z,
                old_weight=q,
                pop_weight=true,
                posterior_bear=b,
            )
        )
        if q <= 0:
            break
        s = u / q
        if first is None and s[3] > 1:
            first = i
    with localcontext() as ctx:
        ctx.prec = 160
        pd, ed = map(Decimal.from_float, [p, eta])
        z = Decimal(0)
        ll = Decimal(0)
        for j in y:
            z = (1 - pd) * z + pd
            sign = 1 - 2 * int(j)
            w = (1 + sign * ed * z) / 2
            ll -= w.ln()
            z = (z + sign * ed) / (2 * w)
    return dict(
        case=case,
        symbols="".join(map(str, y)),
        first_nonphysical=first,
        trace=trace,
        compiled=str(sequential_nll(y, *legacy_instrument(v))),
        uncompiled=str(sequential_nll.py_func(y, *legacy_instrument(v))),
        corrected=sequential_nll(y, *instrument(v)),
        density=direct(y, v)[0],
        decimal160=float(ll),
        rare_outcome_amplification=(1 - p) * (1 + eta) / (1 - eta),
    )


def finite_gradient(y, v, bounds, h=2e-5):
    def f(x):
        return direct(y, x)[0] / len(y)

    v = np.asarray(v)
    out = []
    for i, (l, u) in enumerate(bounds):
        d = np.eye(len(v))[i] * h
        if v[i] - 2 * h < l:
            val = (-3 * f(v) + 4 * f(v + d) - f(v + 2 * d)) / (2 * h)
        elif v[i] + 2 * h > u:
            val = (3 * f(v) - 4 * f(v - d) + f(v - 2 * d)) / (2 * h)
        else:
            val = (f(v - 2 * d) - 8 * f(v - d) + 8 * f(v + d) - f(v + 2 * d)) / (12 * h)
        out.append(val)
    return np.array(out)


def precision_gradient(y, v, bounds):
    """Independent density recursion at 75 decimal digits, including one-sided derivatives."""

    def f(params):
        o, d, g, p, eta = params
        k = mp.sqrt(o * o + d * d / 4)
        sinc = mp.sin(k) / k if k else 1
        U = mp.matrix(
            [
                [mp.cos(k) - 1j * d * sinc / 2, -1j * o * sinc],
                [-1j * o * sinc, mp.cos(k) + 1j * d * sinc / 2],
            ]
        )
        rho = mp.eye(2) / 2
        cost = mp.mpf(0)
        for j in y:
            q = U * rho * U.H
            hi = (1 + (1 - 2 * int(j)) * eta) / 2
            lo = 1 - hi
            a = (q[0, 0].real + p * q[1, 1].real) * hi
            b = (1 - p) * q[1, 1].real * lo
            c = q[0, 1] * (1 - g) * mp.sqrt((1 - p) * hi * lo)
            prob = a + b
            rho = mp.matrix([[a, c], [mp.conj(c), b]]) / prob
            cost -= mp.log(prob)
        return cost / len(y)

    with mp.workdps(75):
        v = list(map(mp.mpf, v))
        h = mp.mpf("1e-20")
        ans = []
        for k, (lo, hi) in enumerate(bounds):

            def shifted(step):
                x = v.copy()
                x[k] += step
                return f(x)

            if v[k] == lo:
                diff = (-3 * f(v) + 4 * shifted(h) - shifted(2 * h)) / (2 * h)
            elif v[k] == hi:
                diff = (3 * f(v) - 4 * shifted(-h) + shifted(-2 * h)) / (2 * h)
            else:
                diff = (shifted(h) - shifted(-h)) / (2 * h)
            ans.append(float(diff))
        return np.array(ans)


def random_checks():
    rng = np.random.default_rng(31609)
    errors = []
    grad = []
    for i in range(256):
        v = np.array([rng.uniform(l, h) for l, h in BOUNDS])
        y = rng.integers(0, 2, size=rng.integers(8, 97))
        if i < 40:
            v[i % 5] = BOUNDS[i % 5][(i // 5) % 2]
        if 40 <= i < 48:
            v[4] = i % 2
        if 48 <= i < 56:
            v[3] = 1
        ll, p = direct(y, v)
        actual, pp, _ = filtering(y, *instrument(v))
        if not np.isfinite(ll):
            raise ValueError("Unexpected impossible test history")
        errors.append([abs(actual - ll), float(max(abs(pp - p)))])
        if i < 40 or 56 <= i < 80:
            g = objective(y, v)[1]
            fd = finite_gradient(y, v, BOUNDS)
            record = dict(
                parameters=v.tolist(),
                error=float(max(abs(g - fd))),
                analytic=g.tolist(),
                density_difference=fd.tolist(),
            )
            if record["error"] > 1e-6 or i in (0, 56):
                hp = precision_gradient(y, v, BOUNDS)
                record.update(
                    high_precision=hp.tolist(),
                    high_precision_error=float(max(abs(g - hp))),
                )
            grad.append(record)
    return dict(
        count=len(errors),
        max_nll=max(e[0] for e in errors),
        max_probability=max(e[1] for e in errors),
        gradient_checks=grad,
    )


def gbp():
    _, y, tr, va = datasets("GBP", 1)
    yt = y[:tr]
    bounds = OLD_BOUNDS["Instrument"]

    def old(v):
        return sequential_nll(yt, *legacy_instrument(v)) / tr

    def grad_old(v):
        v = np.array(v)
        out = []
        for i, (l, u) in enumerate(bounds):
            h = 1e-8 if v[i] + 1e-8 <= u else -1e-8
            d = np.eye(5)[i] * h
            out.append((old(v + d) - old(v)) / ((v + d)[i] - v[i]))
        return np.array(out)

    xs = START_VECTORS["instrument"]
    fixed = []
    runs = []
    for platform_name, folder in [("macOS", ""), ("Linux", "linux/")]:
        archived = json.loads(
            Path("evidence/v02/" + folder + "historical.json").read_text()
        )["GBP-1"]
        for i, r in enumerate(archived["fits"]["Instrument"]["runs"]):
            fixed.append((platform_name + " candidate " + str(i + 1), r["parameters"]))
    fixed = [("start " + str(i + 1), list(x)) for i, x in enumerate(xs)] + fixed
    probes = []
    for label, v in fixed:
        val, g = objective(yt, v)
        ll, dp = direct(y, v)
        pp = filtering(y, *instrument(v))[1]
        probes.append(
            dict(
                label=label,
                parameters=v,
                legacy=old(v),
                legacy_python=sequential_nll.py_func(yt, *legacy_instrument(v)) / tr,
                stable=val,
                density=direct(yt, v)[0] / tr,
                analytic=g.tolist(),
                legacy_fd=grad_old(v).tolist(),
                density_fd=finite_gradient(yt, v, bounds).tolist(),
                last_p=pp[-1],
                max_p_error=float(max(abs(pp - dp))),
            )
        )
    for i, x in enumerate(xs):
        native = starts("Instrument")[i]
        trace = []

        def record(v):
            trace.append(
                dict(
                    parameters=list(v),
                    train=old(v),
                    gradient_norm=float(np.max(abs(grad_old(v)))),
                )
            )

        record(native)
        opt = minimize(
            old,
            native,
            bounds=bounds,
            method="L-BFGS-B",
            callback=record,
            options={"maxiter": 150},
        )
        pred = filtering(y, *legacy_instrument(opt.x))[1]
        runs.append(
            dict(
                method="Archived FD",
                start_id=i,
                start=list(native),
                parameters=opt.x.tolist(),
                converged=bool(opt.success),
                message=str(opt.message),
                train=opt.fun,
                evaluations=int(opt.nfev),
                iterations=int(opt.nit),
                gradient_norm=float(max(abs(opt.jac))),
                projected_norm=projected(opt.x, opt.jac, bounds),
                trace=trace,
                validation=logloss(pred[tr + 1 : va], y[tr + 1 : va]).mean(),
                test=logloss(pred[va + 1 :], y[va + 1 :]).mean(),
            )
        )
        trace = []
        record(x)
        exact = minimize(
            old,
            x,
            bounds=bounds,
            method="L-BFGS-B",
            callback=record,
            options={"maxiter": 150},
        )
        pred = filtering(y, *legacy_instrument(exact.x))[1]
        runs.append(
            dict(
                method="FD identical start",
                start_id=i,
                start=list(x),
                parameters=exact.x.tolist(),
                converged=bool(exact.success),
                message=str(exact.message),
                train=exact.fun,
                evaluations=int(exact.nfev),
                iterations=int(exact.nit),
                gradient_norm=float(max(abs(exact.jac))),
                projected_norm=projected(exact.x, exact.jac, bounds),
                trace=trace,
                validation=logloss(pred[tr + 1 : va], y[tr + 1 : va]).mean(),
                test=logloss(pred[va + 1 :], y[va + 1 :]).mean(),
            )
        )
        for label, method, cap in [
            ("Stable L-BFGS-B", "L-BFGS-B", 150),
            ("L-BFGS-B 15 iterations", "L-BFGS-B", 15),
            ("Stable SLSQP", "SLSQP", 150),
        ]:
            pred, r = fit_instrument(y, tr, np.abs(x), method, True, cap)
            r.update(
                method=label,
                start_id=i,
                validation=logloss(pred[tr + 1 : va], y[tr + 1 : va]).mean(),
                test=logloss(pred[va + 1 :], y[va + 1 :]).mean(),
            )
            runs.append(r)
        lo, hi = np.array(BOUNDS).T

        def unpack(w):
            return lo + (hi - lo) * expit(w)

        def reparam(w):
            u = expit(w)
            cost, g = objective(yt, unpack(w))
            return cost, g * (hi - lo) * u * (1 - u)

        w0 = logit((np.abs(x) - lo) / (hi - lo))
        path = []

        def save_w(w):
            cost, grad = reparam(w)
            path.append(
                dict(
                    parameters=unpack(w).tolist(),
                    train=cost,
                    gradient_norm=float(max(abs(grad))),
                )
            )

        save_w(w0)
        opt = minimize(
            reparam,
            w0,
            jac=True,
            method="L-BFGS-B",
            callback=save_w,
            options={"maxiter": 150, "ftol": 1e-12, "gtol": 1e-7},
        )
        v = unpack(opt.x)
        pred = filtering(y, *instrument(v))[1]
        g = objective(yt, v)[1]
        runs.append(
            dict(
                method="Logit coordinates",
                start_id=i,
                start=list(np.abs(x)),
                parameters=v.tolist(),
                train=opt.fun,
                converged=bool(opt.success),
                message=str(opt.message),
                iterations=int(opt.nit),
                evaluations=int(opt.nfev),
                gradient_norm=float(max(abs(g))),
                projected_norm=projected(v, g, BOUNDS),
                trace=path,
                validation=logloss(pred[tr + 1 : va], y[tr + 1 : va]).mean(),
                test=logloss(pred[va + 1 :], y[va + 1 :]).mean(),
            )
        )
    selectors = {}
    for method in dict.fromkeys(r["method"] for r in runs):
        ix = [i for i, r in enumerate(runs) if r["method"] == method]
        ok = [i for i in ix if runs[i]["converged"]]
        selectors[method] = min(ok or ix, key=lambda i: runs[i]["validation"])
    return dict(fixed=probes, runs=runs, selected=selectors)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    report = dict(
        platform=platform.system(),
        arch=platform.machine(),
        python=platform.python_version(),
        numpy=np.__version__,
        scipy=scipy.__version__,
        numba=numba.__version__,
        llvm=llvmlite.__version__,
        blas=np.__config__.CONFIG["Build Dependencies"]["blas"]["name"],
        defect=defect(),
        random=random_checks(),
        gbp=gbp(),
    )
    dump(args.out / "review.json", report)
