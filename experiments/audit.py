"""Matched one-step fits and cross-library reference fixtures."""

import json, platform, time, sys, resource
from pathlib import Path
from itertools import product
import numpy as np
import scipy, qutip as qt, qiskit
from scipy.linalg import expm
from scipy.optimize import minimize
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus
import quantum as q

counts = np.array([[1610, 1346], [1346, 1038]])
P = counts / counts.sum(axis=1)[:, None]
a, b = P[0, 1], P[1, 0]
fit = q.construct(a, b)
w, p = fit["omega"], fit["p"]


def original(o, d, g, p):
    h = np.array([[d / 2, o], [o, -d / 2]], complex)
    u = expm(-1j * h)
    k0 = np.diag([1, np.sqrt(1 - p)])
    k1 = np.array([[0, np.sqrt(p)], [0, 0]])
    rows = []
    for i in range(2):
        r = u @ q.basis(i) @ u.conj().T
        r[0, 1] *= 1 - g
        r[1, 0] *= 1 - g
        rows.append(np.diag(k0 @ r @ k0.T + k1 @ r @ k1.T).real)
    return np.array(rows)


def loss(m):
    return float(np.sum((P - m) ** 2))


def grids(reduced):
    best = (float("inf"), None)
    ws, ds, gs, ps = [
        np.linspace(l, h, n)
        for l, h, n in [(0, 1, 21), (-0.6, 0.6, 25), (0, 0.35, 18), (0, 0.35, 18)]
    ]
    # Original notebook algorithm, including its basis preparation, is benchmarked verbatim below.
    for o, d, g, p0 in product(ws, ds, [0] if reduced else gs, ps):
        m = q.transition(q.flip(o, d), p0) if reduced else original(o, d, g, p0)
        err = loss(m)
        if err < best[0]:
            best = (err, [o, d, g, p0])
    return dict(loss=best[0], params=best[1], evaluations=9450 if reduced else 170100)


def exact():
    f = q.construct(a, b)
    return dict(
        loss=loss(q.transition(f["s"], f["p"])),
        params=[f["omega"], 0, 0, f["p"]],
        evaluations=1,
    )


def numerical():
    trace = []

    def f(v):
        e = loss(q.transition(q.flip(v[0], v[1]), v[2]))
        trace.append([*v, e])
        return e

    res = minimize(
        f, [0.3, 0.1, 0.2], bounds=[(0, 1), (-0.6, 0.6), (0, 0.35)], tol=1e-13
    )
    return dict(
        loss=res.fun,
        params=res.x.tolist(),
        evaluations=res.nfev,
        iterations=res.nit,
        success=bool(res.success),
        trace=trace,
    )


def original_grid():
    # Local sanitized source, statically reviewed cells 9 and 11; execute definitions only.
    import ast

    cells = json.loads(
        Path("archive/recorded/quantum_bull_bear_colab.ipynb").read_text()
    )["cells"]
    env = dict(np=np, expm=expm)
    for i in (9, 11):
        tree = ast.parse("".join(cells[i]["source"]))
        tree.body = [
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef)
            or isinstance(node, ast.Assign)
            and node.targets[0].id in ("Omegas", "Deltas", "Gammas", "Ps")
        ]
        exec(compile(tree, "reviewed_grid", "exec"), env)
    best = env["fit_quantum_to_markov"](P)
    return dict(
        loss=best["loss"],
        params=[best[k] for k in ("Omega", "Delta", "gamma", "p")],
        evaluations=170100,
    )


