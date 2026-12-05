import csv, json
from pathlib import Path
import numpy as np
import pytest
from experiments.validation_v02 import datasets, sequential_nll, starts, block_ci
from experiments.models import instrument, hidden, filtering


@pytest.mark.parametrize("source", ["GBP", "JPY", "US-equity"])
@pytest.mark.parametrize("lag", [1, 5])
def test_v02_alignment(source, lag):
    dates, y, tr, va = datasets(source, lag)
    assert dates[tr - 1] < dates[tr] < dates[va] < dates[-1]
    with open(f"evidence/v02/predictions-{source}-{lag}.csv") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        i = np.searchsorted(dates, row["origin"])
        j = i + int(row["h"])
        assert i >= va and dates[j] == row["target"] and int(row["symbol"]) == y[j]
        assert float(row["Constant 50%"]) == 0.5 and len(row) == 13


@pytest.mark.parametrize("name,make", [("HMM", hidden), ("Instrument", instrument)])
def test_optimizer_objective(name, make):
    y = np.array([0, 0, 1, 0, 1, 1, 1, 0])
    assert len(set(starts(name))) == 4
    for x in starts(name):
        assert abs(sequential_nll(y, *make(x)) - filtering(y, *make(x))[0]) < 1e-12


def test_primary_intervals():
    r = block_ci(np.full(80, 0.125), 5)
    assert r["lo"] == r["hi"] == r["family_lo"] == r["family_hi"] == 0.125


@pytest.mark.parametrize("folder", ["evidence/v02", "evidence/v02/linux"])
def test_released_scores_from_matched_predictions(folder):
    root = Path(folder)
    study = json.loads((root / "historical.json").read_text())
    for key, entry in study.items():
        with (root / f"predictions-{key}.csv").open() as f:
            records = list(csv.DictReader(f))
        for horizon in entry["uncertainty"]:
            rows = [r for r in records if int(r["h"]) == horizon["h"]]
            assert len(rows) == entry["test"] - horizon["h"]
            assert len({r["origin"] for r in rows}) == len(rows)
            up = np.array([r["symbol"] == "0" for r in rows])
            loss = {}
            for item in (s for s in entry["scores"] if s["h"] == horizon["h"]):
                p = np.array([float(r[item["model"]]) for r in rows])
                assert ((p >= 0) & (p <= 1)).all() and len(rows) == item["n"]
                with np.errstate(divide="ignore"):
                    loss[item["model"]] = -np.log(np.where(up, p, 1 - p))
                assert np.mean(loss[item["model"]]) == pytest.approx(
                    float(item["logloss"]), abs=1e-13
                )
                assert np.mean((p - up) ** 2) == pytest.approx(item["brier"], abs=1e-13)
            delta = loss["Instrument"] - loss["HMM"]
            assert np.mean(delta) == pytest.approx(horizon["delta"], abs=1e-13)
            for interval in horizon["intervals"]:
                replay = block_ci(delta, interval["block"])
                for field in ("lo", "hi", "family_lo", "family_hi"):
                    assert replay[field] == pytest.approx(interval[field], abs=1e-13)


def test_frozen_extract_hashes():
    from hashlib import sha256

    root = Path("datasets/v02")
    for name, entry in json.loads((root / "manifest.json").read_text()).items():
        assert (
            sha256((root / f"{name}.csv").read_bytes()).hexdigest()
            == entry["extract_sha256"]
        )


def test_zero_coupling_density_objective():
    from experiments.boundary_review import direct
    from experiments.validation_v02 import generate

    y, _ = generate("Markov", 400, 2102)
    nll, p = direct(
        y[:240],
        [
            0.0,
            0.12823433710539933,
            0.25180636589115085,
            0.16433045211029387,
            0.8807023077639682,
        ],
    )
    assert nll == pytest.approx(284.71099669130354, abs=1e-10)
    assert np.all((p > 0) & (p < 1))
