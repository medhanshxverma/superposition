"""Post-protocol budget diagnostic confined to training and validation signs."""

import argparse, csv
from pathlib import Path
import numpy as np
from .classical_v03 import hmm_candidates
from .models import logloss
from .validation_v03 import dump


def run(out):
    rows = []
    for name in ["BTC", "Treasury10"]:
        with open("datasets/v03/" + name + ".csv") as f:
            records = [r for r in list(csv.reader(f))[1:] if r[0] < "2025"]
        y = (np.diff([float(r[1]) for r in records]) < 0).astype(int)
        tr = sum(r[0] < "2023" for r in records[1:])
        for k in [2, 3, 4]:
            for cap in [120, 600, 2400]:
                group = []
                for i, (pred, r) in enumerate(hmm_candidates(y, tr, k, cap)):
                    r.update(
                        start_id=i,
                        validation=float(logloss(pred[tr + 1 :], y[tr + 1 :]).mean()),
                    )
                    group.append(r)
                rows.append(
                    dict(
                        series=name,
                        k=k,
                        cap=cap,
                        selected=min(range(4), key=lambda j: group[j]["validation"]),
                        runs=group,
                    )
                )
    dump(out / "hmm-budget.json", rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    run(p.parse_args().out)