def main():
    bench = {}
    for name, fn in [
        ("original grid", original_grid),
        ("reduced grid", lambda: grids(True)),
        ("analytical", exact),
        ("bounded optimizer", numerical),
    ]:
        start = time.perf_counter()
        rec = fn()
        rec["seconds"] = time.perf_counter() - start
        bench[name] = rec
    split = {}
    for g in (0, 0.35, 1):
        r = q.basis(0)
        vals = [1.0]
        for _ in range(12):
            r = q.apply(r, q.operators(w, 0, g, p))
            vals.append(r[0, 0].real)
        split[str(g)] = vals
    # Independently constructed circuits for the unitary, phase-flip mixture and damping.
    fixtures = []
    err_qiskit = err_qutip = err_analytic = 0.0
    for o, d, g, p0, dt in [
        (w, 0, 0, p, 1),
        (0.45, -0.2, 0.35, 0.13, 0.7),
        (0, 0, 1, 1, 1),
        (0.8, 0.7, 1, 0, 2),
    ]:
        for start in ([0, 0, 1], [0, 0, -1], [0.2, -0.5, 0.3]):
            rho = q.mixed(start)
            expected = q.apply(rho, q.operators(o, d, g, p0, dt))
            k = np.hypot(o, d / 2)
            circuit = QuantumCircuit(1)
            angle = np.arctan2(o, d / 2)
            circuit.ry(-angle, 0)
            circuit.rz(2 * k * dt, 0)
            circuit.ry(angle, 0)
            ref = (
                DensityMatrix(rho)
                .evolve(circuit)
                .evolve(Kraus([np.sqrt(1 - g / 2) * q.I, np.sqrt(g / 2) * q.Z]))
            )
            ref = ref.evolve(
                Kraus(
                    [
                        np.diag([1, np.sqrt(1 - p0)]),
                        np.sqrt(p0) * np.array([[0, 1], [0, 0]]),
                    ]
                )
            )
            err_qiskit = max(err_qiskit, np.max(abs(ref.data - expected)))
            err_analytic = max(
                err_analytic,
                np.max(abs(q.unitary(o, d, dt) - expm(-1j * q.hamiltonian(o, d) * dt))),
            )
            h = o * qt.sigmax() + d * qt.sigmaz() / 2
            ref = (
                qt.mesolve(
                    h,
                    qt.Qobj(rho),
                    [0, dt],
                    c_ops=[
                        np.sqrt(0.3 / 2) * qt.sigmaz(),
                        np.sqrt(0.2) * qt.destroy(2),
                        np.sqrt(0.05) * qt.create(2),
                    ],
                    options={"atol": 1e-12, "rtol": 1e-12},
                )
                .states[-1]
                .full()
            )
            err_qutip = max(
                err_qutip,
                np.max(
                    abs(ref - q.continuous(rho, q.generator(o, d, 0.3, 0.2, 0.05), dt))
                ),
            )
            fixtures.append(
                dict(
                    start=start,
                    params=[o, d, g, p0, dt],
                    out=q.bloch(expected).tolist(),
                )
            )
    from scipy.optimize._numdiff import approx_derivative

    def observ(v):
        return q.transition(q.flip(v[0], v[1]), v[3]).ravel()

    sv = np.linalg.svd(
        approx_derivative(observ, [0.7, 0.2, 0.2, 0.1]), compute_uv=False
    )
    result = dict(
        P=P.tolist(),
        fit={k: float(v) for k, v in fit.items()},
        split=split,
        classical=[float(np.linalg.matrix_power(P, n)[0, 0]) for n in range(13)],
        bench=bench,
        sv=sv.tolist(),
        fixtures=fixtures,
        errors=dict(
            qiskit=float(err_qiskit),
            qutip=float(err_qutip),
            analytic=float(err_analytic),
        ),
        machine=dict(
            system=platform.system(),
            chip=platform.machine(),
            python=platform.python_version(),
            scipy=scipy.__version__,
            numpy=np.__version__,
            qutip=qt.__version__,
            qiskit=qiskit.__version__,
            peak_process_rss_native_units=resource.getrusage(
                resource.RUSAGE_SELF
            ).ru_maxrss,
        ),
    )
    assert err_qutip < 1e-8 and err_qiskit < 1e-12 and err_analytic < 1e-12
    Path("evidence/audit.json").write_text(
        json.dumps(result, indent=2, default=float) + "\n"
    )


if __name__ == "__main__":
    main()
