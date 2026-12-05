"""Unmeasured three-level evolution reference fixtures for the best validation-selected qutrit."""

import json
from pathlib import Path
import numpy as np
from scipy.linalg import expm


def main():
    study = json.loads(Path("evidence/advanced.json").read_text())["qutrit"]
    best = min(
        (r for r in study["fits"] if r["model"] == "qutrit"),
        key=lambda r: r["validation"],
    )
    a, b, d, p = best["params"]
    U = expm(-1j * np.array([[d, a, 0], [a, 0, b], [0, b, -d]]))
    k = [np.diag([np.sqrt(1 - p), 1, np.sqrt(1 - p)])]
    for j in (0, 2):
        x = np.zeros((3, 3))
        x[1, j] = np.sqrt(p)
        k.append(x)
    assert np.allclose(sum(x.T @ x for x in k), np.eye(3))
    records = []
    for i in range(3):
        r = np.diag(np.eye(3)[i])
        seq = []
        for step in range(17):
            assert (
                np.linalg.eigvalsh(r).min() >= -1e-10 and abs(np.trace(r) - 1) < 1e-12
            )
            seq.append(
                dict(
                    pop=np.diag(r).real.tolist(), re=r.real.tolist(), im=r.imag.tolist()
                )
            )
            r = U @ r @ U.conj().T
            r = sum(x @ r @ x.T for x in k)
        assert np.allclose(seq[1]["pop"], study["matrices"]["Projective qutrit"][i])
        records.append(seq)
    Path("evidence/qutrit-states.json").write_text(json.dumps(records))


if __name__ == "__main__":
    main()
