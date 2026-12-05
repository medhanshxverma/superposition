import json
from pathlib import Path
import numpy as np
from experiments.models import context_probs, context_forecast
from experiments.study import intervals, synth


def test_no_future_leakage():
    y, _ = synth(2)
    changed = y.copy()
    changed[740:] = 1 - y[740:]
    for name, p in context_probs(y, 720).items():
        assert np.array_equal(context_probs(changed, 720)[name], p)
        assert np.allclose(
            context_forecast(p, y, 5)[:740], context_forecast(p, changed, 5)[:740]
        )


def test_evaluation_rows():
    import csv

    for name, study in json.loads(Path("evidence/study.json").read_text()).items():
        rows = list(csv.DictReader(open("evidence/predictions-" + name + ".csv")))
        for row in rows:
            origin, h = int(row["origin"]), int(row["h"])
            assert (
                study["train_stop"]
                <= study["test_start"]
                <= origin
                < origin + h
                < study["n"]
            )
        for rec in study["results"]:
            cut = [r for r in rows if int(r["h"]) == rec["h"]]
            p = np.array([float(r[rec["model"]]) for r in cut])
            actual = np.array([r["observed"] == "0" for r in cut])
            assert len(cut) == rec["n"] and np.isclose(
                np.mean((p - actual) ** 2), rec["brier"]
            )


def test_bootstrap():
    r = intervals(np.ones(100) * 0.125, 20)
    assert r["lo"] == r["hi"] == 0.125
