"""Diagnostics complementary to the primary protocol and instrument ablations."""

import json
from pathlib import Path
import numpy as np
from scipy.linalg import expm
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix
import qutip as qt
import quantum as q
from .models import filtering, legacy_instrument as instrument
from .study import synth
from .advanced import qutrit


def main():
    y, _ = synth(5)
    diag = []
    for eta in [0, 0.35, 1]:
        for g, p in [(0, 0), (0.35, 0.1), (1, 0.1)]:
            maps, mass, _ = instrument([0.7, 0.2, g, p, eta])
            for z in (-1, 0, 1):
                nll, _, states = filtering(y, maps, mass, np.array([1.0, 0, 0, z]))
                diag.append(
                    dict(
                        eta=eta,
                        g=g,
                        p=p,
                        initial_z=z,
                        mean_nll=nll / len(y),
                        final=states[-1].tolist(),
                    )
                )
    gate_rows = []
    for gate in ("x", "y", "z", "h", "s", "rx", "ry", "rz"):
        r = q.mixed([0.2, -0.5, 0.4])
        qc = QuantumCircuit(1)
        if gate.startswith("r"):
            getattr(qc, gate)(0.8, 0)
        else:
            getattr(qc, gate)(0)
        gate_rows.append(
            dict(
                gate=gate,
                input=q.bloch(r).tolist(),
                angle=0.8,
                expected=q.bloch(DensityMatrix(r).evolve(qc).data).tolist(),
            )
        )
    diffs = []
    h = 0.51 * qt.sigmax() + 0.22 * qt.sigmaz()
    initial = qt.Qobj(q.mixed([0.3, 0.2, -0.5]))
    r = (-1j * h).expm() * initial * (1j * h).expm()
    r = 0.8 * r + 0.2 * qt.sigmaz() * r * qt.sigmaz()
    k0 = qt.Qobj(np.diag([1, np.sqrt(0.83)]))
    k1 = np.sqrt(0.17) * qt.destroy(2)
    result = k0 * r * k0.dag() + k1 * r * k1.dag()
    diffs.append(
        float(
            np.max(
                abs(
                    result.full()
                    - q.apply(initial.full(), q.operators(0.51, 0.44, 0.4, 0.17))
                )
            )
        )
    )
    # Measured matrix likelihood, saturated in p,s. Profile along gamma, hold p,s at MLE.
    data = json.loads(Path("evidence/audit.json").read_text())
    P = np.array(data["P"])
    counts = np.array([[1610, 1346], [1346, 1038]])
    profile = []
    for gamma in np.linspace(0, 1, 21):
        ops = q.operators(data["fit"]["omega"], 0, gamma, data["fit"]["p"])
        Q = np.array([np.diag(q.apply(q.basis(i), ops)).real for i in (0, 1)])
        profile.append([gamma, float((counts * np.log(Q)).sum())])
    tri = qutrit([0.6, 0.8, -0.3, 0.2])
    assert np.all(tri >= 0) and np.allclose(tri.sum(axis=1), 1)
    # Stationary state example vs split-step operator composition.
    rates = [0.7, 0.3, 0.2, 0.1, 0.04]
    L = q.generator(*rates)
    r = q.continuous(q.basis(0), L, 500)
    out = dict(
        ablations=diag,
        gateFixtures=gate_rows,
        qutip_discrete_max=max(diffs),
        profile=profile,
        steady_bloch=q.bloch(r).tolist(),
        steady_residual=float(np.max(abs(L @ r.ravel(order="F")))),
    )
    Path("evidence/diagnostics.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
