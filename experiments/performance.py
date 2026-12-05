"""Repeated matched unitary evolution measurements. Report all timings, including warmup policy."""

import json, time, platform, subprocess
from pathlib import Path
import numpy as np
from scipy.linalg import expm
from scipy.spatial.transform import Rotation
from qiskit.quantum_info import DensityMatrix, Operator
import qutip as qt
import quantum as q


def main():
    o, d, t = 0.7, 0.24, 0.9
    state = q.mixed([0.33, -0.48, 0.51])
    h = q.hamiltonian(o, d)

    def propagate(u):
        return u @ state @ u.conj().T

    def analytical():
        return propagate(q.unitary(o, d, t))

    def scipy_ref():
        return propagate(expm(-1j * h * t))

    def bloch_ref():
        return q.mixed(
            Rotation.from_rotvec([2 * o * t, 0, d * t]).apply(q.bloch(state))
        )

    def qt_ref():
        u = (-1j * t * qt.Qobj(h)).expm()
        return (u * qt.Qobj(state) * u.dag()).full()

    def qk_ref():
        return DensityMatrix(state).evolve(Operator(expm(-1j * t * h))).data

    target = scipy_ref()
    res = {}
    for k, fn in [
        ("Analytical unitary", analytical),
        ("SciPy expm", scipy_ref),
        ("Bloch rotation", bloch_ref),
        ("QuTiP operator", qt_ref),
        ("Qiskit density matrix with SciPy unitary", qk_ref),
    ]:
        err = float(np.max(abs(fn() - target)))
        samples = []
        for rep in range(5):
            then = time.perf_counter_ns()
            for _ in range(300):
                fn()
            samples.append((time.perf_counter_ns() - then) / 300)
        res[k] = dict(ns_per_call=samples, max_entry_error=err)
    chip = platform.machine()
    if platform.system() == "Darwin":
        chip = subprocess.check_output(
            ["sysctl", "-n", "machdep.cpu.brand_string"], text=True
        ).strip()
    Path("evidence/performance.json").write_text(
        json.dumps(
            dict(
                cpu=chip,
                batch=300,
                repetitions=5,
                warmup="One call to each method before timing",
                results=res,
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
