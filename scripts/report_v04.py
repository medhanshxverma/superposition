"""Verify paired scores from original ETH observations and summarize platform differences."""

import csv, json
from pathlib import Path
import numpy as np
from experiments.validation_v03 import dump
from experiments.study_v04 import bootstrap

ROOT = Path("evidence/v04")


def read(platform, file):
    return json.loads((ROOT / platform / (file + ".json")).read_text())


def verify(platform):
    raw = list(csv.DictReader(open("datasets/v04/ETH.csv")))
    values = np.array([float(r["PriceUSD"]) for r in raw])
    symbols = (np.diff(values) < 0).astype(int)
    expected = [
        (r["date"], s) for r, s in zip(raw[1:], symbols) if r["date"] >= "2026-01-01"
    ]
    rows = list(csv.DictReader((ROOT / platform / "predictions-ETH.csv").open()))
    assert [(r["origin"], r["target"], int(r["symbol"])) for r in rows] == [
        (a[0], b[0], b[1]) for a, b in zip(expected, expected[1:])
    ]
    record = read(platform, "ETH")
    y = np.array([s for _, s in expected[1:]])
    losses = {}
    for name, r in record["scores"].items():
        p = np.array([float(row[name]) for row in rows])
        losses[name] = -np.log(np.where(y == 0, p, 1 - p))
        np.testing.assert_allclose(
            [r["nll"], r["brier"]],
            [losses[name].mean(), np.mean((p - (y == 0)) ** 2)],
            atol=1e-14,
            rtol=0,
        )
    diff = losses["Instrument"] - losses[record["classical"]]
    np.testing.assert_allclose(diff.mean(), record["delta"], atol=1e-14, rtol=0)
    assert bootstrap(diff) == record["bootstrap"]
    return record


def main():
    platforms = ["macos", "linux"]
    records = [verify(os) for os in platforms]
    synth = [read(os, "recovery") for os in platforms]
    pairs = list(zip(*synth))
    assert len(pairs) == 32 and all(
        (a["generator"], a["n"], a["rep"]) == (b["generator"], b["n"], b["rep"])
        for a, b in pairs
    )
    result = dict(
        classical=[r["classical"] for r in records],
        delta=[r["delta"] for r in records],
        max_historical_score_difference=max(
            abs(records[0]["scores"][k]["nll"] - records[1]["scores"][k]["nll"])
            for k in records[0]["scores"]
        ),
        classical_selection_changes=sum(
            a["classical"] != b["classical"] for a, b in pairs
        ),
        synthetic_instrument_max_nll_difference=max(
            abs(a["scores"]["Instrument"]["nll"] - b["scores"]["Instrument"]["nll"])
            for a, b in pairs
        ),
        synthetic_all_max_nll_difference=max(
            abs(a["scores"][k]["nll"] - b["scores"][k]["nll"])
            for a, b in pairs
            for k in a["scores"]
        ),
    )
    dump(ROOT / "comparison.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
