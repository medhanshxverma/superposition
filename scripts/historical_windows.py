"""Evaluate trailing-window analytical transitions honestly at the next observation."""

import csv, json
from pathlib import Path
import numpy as np
import quantum as q


def main():
    rates = list(csv.DictReader(open("datasets/ecb-usd-eur.csv")))
    y = (np.diff([float(r["usd_per_eur"]) for r in rates]) < 0).astype(int)
    rows = []
    for end in range(756, len(y), 126):
        seg = y[end - 756 : end]
        counts = np.zeros((2, 2), int)
        np.add.at(counts, (seg[:-1], seg[1:]), 1)
        sums = counts.sum(axis=1)
        if not np.all(sums):
            continue
        P = counts / sums[:, None]
        f = q.construct(P[0, 1], P[1, 0])
        Q = q.transition(f["s"], f["p"], f["reverse"])
        stop = min(len(y), end + 126)
        prob = P[y[end - 1 : stop - 1], 0]
        actual = y[end:stop] == 0
        rng = np.random.default_rng(731 + end)
        length = 20
        # Resample contiguous blocks of transition pairs. Preserve within-block adjacency and never invent pairs at joins.
        pair = 2 * seg[:-1] + seg[1:]
        boot = []
        for _ in range(500):
            starts = rng.integers(
                0, len(pair) - length + 1, int(np.ceil(len(pair) / length))
            )
            seq = pair[(starts[:, None] + np.arange(length)).ravel()[: len(pair)]]
            c = np.bincount(seq, minlength=4).reshape(2, 2)
            if (c.sum(axis=1) == 0).any():
                continue
            m = c / c.sum(axis=1)[:, None]
            boot.append(m[1, 0] - m[0, 1])
        lo, hi = np.quantile(boot, [0.025, 0.975])
        rows.append(
            dict(
                start=rates[end - 756 + 1]["date"],
                end=rates[end]["date"],
                test_start=rates[end + 1]["date"],
                test_end=rates[stop]["date"],
                n_fit=len(seg),
                n_test=stop - end,
                P=P.tolist(),
                p=float(f["p"]),
                s=float(f["s"]),
                reverse=bool(f["reverse"]),
                signed_p_interval=[lo, hi],
                in_sample_loss=float(np.sum((P - Q) ** 2)),
                heldout_brier=float(np.mean((prob - actual) ** 2)),
            )
        )
    Path("evidence/historical-windows.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
