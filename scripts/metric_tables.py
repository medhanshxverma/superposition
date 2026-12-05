"""Aggregate class-wise scores from the matched confusion tables."""

import json, csv
from pathlib import Path

study = json.loads(Path("evidence/study.json").read_text())
with open("evidence/classification.csv", "w") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "dataset",
            "h",
            "model",
            "up_recall",
            "down_recall",
            "balanced_accuracy",
            "macro_f1",
            "heldout_nll",
        ]
    )
    for name, s in study.items():
        for r in s["results"]:
            m = r["confusion"]
            rec = []
            scores = []
            for k in (0, 1):
                tp = m[k][k]
                fn = m[k][1 - k]
                fp = m[1 - k][k]
                rec.append(tp / (tp + fn) if tp + fn else None)
                scores.append(2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None)
            w.writerow(
                [
                    name,
                    r["h"],
                    r["model"],
                    *rec,
                    sum(rec) / 2 if None not in rec else "",
                    sum(scores) / 2 if None not in scores else "",
                    (
                        r["n"] * r["logloss"]
                        if isinstance(r["logloss"], float)
                        else "Infinity"
                    ),
                ]
            )
